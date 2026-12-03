import { ref, computed, watch, getCurrentInstance, onMounted, onBeforeUnmount } from 'vue'

const STORAGE_KEY = 'sidebar-collapsed'
const MOBILE_QUERY = '(max-width: 900px)'
const COMPACT_QUERY = '(min-width: 901px) and (max-width: 1100px)'

const readStored = () => {
  try {
    const v = window.localStorage.getItem(STORAGE_KEY)
    return v === 'true' || v === 'false' ? v === 'true' : null
  } catch (e) {
    return null
  }
}

const getMql = (q) => {
  try {
    return typeof window !== 'undefined' && window.matchMedia ? window.matchMedia(q) : null
  } catch (e) {
    return null
  }
}

const stored = readStored()
const collapsed = ref(stored === true)
const hasPreference = ref(stored !== null)
const mobileOpen = ref(false)
const isMobile = ref(false)
const isCompactViewport = ref(false)

let mobileMql = null
let compactMql = null
let users = 0

const onMobileChange = (e) => {
  isMobile.value = e.matches
  if (!e.matches) mobileOpen.value = false
}
const onCompactChange = (e) => { isCompactViewport.value = e.matches }

const attach = () => {
  users++
  if (users > 1) return
  mobileMql = getMql(MOBILE_QUERY)
  compactMql = getMql(COMPACT_QUERY)
  if (mobileMql) {
    isMobile.value = mobileMql.matches
    mobileMql.addEventListener?.('change', onMobileChange)
  }
  if (compactMql) {
    isCompactViewport.value = compactMql.matches
    compactMql.addEventListener?.('change', onCompactChange)
  }
}

const detach = () => {
  users = Math.max(0, users - 1)
  if (users > 0) return
  mobileMql?.removeEventListener?.('change', onMobileChange)
  compactMql?.removeEventListener?.('change', onCompactChange)
  mobileMql = null
  compactMql = null
}

// Effective icons-only state: never in drawer mode; auto on mid viewports without a stored preference
const isCollapsed = computed(() => {
  if (isMobile.value) return false
  if (hasPreference.value) return collapsed.value
  return isCompactViewport.value
})

// Lock body scroll while the drawer is open
watch([mobileOpen, isMobile], ([open, mobile]) => {
  if (typeof document === 'undefined') return
  document.body.style.overflow = open && mobile ? 'hidden' : ''
})

const toggleCollapsed = () => {
  collapsed.value = !isCollapsed.value
  hasPreference.value = true
  try {
    window.localStorage.setItem(STORAGE_KEY, String(collapsed.value))
  } catch (e) {
    // storage unavailable; keep in-memory state
  }
}
const openMobile = () => { mobileOpen.value = true }
const closeMobile = () => { mobileOpen.value = false }

export function useSidebar() {
  if (getCurrentInstance()) {
    onMounted(attach)
    onBeforeUnmount(detach)
  }
  return { collapsed, isCollapsed, mobileOpen, isMobile, toggleCollapsed, openMobile, closeMobile }
}
