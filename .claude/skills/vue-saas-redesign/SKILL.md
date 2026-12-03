---
name: vue-saas-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface with a vertical left sidebar instead of a top nav bar, a consistent spacing scale, and a polished professional look. Use when asked to modernize, restyle, or restructure the app shell, navigation, or visual design of a Vue 3 app.
---

# Vue 3 SaaS-Style Redesign

Turn a Vue 3 app with a top navigation bar into a modern SaaS layout: fixed left sidebar, slim top bar for page-level controls, a consistent design-token system, and polished components. The redesign is visual and structural only. Routes, data loading, API calls, i18n keys, and business logic must not change behavior.

## Ground rules

1. **Read the project's CLAUDE.md files first.** Honor their design system (palette, no-emoji rules, class conventions, who edits `.vue` files). If they say `.vue` changes must go through a specific subagent, delegate to it.
2. **Behavior-preserving.** No changes to routes, API clients, composables, or computed logic unless a layout need forces it, and then say so.
3. **Incremental and verifiable.** Work in the order below and run the build after each phase.
4. **No new dependencies.** Use plain CSS (custom properties, grid, flexbox) and inline SVG icons. Do not add UI frameworks or icon packages without the user asking.
5. **No emojis in the UI.** Use inline SVG icons.
6. **Do not commit.** Leave changes in the working tree for the user to review.

## Phase 1: Audit

Before editing, gather facts (use Explore or direct reads):

- App shell: `App.vue` template and global (unscoped) styles, `index.html`, `main.js`/router.
- Navigation: every `router-link`, its label source (i18n key or hardcoded), and active-state logic.
- Header contents beyond nav: logo, language switcher, profile menu, filter bar, notifications.
- Global classes other views depend on (`.card`, `.badge`, `.stats-grid`, `.page-header`, `.table-container`, buttons). List them; they must keep working.
- Hardcoded values: count distinct colors, font sizes, paddings, radii, shadows (`grep -rhoE "#[0-9a-fA-F]{3,6}" client/src | sort | uniq -c | sort -rn`). This shows how much normalization is needed.
- Breakpoints and any existing responsive behavior.

Report a short summary and the planned change list before making edits. For a large app, confirm scope with the user.

## Phase 2: Design tokens

Add tokens once, in the global stylesheet's `:root` (usually `App.vue` unscoped `<style>` or a `styles/tokens.css` imported in `main.js`). Reuse the project's existing palette instead of inventing a new one.

```css
:root {
  /* Spacing: 4px base scale. Use ONLY these. */
  --space-1: 0.25rem;  --space-2: 0.5rem;   --space-3: 0.75rem;
  --space-4: 1rem;     --space-5: 1.5rem;   --space-6: 2rem;    --space-8: 3rem;

  /* Color: map existing palette to semantic names */
  --color-bg: #f8fafc;          --color-surface: #ffffff;
  --color-border: #e2e8f0;      --color-text: #0f172a;
  --color-text-muted: #64748b;  --color-primary: #2563eb;
  --color-primary-soft: #eff6ff;
  --color-success: #16a34a; --color-warning: #d97706; --color-danger: #dc2626; --color-info: #2563eb;

  /* Sidebar */
  --sidebar-width: 15rem;  --sidebar-width-collapsed: 4.5rem;
  --sidebar-bg: #0f172a;   --sidebar-text: #cbd5e1;  --sidebar-active-bg: rgba(255,255,255,.08);

  /* Shape and depth */
  --radius-sm: 6px;  --radius-md: 8px;  --radius-lg: 12px;
  --shadow-sm: 0 1px 2px rgba(15,23,42,.06);
  --shadow-md: 0 4px 12px rgba(15,23,42,.08);

  /* Type */
  --text-xs: 0.75rem; --text-sm: 0.875rem; --text-base: 1rem; --text-lg: 1.125rem; --text-xl: 1.5rem;
  --transition: 150ms ease;
}
```

Rules: spacing, radius, shadow, and font size come from tokens only. A light sidebar is fine if the project's palette is light; choose dark or light to fit the existing brand, and say which.

## Phase 3: App shell with vertical sidebar

Restructure `App.vue` (and extract `components/AppSidebar.vue` when the template exceeds ~100 lines, per the project's extraction rules).

Target structure:

```
.app-shell            display:grid; grid-template-columns: var(--sidebar-width) 1fr; min-height:100vh
  aside.sidebar       position:sticky; top:0; height:100vh; flex column; overflow-y:auto
    .sidebar-brand    logo/company name + subtitle
    nav.sidebar-nav   router-links with icon + label, grouped under small uppercase section labels if there are many
    .sidebar-footer   language switcher, profile menu (move these out of the old top bar)
  .app-main           min-width:0; flex column
    header.topbar     page-level controls: the global filter bar, breadcrumbs or page title, quick actions
    main.content      padding: var(--space-6); max-width: 1600px
```

Requirements:

- **Navigation items**: keep the same `router-link` targets and i18n keys. Each item: 20px inline SVG icon (stroke, `currentColor`) + label. Add a missing i18n key rather than leaving a hardcoded label if the project uses i18n for the others.
- **Active state**: use `router-link-active` or the existing `$route.path` check. Active item gets `--sidebar-active-bg`, a primary-colored left indicator (3px), and stronger text. Nested routes should still highlight the parent.
- **Keyboard and a11y**: `<nav aria-label="Main">`, visible `:focus-visible` outline, `aria-current="page"` on the active link, sufficient contrast (4.5:1 for text).
- **Collapsible** (recommended): a toggle shrinks the sidebar to icon-only (`--sidebar-width-collapsed`) with `title`/tooltip labels; persist the choice in `localStorage`. Put the state in a small composable (`useSidebar`) instead of inside `App.vue`.
- **Responsive**: below ~900px the sidebar becomes an off-canvas drawer opened by a hamburger button in the top bar, with a backdrop that closes it on click or route change. Do not leave the sidebar permanently taking half a phone screen.
- **Sticky behavior**: sidebar fixed in the viewport, content area scrolls. Make sure modals and dropdowns still layer correctly (check `z-index` against the sidebar and top bar).
- **Remove** the old `.top-nav` / `.nav-tabs` markup and styles once nothing references them (grep first).
- **Existing global filter bar or similar** moves into the top bar area; do not drop it.

## Phase 4: Page and component polish

Apply consistently across every view, using the global classes the project already shares so view files change as little as possible:

- **Page header**: title (`--text-xl`, semibold) + muted description, consistent bottom margin.
- **Cards**: surface background, 1px border, `--radius-lg`, `--shadow-sm`, padding `--space-5`. Hover elevation only on interactive cards.
- **Stat cards / KPIs**: equal-height grid (`repeat(auto-fit, minmax(14rem, 1fr))`), label muted and small, value large, semantic color only for status.
- **Tables**: sticky or clearly separated header, muted uppercase small header text, row padding from tokens, subtle row hover, right-align numeric columns, no heavy borders.
- **Buttons**: define a shared primary / secondary / ghost / danger set once in the global styles (and reuse), with hover, `:focus-visible`, and `:disabled` states. Replace one-off scoped button styles where practical.
- **Forms and sliders**: consistent control height, border, focus ring in primary color.
- **Badges and status chips**: keep existing semantic classes; normalize padding and radius.
- **Empty, loading, and error states**: consistent muted, centered treatment.
- **Typography**: one font stack, tight tracking on headings, `-webkit-font-smoothing: antialiased`.
- **Spacing audit**: replace ad-hoc `margin`/`padding`/`gap` values with tokens. Leave a value alone only when it is a deliberate one-off (for example a pixel-exact chart offset) and add a short comment.
- **Charts and SVG**: do not restyle chart internals beyond using token colors; confirm they still fit their containers in the narrower content width.

## Phase 5: Verify

1. `npm run build` passes (run from `client/`).
2. Start the dev servers and check every route in a browser. Use Playwright MCP tools if the project provides them.
3. For each route confirm: sidebar shows with the correct active item, content is not clipped or double-scrolling, modals and dropdowns appear above the shell, no console errors that were not there before.
4. Check three widths: ~1440px, ~1024px, and ~390px (drawer mode). Screenshot and review at least the dashboard and one data-heavy table page.
5. Check each supported locale (long labels such as Japanese or German must not break the sidebar or wrap badly).
6. Grep for leftovers: old `.top-nav`/`.nav-tabs` selectors, unused tokens, hardcoded colors that should have been tokens.
7. Run the project's existing test suites if they exist (UI changes should not break them).

## Output to the user

End with a short report:

- What changed (shell, tokens, shared components) and the files touched.
- Which views were polished and which were left alone, and why.
- Anything behavior-adjacent you had to touch.
- Anything you could not verify (widths, locales, routes).
- Reminder that nothing is committed.

## Common pitfalls

- Sidebar uses `height: 100vh` plus page padding, causing double scrollbars. Use `position: sticky; top: 0; height: 100vh` on the sidebar and let `.app-main` scroll with the document.
- Grid child overflow: set `min-width: 0` on `.app-main` or wide tables and charts blow out the layout.
- Scoped styles in views that assume a full-width top-nav layout (`max-width`, `margin: 0 auto`) can fight the new content container. Fix at the container, not per view.
- Unscoped global styles are shared by every view. Edit them carefully and re-check all routes.
- Do not translate or rename nav labels while restyling; keep i18n keys stable.
- Tooltips on collapsed items must not rely on hover alone for keyboard users.
