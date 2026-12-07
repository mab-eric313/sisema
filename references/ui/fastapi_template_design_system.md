---
name: "FastAPI Template Design System"
description: "A crisp, dual-mode developer dashboard and authentication design system anchored by FastAPI Teal, hairline borders, and high-legibility geometric-sans and monospace typography."
---

## Overview

The FastAPI Template Design System delivers a clean, developer-first administrative and SaaS experience. Built for clarity across both light and dark modes, it pairs restrained neutral surfaces with a signature FastAPI Teal accent for primary actions, active states, and role badges.

The aesthetic blends **Corporate / Modern** structure with **Minimalism**: generous breathing room, hairline `1px` borders instead of heavy drop shadows, clear tabular data presentation, and immediate form validation feedback. It serves engineers, administrators, and end users managing accounts, items, and permissions across desktop and mobile viewports.

## Colors

The palette is anchored by **FastAPI Teal** (`#009485`), paired with neutral slate/zinc-inspired surfaces and semantic status roles for destructive actions (`Delete Account`), validation errors, and active user indicators. Both **Light** and **Dark** modes are first-class citizens, matching the Appearance toggle in the application shell.

- **FastAPI Teal (`fastapi-teal`)**: Signature brand color for the FastAPI mark, primary CTAs (`Log In`, `+ Add Item`, `+ Add User`, `Save`, `Update Password`, `Edit`), and `Superuser` role pills.
- **Surfaces & Containers**: Light mode uses crisp white (`#FFFFFF` / `#FBF8FF`) main canvases with soft neutral sidebars (`#F4F2FD`); Dark mode uses deep charcoal (`#0D0E15` / `#12131A`) canvases with elevated `#1A1B22`–`#292931` panels and modals.
- **Error & Danger Zone**: High-contrast crimson/coral (`#BF0715` in light, `#FFB4AB` / `#93000B` container in dark) for required-field validation messages, error input borders, and the `Delete Account` danger zone card.
- **Success**: Emerald (`#10B981`) for `Active` status indicator dots.

```yaml
colors:
  fastapi-teal: "#009485"
  success: "#10B981"
  light:
    primary: "#00685D"
    on-primary: "#FFFFFF"
    primary-container: "#008376"
    on-primary-container: "#F4FFFB"
    secondary: "#3F655F"
    on-secondary: "#FFFFFF"
    secondary-container: "#C1EBE2"
    on-secondary-container: "#456B65"
    tertiary: "#94452B"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#B25C40"
    on-tertiary-container: "#FFFBFF"
    error: "#BF0715"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000B"
    background: "#FBF8FF"
    on-background: "#1A1B22"
    surface: "#FBF8FF"
    surface-dim: "#DAD9E3"
    surface-bright: "#FBF8FF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F4F2FD"
    surface-container: "#EEEDF7"
    surface-container-high: "#E8E7F1"
    surface-container-highest: "#E3E1EC"
    on-surface: "#1A1B22"
    surface-variant: "#D8E5E1"
    on-surface-variant: "#3D4947"
    outline: "#6D7A77"
    outline-variant: "#BCC9C6"
    inverse-surface: "#2F3038"
    inverse-on-surface: "#F1EFFA"
    inverse-primary: "#69D9C8"
    shadow: "#000000"
    scrim: "#000000"
  dark:
    primary: "#69D9C8"
    on-primary: "#003731"
    primary-container: "#24A292"
    on-primary-container: "#00201C"
    secondary: "#A6CFC6"
    on-secondary: "#0C3731"
    secondary-container: "#295049"
    on-secondary-container: "#98C1B8"
    tertiary: "#FFB59E"
    on-tertiary: "#5B1B04"
    tertiary-container: "#D5775A"
    on-tertiary-container: "#3A0B00"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000B"
    on-error-container: "#FFDAD6"
    background: "#12131A"
    on-background: "#E3E1EC"
    surface: "#12131A"
    surface-dim: "#12131A"
    surface-bright: "#383941"
    surface-container-lowest: "#0D0E15"
    surface-container-low: "#1A1B22"
    surface-container: "#1E1F26"
    surface-container-high: "#292931"
    surface-container-highest: "#33343C"
    on-surface: "#E3E1EC"
    surface-variant: "#3D4947"
    on-surface-variant: "#BCC9C6"
    outline: "#869390"
    outline-variant: "#3D4947"
    inverse-surface: "#E3E1EC"
    inverse-on-surface: "#2F3038"
    inverse-primary: "#006B5F"
    shadow: "#000000"
    scrim: "#000000"
```

## Typography

A three-role technical pairing built for effortless scanning across forms, data tables, and settings panels:
- **Alata** (`/Sans/Geometric`) for `display-*` and `headline-*` levels, giving page headers (`User Settings`, `Items`, `Users`, `Login to your account`) a crisp, modern geometric presence.
- **Instrument Sans** (`/Sans/Neo Grotesque`) for `title-*`, `body-*`, and `label-*` levels, providing wide-aperture legibility in form labels, table cells, navigation items, and helper text.
- **Source Code Pro** (`/Monospace/Monospace`) for UUIDs, technical identifiers, and tabular metrics (`mono-sm`).

```yaml
typography:
  display-lg:
    fontFamily: "Alata"
    fontSize: 40px
    fontWeight: 400
    lineHeight: 46px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Alata"
    fontSize: 30px
    fontWeight: 400
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Alata"
    fontSize: 28px
    fontWeight: 400
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Alata"
    fontSize: 22px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  title-lg:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.25px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 11px
    fontWeight: 500
    lineHeight: 14px
    letterSpacing: 0.4px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0px
```

## Layout & Spacing

The application uses a **Persistent Sidebar + Fluid Main Canvas** shell on desktop (`>= 768px`) and a **Slide-over Navigation Drawer** on mobile (`< 768px`), while authentication views (`Log In`, `Sign Up`) use a **50/50 Split Brand + Form** layout on desktop and a single centered column on mobile.

- **Sidebar width**: `240px` fixed on desktop, collapsible via the top-bar toggle icon.
- **Spacing rhythm**: Built on a strict `4px` / `8px` base unit. Keep internal component padding (`8px–16px`) distinct from page-level margins (`24px–32px`) and section gaps (`24px–32px`).
- **Footer**: Anchored at the bottom of the main pane with `1px` top border, copyright on the left, and social icon links on the right.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 32px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies on **Low-Contrast Hairline Outlines** and **Subtle Tonal Layering** rather than heavy drop shadows:
- **Structural dividers**: `1px` `outline-variant` borders separate the sidebar, top header bar, footer, data table containers, and form inputs.
- **Active navigation & tabs**: Selected sidebar items and active segmented tabs (`My profile`, `Password`, `Danger zone`) use a subtle elevated surface fill (`surface-container-high` / `surface-container-highest`) with a crisp `1px` border.
- **Modal dialogs**: Centered overlays (`Add Item`, `Add User`) sit above a `scrim` backdrop (`#000000` at 50% opacity) with a `1px` `outline-variant` border and soft ambient shadow (`0 16px 40px -12px rgba(0,0,0,0.35)`).

## Shapes

Corner radii are crisp, understated, and functional:
- **Small (`4px`–`8px`)**: Inputs, buttons, checkboxes, and sidebar nav items use `rounded` (`8px`) or `rounded-sm` (`6px`–`4px`) for a clean technical feel.
- **Medium (`10px`–`12px`)**: Data table wrappers, danger zone cards, and modal dialogs use `rounded-md` (`12px`).
- **Full (`9999px`)**: User avatar circles, `Superuser` / `You` role badges, and `Active` status dots use `rounded-full`.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  full: 9999px
```

## Motion & Micro-interaction

Motion is crisp, immediate, and utilitarian. Interactive state changes (button hover, tab switching, input focus rings) settle in `120ms`, while modal dialogs and mobile navigation drawers enter with a smooth deceleration curve and exit slightly faster. Respect `prefers-reduced-motion` by disabling non-essential transforms, and animate only `opacity` and `transform`.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

Copy is **direct, concise, and developer-friendly** — no marketing fluff or vague confirmations.
- **Capitalisation**: Sentence case for subtitles, form helper text, and error messages (`Manage your account settings and preferences`, `Title is required`); Title Case for page headings, navigation items, and primary button labels (`User Settings`, `Add Item`, `Update Password`, `Delete Account`).
- **Button & action labels**: Use clear verb-noun or action phrases (`Log In`, `Add Item`, `Add User`, `Update Password`, `Delete Account`, `Save`, `Cancel`).
- **Validation & error states**: Inline red error messages directly beneath the offending input (`Title is required`, `Invalid email address`) paired with an `error` border and a red asterisk (`*`) on required field labels.
- **Data & identifiers**: Display UUIDs in monospace (`Source Code Pro`), uppercase table column headers (`ID`, `TITLE`, `DESCRIPTION`, `FULL NAME`, `EMAIL`, `ROLE`, `STATUS`), and fallback empty values as `N/A`.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
