<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <div class="budget-header">
          <label for="budget-range" class="budget-label">{{ t('restocking.budget') }}</label>
          <span class="budget-amount">{{ formatCurrency(budget, currentCurrency) }}</span>
        </div>
        <input
          id="budget-range"
          v-model.number="budget"
          type="range"
          min="0"
          :max="maxBudget"
          :step="budgetStep"
          class="budget-slider"
          :style="{ '--fill': fillPercent + '%' }"
        />
        <div class="budget-scale">
          <span>{{ formatCurrency(0, currentCurrency) }}</span>
          <span>{{ t('restocking.budgetMax', { amount: formatCurrency(maxBudget, currentCurrency) }) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.stats.totalCost') }}</div>
          <div class="stat-value">{{ formatCurrency(totalCost, currentCurrency) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.stats.remainingBudget') }}</div>
          <div class="stat-value">{{ formatCurrency(remainingBudget, currentCurrency) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.stats.leadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: orderLeadTime }) }}</div>
        </div>
      </div>

      <div v-if="success" class="message success-message">
        {{ t('restocking.successMessage', { orderNumber: success.order_number }) }}
        <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
      </div>
      <div v-if="submitError" class="message error-message">{{ submitError }}</div>

      <div class="card">
        <div class="card-header recs-header">
          <h3 class="card-title">{{ t('restocking.recommendations') }} ({{ recommendations.length }})</h3>
          <button class="place-order-btn" :disabled="recommendations.length === 0 || submitting" @click="placeOrder">
            {{ submitting ? t('restocking.submitting') : t('restocking.placeOrder') }}
          </button>
        </div>
        <div v-if="recommendations.length === 0" class="empty-state">{{ t('restocking.empty') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.itemName') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th>{{ t('restocking.table.need') }}</th>
                <th>{{ t('restocking.table.quantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineCost') }}</th>
                <th>{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rec in recommendations" :key="rec.item_sku">
                <td><strong>{{ rec.item_sku }}</strong></td>
                <td>{{ rec.item_name }}</td>
                <td><span :class="['badge', rec.trend]">{{ t(`trends.${rec.trend}`) }}</span></td>
                <td>{{ rec.need }}</td>
                <td><strong>{{ rec.quantity }}</strong></td>
                <td>{{ formatCurrency(rec.unit_cost, currentCurrency) }}</td>
                <td>{{ formatCurrency(rec.line_cost, currentCurrency) }}</td>
                <td>{{ rec.lead_time_days }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency } from '../utils/currency'

const TREND_RANK = { increasing: 0, stable: 1, decreasing: 2 }

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency } = useI18n()
    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])
    const inventoryItems = ref([])
    const budget = ref(0)
    const submitting = ref(false)
    const submitError = ref(null)
    const success = ref(null)

    // Needs for every forecast, independent of budget
    const needs = computed(() => {
      const stockBySku = new Map(inventoryItems.value.map(i => [i.sku, i.quantity_on_hand]))
      return forecasts.value
        .map(f => {
          const stock = stockBySku.has(f.item_sku) ? stockBySku.get(f.item_sku) : f.current_demand
          return { ...f, need: Math.max(0, f.forecasted_demand - stock) }
        })
        .filter(f => f.need > 0)
        .sort((a, b) => b.need - a.need || (TREND_RANK[a.trend] ?? 3) - (TREND_RANK[b.trend] ?? 3))
    })

    const maxBudget = computed(() =>
      Math.ceil(needs.value.reduce((sum, n) => sum + n.need * n.unit_cost, 0))
    )
    const budgetStep = computed(() => Math.max(1, Math.round(maxBudget.value / 200)))
    const fillPercent = computed(() => (maxBudget.value > 0 ? (budget.value / maxBudget.value) * 100 : 0))

    const recommendations = computed(() => {
      let remaining = budget.value
      const result = []
      for (const n of needs.value) {
        const affordable = Math.floor(remaining / n.unit_cost)
        const quantity = Math.min(n.need, affordable)
        if (quantity <= 0) continue
        const line_cost = quantity * n.unit_cost
        remaining -= line_cost
        result.push({ ...n, quantity, line_cost })
      }
      return result
    })

    const totalCost = computed(() => recommendations.value.reduce((s, r) => s + r.line_cost, 0))
    const remainingBudget = computed(() => Math.max(0, budget.value - totalCost.value))
    const orderLeadTime = computed(() =>
      recommendations.value.reduce((m, r) => Math.max(m, r.lead_time_days), 0)
    )

    const loadData = async () => {
      try {
        loading.value = true
        // Intentionally unfiltered: inventory is used only for stock lookup
        const [forecastData, inventoryData] = await Promise.all([
          api.getDemandForecasts(),
          api.getInventory()
        ])
        forecasts.value = forecastData
        inventoryItems.value = inventoryData
        budget.value = Math.round(maxBudget.value / 2)
      } catch (err) {
        error.value = t('restocking.loadError') + ': ' + err.message
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      if (submitting.value || recommendations.value.length === 0) return
      submitting.value = true
      submitError.value = null
      success.value = null
      try {
        success.value = await api.createRestockOrder({
          items: recommendations.value.map(r => ({ item_sku: r.item_sku, quantity: r.quantity })),
          budget: budget.value
        })
      } catch (err) {
        submitError.value = err.response?.data?.detail || t('restocking.errorMessage') + ': ' + err.message
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadData)

    return {
      t,
      currentCurrency,
      formatCurrency,
      loading,
      error,
      budget,
      maxBudget,
      budgetStep,
      fillPercent,
      recommendations,
      totalCost,
      remainingBudget,
      orderLeadTime,
      submitting,
      submitError,
      success,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 0.75rem;
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #64748b;
}

.budget-amount {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0f172a;
}

.budget-slider {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 0.5rem;
  border-radius: 9999px;
  outline: none;
  cursor: pointer;
  background: linear-gradient(to right, #0f172a 0%, #0f172a var(--fill), #e2e8f0 var(--fill), #e2e8f0 100%);
}

.budget-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 1.25rem;
  height: 1.25rem;
  border-radius: 50%;
  background: #fff;
  border: 2px solid #0f172a;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.3);
}

.budget-slider::-moz-range-thumb {
  width: 1.25rem;
  height: 1.25rem;
  border-radius: 50%;
  background: #fff;
  border: 2px solid #0f172a;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.3);
}

.budget-slider:focus-visible {
  outline: 2px solid #64748b;
  outline-offset: 4px;
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  margin-top: 0.5rem;
  font-size: 0.75rem;
  color: #64748b;
}

.recs-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.place-order-btn {
  padding: 0.5rem 1.25rem;
  background: #0f172a;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.place-order-btn:hover:not(:disabled) {
  background: #1e293b;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.empty-state {
  padding: 2rem 1.5rem;
  text-align: center;
  color: #64748b;
  font-size: 0.875rem;
}

.message {
  padding: 0.75rem 1rem;
  border-radius: 6px;
  margin-bottom: 1.25rem;
  font-size: 0.875rem;
}

.success-message {
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #166534;
}

.success-message a {
  margin-left: 0.5rem;
  color: #166534;
  font-weight: 600;
  text-decoration: underline;
}

.error-message {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
}
</style>
