# Accessibility Audit: Steal This Vault (WCAG 2.1 AA)

| | |
|---|---|
| **Site** | <https://steal-this-vault.vercel.app> (views: Home, `#lab`, `#intruders`, `#technical`) |
| **Standard** | WCAG 2.1 Level A and AA |
| **Auditor** | Maria Sherlin A |
| **Automated tools** | axe-core 4.14.1 (via puppeteer-core, Chrome 158), Lighthouse 12.8.2 |
| **Manual methods** | Keyboard-only navigation, NVDA screen reader with Chrome, Chrome DevTools contrast picker, 200% browser zoom, Windows "Animation effects" off |
| **Automated scan date** | 9 December 2026 |

## 1. Method

1. **Automated scan.** axe-core ran with tags `wcag2a, wcag2aa, wcag21a, wcag21aa, best-practice`
   on all 4 views at a desktop (1366×768) and a mobile (412×915) viewport. Before each scan the
   page scrolled top to bottom so scroll-triggered sections rendered. Lighthouse ran desktop and
   mobile on the home page. Raw results are in [`reports/axe/`](../reports/axe) and
   [`reports/lighthouse/`](../reports/lighthouse).
2. **Triage.** Every automated finding was checked against the application source before being
   logged as a defect. That rules out artefacts such as text caught mid-animation.
3. **Manual testing.** Ten scripted cases (A11Y-01 to A11Y-10 in `Test_Suite.xlsx`) cover what
   tools cannot judge: keyboard operation, focus order and visibility, screen-reader output,
   meaningful text alternatives, labels, zoom/reflow and motion.

Automated tools find only part of the WCAG issues on a page. A clean automated scan is not a
pass, so the manual cases decide conformance.

## 2. Automated results

| Tool | Desktop | Mobile |
|---|---|---|
| Lighthouse accessibility score | 95 | 95 |
| axe rule violations, Home | 3 (color-contrast, region, skip-link) | 4 (+ aria-prohibited-attr) |
| axe rule violations, `#lab` | 2 (color-contrast, page-has-heading-one) | 2 |
| axe rule violations, `#intruders` | 6 (color-contrast, definition-list, heading-order, page-has-heading-one, region, skip-link) | 6 |
| axe rule violations, `#technical` | 3 (page-has-heading-one, region, skip-link) | 4 (+ scrollable-region-focusable) |

axe also returned *needs review* items (mostly contrast over gradients and images). They are
covered by manual case A11Y-08 and are not logged as defects unless confirmed.

## 3. Findings mapped to WCAG 2.1

| WCAG success criterion | Level | Finding | Source | Defect |
|---|---|---|---|---|
| 1.1.1 Non-text content | A | Lock illustration has `role="img"` and a descriptive `aria-label`; decorative icons use `aria-hidden`. No automated failures | axe (pass), A11Y-06 | — |
| 1.3.1 Info and relationships | A | `<dl>` on the intruder card holds a `<p>` inside a `<dt>/<dd>` group | axe `definition-list` | DEF-006 |
| 1.3.1 / 2.4.6 Headings | A / AA | No `h1` on `#lab`, `#intruders`, `#technical`; `h2` → `h4` jump on `#intruders` | axe `page-has-heading-one`, `heading-order` (best practice) | DEF-005 |
| 1.4.3 Contrast (minimum) | AA | Red tag and alert text 4.02:1 (`#ece7dc` / `#d7263d`) | axe, Lighthouse | DEF-001 |
| 1.4.3 Contrast (minimum) | AA | "[NN] // NEXT" label 3.7:1 (`#cfc5e1` on `#5b3df5`) | axe, Lighthouse | DEF-002 |
| 1.4.3 Contrast (minimum) | AA | Two-locks step text left at 18% opacity: 1.28:1 and 1.45:1 | axe, Lighthouse | DEF-003 |
| 2.1.1 Keyboard | A | Horizontally scrolling `<pre>` on `#technical` cannot be focused at mobile width | axe `scrollable-region-focusable` | DEF-008 |
| 2.4.1 Bypass blocks | A | Skip link `href="#lab"` has no target on 3 of 4 views; the link sits outside landmarks | axe `skip-link`, `region`; Lighthouse `skip-link` | DEF-004 |
| 4.1.2 Name, role, value | A | `aria-label="Loading"` on a role-less `<span>` (loading skeleton) | axe `aria-prohibited-attr` | DEF-007 |
| 2.1.1, 2.1.2, 2.4.3, 2.4.7 | A / AA | Keyboard operation, no traps, focus order, visible focus | Manual: A11Y-01, 02, 03 | see section 4 |
| 1.3.1, 2.4.2, 4.1.2, 4.1.3 | A / AA | Screen-reader structure, names, roles, states, status messages | Manual (NVDA): A11Y-04, 05, 07 | see section 4 |
| 1.4.4, 1.4.10 | AA | Resize text to 200% and reflow | Manual: A11Y-09 | see section 4 |
| 2.2.2, 2.3.3 | A / AAA (advisory) | Motion respects `prefers-reduced-motion` | Manual: A11Y-10; source uses `matchMedia("(prefers-reduced-motion: reduce)")` | see section 4 |

## 4. Manual results

Results are recorded in the tester's own words, exactly as reported, and are generated from
`data/execution_log.json`.

<!-- MANUAL-A11Y:START -->
| Case | Check | Status | Actual result (tester's words) | Environment | Date |
|---|---|---|---|---|---|
| A11Y-01 | Whole site is usable with the keyboard only (incl. skip link) | Fail | Skip to the attack lab didn't appear. | Google Chrome, Windows 11, keyboard only (version not stated) | 2026-12-11 |
| A11Y-02 | Focus indicator is clearly visible on every control | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11, keyboard only (versions not stated) | 2026-12-11 |
| A11Y-03 | Focus moves into the menu and returns to the Menu button when it closes | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11, keyboard only (versions not stated) | 2026-12-11 |
| A11Y-04 | NVDA: page title, headings and landmarks make sense | Fail | Defect found: headings check failed (see DEF-005). | Google Chrome, Windows 11, NVDA (versions not stated) | 2026-12-11 |
| A11Y-05 | NVDA: attack buttons have clear names and results are announced | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11, NVDA (versions not stated) | 2026-12-11 |
| A11Y-06 | Images and graphics have text alternatives; decorative icons are hidden | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11, NVDA (versions not stated) | 2026-12-11 |
| A11Y-07 | Form controls announce name, role and state | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11, NVDA (versions not stated) | 2026-12-11 |
| A11Y-08 | Text colour contrast meets 4.5:1 (3:1 for large text) | Fail | Fail: the three text samples are below 4.5:1. The tester confirmed the failure; the ratios on record (4.02:1, 3.7:1, 1.28:1) are from the axe-core scan, as the tester did not supply DevTools readings. | Google Chrome DevTools, Windows 11 (version not stated) | 2026-12-11 |
| A11Y-09 | 200% browser zoom: content reflows, nothing lost | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11 (versions not stated) | 2026-12-11 |
| A11Y-10 | 'Reduce motion' setting turns off the big animations | Pass | Reported by the tester as Pass: matches the expected result (no further observation given). | Google Chrome, Windows 11 (versions not stated) | 2026-12-11 |
<!-- MANUAL-A11Y:END -->

## 5. Conformance statement

The site **does not yet conform to WCAG 2.1 AA**. The contrast failures under 1.4.3 (DEF-001,
DEF-002, DEF-003) are AA failures. DEF-006, DEF-007 and DEF-008 are Level A failures
found by automated rules. The manual cases above decide the remaining criteria.

## 6. Recommendations (for the developer)

| Defect | Suggested fix |
|---|---|
| DEF-001 | Darken the red to about `#b3202f` (≥ 4.5:1 on cream with cream text), or use larger and bold text for the tags |
| DEF-002 | Use white `#ffffff` for the small label on the violet link (≈ 6:1) |
| DEF-003 | Dim inactive steps to opacity ≥ 0.6, or restore full opacity when the timeline completes |
| DEF-004 | Point the skip link at `#main` (give `<main>` `id="main"` and `tabindex="-1"`), or only render "Skip to the attack lab" on the home view and target an element that exists |
| DEF-005 | Give each view's main `Head` an `h1` (the home hero already has one); make the intruder card heading an `h3` |
| DEF-006 | Move the "from the one-lock twin" note out of the `<dl>` (or into the `<dd>`) |
| DEF-007 | Give the skeleton `role="status"` with visually hidden "Loading" text, or drop `aria-label` |
| DEF-008 | Add `tabindex="0"` and an accessible name (`aria-label="Commands"`) to the `<pre>` |
