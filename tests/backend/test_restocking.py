"""
Tests for restocking order endpoints and the cost/lead-time fields on demand forecasts.
"""
from datetime import datetime

import pytest

from mock_data import restocking_orders


@pytest.fixture(autouse=True)
def clear_restocking_orders():
    """Restocking orders live in shared in-memory state; clear it around each test."""
    restocking_orders.clear()
    yield
    restocking_orders.clear()


def _forecasts_by_sku(client):
    return {f["item_sku"]: f for f in client.get("/api/demand").json()}


class TestDemandCostFields:
    def test_forecasts_include_cost_and_lead_time(self, client):
        """Every forecast exposes unit_cost and lead_time_days"""
        response = client.get("/api/demand")
        assert response.status_code == 200
        for forecast in response.json():
            assert forecast["unit_cost"] > 0
            assert forecast["lead_time_days"] > 0


class TestCreateRestockingOrder:
    def test_valid_order(self, client):
        """Valid order returns 201 with computed total and max lead time"""
        forecasts = _forecasts_by_sku(client)
        a, b = forecasts["WDG-001"], forecasts["MTR-304"]
        payload = {"items": [
            {"item_sku": "WDG-001", "quantity": 10},
            {"item_sku": "MTR-304", "quantity": 2},
        ]}
        response = client.post("/api/restocking-orders", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "Submitted"
        assert data["order_number"].startswith("RST-")
        assert data["total_cost"] == pytest.approx(10 * a["unit_cost"] + 2 * b["unit_cost"])
        assert data["lead_time_days"] == max(a["lead_time_days"], b["lead_time_days"])
        delivery = datetime.strptime(data["expected_delivery_date"], "%Y-%m-%d")
        assert delivery > datetime.now()

    def test_client_supplied_cost_is_ignored(self, client):
        """Server uses forecast unit cost even if the client sends one"""
        unit_cost = _forecasts_by_sku(client)["GSK-203"]["unit_cost"]
        payload = {"items": [{"item_sku": "GSK-203", "quantity": 4, "unit_cost": 0.01}]}
        data = client.post("/api/restocking-orders", json=payload).json()
        assert data["total_cost"] == pytest.approx(4 * unit_cost)

    def test_empty_items_rejected(self, client):
        response = client.post("/api/restocking-orders", json={"items": []})
        assert response.status_code == 400

    def test_unknown_sku_rejected(self, client):
        payload = {"items": [{"item_sku": "NOPE-000", "quantity": 1}]}
        assert client.post("/api/restocking-orders", json=payload).status_code == 400

    @pytest.mark.parametrize("quantity", [0, -5])
    def test_non_positive_quantity_rejected(self, client, quantity):
        payload = {"items": [{"item_sku": "WDG-001", "quantity": quantity}]}
        assert client.post("/api/restocking-orders", json=payload).status_code == 400

    def test_over_budget_rejected(self, client):
        payload = {"items": [{"item_sku": "MTR-304", "quantity": 10}], "budget": 100}
        assert client.post("/api/restocking-orders", json=payload).status_code == 400
        assert client.get("/api/restocking-orders").json() == []


class TestListRestockingOrders:
    def test_empty_by_default(self, client):
        response = client.get("/api/restocking-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_newest_first(self, client):
        for sku in ["WDG-001", "FLT-405"]:
            client.post("/api/restocking-orders", json={"items": [{"item_sku": sku, "quantity": 1}]})
        orders = client.get("/api/restocking-orders").json()
        assert [o["items"][0]["item_sku"] for o in orders] == ["FLT-405", "WDG-001"]
