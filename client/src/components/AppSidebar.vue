<template>
  <aside
    class="sidebar"
    :class="{ collapsed: isCollapsed, 'drawer-open': isMobile && mobileOpen }"
    :aria-hidden="isMobile && !mobileOpen ? 'true' : null"
    :inert="isMobile && !mobileOpen"
  >
    <div class="sidebar-header">
      <div class="brand">
        <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
        <div class="brand-text" :class="{ 'visually-hidden': isCollapsed }">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
        </div>
      </div>
      <button
        type="button"
        class="toggle-btn"
        :aria-label="toggleLabel"
        :aria-expanded="isMobile ? mobileOpen : !isCollapsed"
        @click="onToggle"
      >
        <svg class="toggle-icon" :class="{ flipped: isCollapsed }" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M15 6l-6 6 6 6" />
        </svg>
      </button>
    </div>

    <nav class="sidebar-nav" aria-label="Main">
      <ul>
        <li v-for="item in items" :key="item.path">
          <router-link
            :to="item.path"
            class="nav-link"
            :class="{ active: $route.path === item.path }"
            :aria-current="$route.path === item.path ? 'page' : null"
            :title="isCollapsed ? t(item.label) : null"
            :data-tip="t(item.label)"
          >
            <svg class="nav-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path v-for="d in item.icon" :key="d" :d="d" />
            </svg>
            <span class="nav-label" :class="{ 'visually-hidden': isCollapsed }">{{ t(item.label) }}</span>
          </router-link>
        </li>
      </ul>
    </nav>

    <div class="sidebar-footer">
      <LanguageSwitcher :compact="isCollapsed" />
      <ProfileMenu
        :compact="isCollapsed"
        @show-profile-details="$emit('show-profile-details')"
        @show-tasks="$emit('show-tasks')"
      />
    </div>
  </aside>
  <div
    v-if="isMobile && mobileOpen"
    class="sidebar-backdrop"
    aria-hidden="true"
    @click="closeMobile"
  ></div>
</template>

<script>
import { computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../composables/useI18n'
import { useSidebar } from '../composables/useSidebar'
import LanguageSwitcher from './LanguageSwitcher.vue'
import ProfileMenu from './ProfileMenu.vue'

const items = [
  { path: '/', label: 'nav.overview', icon: ['M3 12l9-9 9 9', 'M5 10v10h5v-6h4v6h5V10'] },
  { path: '/inventory', label: 'nav.inventory', icon: ['M21 8l-9-5-9 5 9 5 9-5z', 'M3 8v8l9 5 9-5V8', 'M12 13v8'] },
  { path: '/orders', label: 'nav.orders', icon: ['M9 3h6a1 1 0 011 1v1H8V4a1 1 0 011-1z', 'M8 5H6a1 1 0 00-1 1v14a1 1 0 001 1h12a1 1 0 001-1V6a1 1 0 00-1-1h-2', 'M9 12h6M9 16h6'] },
  { path: '/spending', label: 'nav.finance', icon: ['M12 3v18', 'M17 7.5c0-1.9-2.2-3-5-3s-5 1.1-5 3 2.2 2.8 5 3.5 5 1.6 5 3.5-2.2 3-5 3-5-1.1-5-3'] },
  { path: '/demand', label: 'nav.demandForecast', icon: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'] },
  { path: '/restocking', label: 'nav.restocking', icon: ['M21 12a9 9 0 01-15.5 6.2', 'M3 12A9 9 0 0118.5 5.8', 'M18 2v4h-4', 'M6 22v-4h4'] },
  { path: '/reports', label: 'nav.reports', icon: ['M14 3H7a2 2 0 00-2 2v14a2 2 0 002 2h10a2 2 0 002-2V8l-5-5z', 'M14 3v5h5', 'M9 13h6M9 17h4'] }
]

export default {
  name: 'AppSidebar',
  components: { LanguageSwitcher, ProfileMenu },
  emits: ['show-profile-details', 'show-tasks'],
  setup() {
    const route = useRoute()
    const { t } = useI18n()
    const { isCollapsed, mobileOpen, isMobile, toggleCollapsed, closeMobile } = useSidebar()

    const brandInitial = computed(() => (t('nav.companyName') || '').trim().charAt(0))

    const toggleLabel = computed(() => {
      if (isMobile.value) return t('nav.closeMenu')
      return isCollapsed.value ? t('nav.expandSidebar') : t('nav.collapseSidebar')
    })

    const onToggle = () => {
      if (isMobile.value) closeMobile()
      else toggleCollapsed()
    }

    const onKeydown = (e) => {
      if (e.key === 'Escape' && mobileOpen.value) closeMobile()
    }

    watch(() => route.path, closeMobile)
    onMounted(() => document.addEventListener('keydown', onKeydown))
    onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))

    return { t, items, isCollapsed, mobileOpen, isMobile, brandInitial, toggleLabel, onToggle, closeMobile }
  }
}
</script>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  width: var(--sidebar-width);
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  color: var(--sidebar-text);
  z-index: 200;
  transition: width var(--transition);
}

.sidebar.collapsed {
  width: var(--sidebar-width-collapsed);
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-2);
  padding: var(--space-4) var(--space-3);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar.collapsed .sidebar-header {
  flex-direction: column;
  padding: var(--space-4) var(--space-3);
}

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
}

.brand-mark {
  flex: 0 0 auto;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  color: #fff;
  font-weight: 700;
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.brand-name {
  color: #fff;
  font-size: 0.938rem;
  font-weight: 700;
  letter-spacing: -0.015em;
  line-height: 1.25;
}

.brand-subtitle {
  color: #94a3b8;
  font-size: 0.75rem;
  line-height: 1.3;
}

.toggle-btn {
  flex: 0 0 auto;
  width: 2rem;
  height: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: var(--radius-sm);
  color: var(--sidebar-text);
  cursor: pointer;
  transition: background var(--transition), color var(--transition);
}

.toggle-btn:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.toggle-icon {
  transition: transform var(--transition);
}

.toggle-icon.flipped {
  transform: rotate(180deg);
}

.sidebar-nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: var(--space-3);
}

/* Collapsed: let tooltips escape the nav; 7 items fit comfortably */
.sidebar.collapsed .sidebar-nav {
  overflow: visible;
}

.sidebar-nav ul {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3);
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  text-decoration: none;
  font-size: 0.938rem;
  font-weight: 500;
  transition: background var(--transition), color var(--transition);
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.07);
  color: #fff;
}

.nav-link.active {
  background: var(--sidebar-active-bg);
  color: #fff;
}

.nav-link.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 6px;
  bottom: 6px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--color-primary);
}

.nav-icon {
  flex: 0 0 auto;
}

.nav-label {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar.collapsed .nav-link {
  justify-content: center;
}

/* Tooltip (collapsed only), shown on hover and keyboard focus */
.sidebar.collapsed .nav-link::after {
  content: attr(data-tip);
  position: absolute;
  left: calc(100% + var(--space-2));
  top: 50%;
  transform: translateY(-50%);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  background: #1e293b;
  color: #fff;
  font-size: 0.813rem;
  white-space: nowrap;
  box-shadow: var(--shadow-md);
  opacity: 0;
  pointer-events: none;
  transition: opacity var(--transition);
  z-index: 300;
}

.sidebar.collapsed .nav-link:hover::after,
.sidebar.collapsed .nav-link:focus-visible::after {
  opacity: 1;
}

.nav-link:focus-visible,
.toggle-btn:focus-visible {
  outline: 2px solid #93c5fd;
  outline-offset: 2px;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.sidebar-footer :deep(.language-button),
.sidebar-footer :deep(.profile-button) {
  width: 100%;
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.12);
  color: var(--sidebar-text);
}

.sidebar-footer :deep(.language-button:hover),
.sidebar-footer :deep(.profile-button:hover) {
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 255, 255, 0.2);
}

.sidebar-footer :deep(.profile-name) {
  color: #fff;
  flex: 1;
  text-align: left;
}

.sidebar-footer :deep(.language-label) {
  flex: 1;
  text-align: left;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.5);
  z-index: 190;
}

@media (max-width: 900px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    width: min(var(--sidebar-width), 85vw);
    transform: translateX(-100%);
    transition: transform var(--transition);
    z-index: 200;
  }

  .sidebar.drawer-open {
    transform: translateX(0);
    box-shadow: var(--shadow-md);
  }
}
</style>
