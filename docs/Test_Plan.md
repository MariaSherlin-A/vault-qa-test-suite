# Test Plan: Steal This Vault (web app)

| | |
|---|---|
| **Plan ID** | STV-TP-01 |
| **Version** | 1.0 |
| **Date** | 9 December 2026 |
| **Author / tester** | Maria Sherlin A |
| **Application under test** | Steal This Vault, <https://steal-this-vault.vercel.app> |
| **Source** | <https://github.com/MariaSherlin-A/steal-this-vault> (React + Vite SPA on Vercel, live data from the QoreChain testnet) |
| **Format** | IEEE 829 (lite) |

## 1. Introduction

Steal This Vault is a public web app. It publishes a wallet's private key on purpose and lets
visitors attack the vault holding the money, live on the QoreChain testnet. Each attack really
runs: the visitor's browser signs with the published key and sends the attempt to the chain.

This plan covers manual functional, UI, cross-browser, mobile and accessibility testing of the
**deployed site**, supported by automated accessibility, performance and API checks. Test cases
are in [`Test_Suite.xlsx`](../Test_Suite.xlsx) (sheet *Test Cases*). Defects are in the
*Defect Log* sheet. Results are in [`Test_Summary_Report.md`](Test_Summary_Report.md).

## 2. Test items

| Item | Version tested |
|---|---|
| Web front end (`web/`) | Production deployment at <https://steal-this-vault.vercel.app>, `main` branch as of 9 Dec 2026 |
| Chain proxy (`/lcd/*` rewrite to the QoreChain REST API) | Same deployment |
| Vercel routing and headers (`vercel.json`) | Same deployment |

## 3. Features to be tested

| # | Feature | Where |
|---|---|---|
| F1 | Loader, hero, published key and **Copy the key** | Home (`#top`) |
| F2 | Live chain status pill (block height), vault balance, refused count, scrolling bands | Header, Home |
| F3 | Full-screen **menu** (open/close, Esc, navigation), hash routing, deep links, browser history, "Next" link | Global |
| F4 | **Attack lab**: single attack (*Try it*), *Run all 18*, *Stop after this one*, record switch, scorecard, result details | `#lab` |
| F5 | Two-locks animation and *Play again*; **Today / Q-Day** switch | Home sections 02 and 05 |
| F6 | **Intruders** file: wallet list, legend, explorer links, browser cache | `#intruders` |
| F7 | Wallet connection error handling (*Connect QoreX* with no extension) | `#lab` |
| F8 | External links (GitHub, explorer, faucet) | Footer, menu |
| F9 | Accessibility: keyboard, focus, screen reader (NVDA), text alternatives, labels, contrast, zoom, reduced motion | All views |
| F10 | Hosting/API: status codes, content types, security headers, SPA fallback, proxy response time | HTTP |

## 4. Features not to be tested

| Feature | Reason |
|---|---|
| Smart-contract and chain security (the vault's actual protection) | Covered by the project's own contract tests and external audit; out of scope for UI/UX QA |
| *Raise the stakes* payment with a funded QoreX wallet | Needs a third-party browser wallet and testnet funds. Only the "no wallet" error path (F7) is tested |
| CLI (`npm run heist`), keeper bot | Not part of the web UI |
| Safari / iOS | No Apple device available. Listed as a risk |
| Load and stress testing | Public testnet. Heavy load would be abusive |

## 5. Approach

The work follows the **STLC** phases: requirement analysis (read the source and the live site) →
test planning (this document) → test-case design → environment setup → execution → defect
reporting → test closure (summary report).

| Test type | Count | How | Who |
|---|---|---|---|
| Functional | 18 | Manual, scripted steps in the workbook | Maria Sherlin A |
| UI | 8 | Manual, visual checks at defined window sizes | Maria Sherlin A |
| Cross-browser | 6 | Manual, key flows repeated in Edge and Firefox (Chrome is the baseline) | Maria Sherlin A |
| Mobile (Android) | 8 | Manual on a real Android phone: touch, orientation, large text, slow network, network loss | Maria Sherlin A |
| Accessibility | 10 | Manual: keyboard only, focus, NVDA screen reader, DevTools contrast, 200% zoom, reduced motion | Maria Sherlin A |
| **Manual total** | **50** | | |
| API (Postman-style) | 3 | `automation/api-checks.mjs`: status, headers, body, median response time over 5 runs | Automated |
| Automated a11y/perf | n/a | Lighthouse 12 (desktop and mobile) and axe-core 4.14 (4 views × 2 viewports) | Automated, **not counted as manual execution** |

Test-design techniques: equivalence partitioning (wallet present / absent; side door open / shut),
state transition (menu open/closed, Today/Q-Day, run idle/running/stopped), boundary values
(200% zoom, largest system font, 3G network), error guessing (network loss, double submission,
unknown URL), and checklist-based testing for WCAG 2.1 AA.

## 6. Test environments

| ID | Device / OS | Browser | Assistive tech / tools |
|---|---|---|---|
| E1 | Windows 11 laptop | Google Chrome 158 (baseline) | Chrome DevTools, Lighthouse, axe-core |
| E2 | Windows 11 laptop | Microsoft Edge 158 | |
| E3 | Windows 11 laptop | Mozilla Firefox (current release) | |
| E4 | Android phone (real device) | Chrome for Android | System font size, airplane mode, network type |
| E5 | Windows 11 laptop | Chrome 158 | NVDA screen reader (current release, nvaccess.org) |
| E6 | Windows 11 laptop | Node.js 20 | `fetch` (API checks), Lighthouse CLI, puppeteer-core + axe-core |

The exact browser, Android and NVDA versions are recorded in each test case's *Environment* column at run time.

## 7. Entry and exit criteria

**Entry**
- The live site responds with HTTP 200 (checked by API-01).
- The QoreChain testnet is reachable (header pill shows *Live*; checked by API-02).
- Test cases are reviewed and the workbook is ready. Tools are installed (Edge, Firefox, NVDA, Android phone).

**Suspension / resumption**
- Suspend if the testnet is down for more than 30 minutes (chain-dependent cases are marked
  **Blocked** with the reason). Resume when the header pill is back to *Live*.

**Exit**
- All 50 manual cases have been run, or any not run are listed with a reason in the summary report.
- Every failure has a defect in the Defect Log with severity, priority, steps, expected vs actual, and evidence.
- No open **Critical** defects. **High** defects are fixed or accepted with a note.
- The summary report is written and published.

## 8. Severity and priority

| Severity | Meaning | Example here |
|---|---|---|
| **Critical** | Core function unusable, data loss or security exposure, no workaround | Site does not load; an attack shows "refused" while money actually left the vault |
| **High** | Major function broken or a WCAG A failure that blocks a user group; workaround is hard | Attack lab cannot be used by keyboard |
| **Medium** | Function works but is wrong or degraded; WCAG AA failure with a workaround | Text contrast below 4.5:1; slow mobile load |
| **Low** | Cosmetic, best-practice or minor issue | Missing h1 on a sub-view; invalid robots.txt |

| Priority | Meaning |
|---|---|
| **P1** | Fix before the next release |
| **P2** | Fix in the next release |
| **P3** | Fix when convenient |
| **P4** | Nice to have |

## 9. Defect life cycle

```
New ──► Open ──► Fixed ──► Retest ──► Closed
 │        │                  │
 │        └──► Deferred      └──► Open (retest fails, reopened)
 └──► Rejected (not a defect / duplicate / cannot reproduce)
```

- **New**: logged by the tester with steps, expected vs actual, environment and evidence.
- **Open**: accepted by the developer.
- **Fixed**: change deployed. **Retest**: tester re-runs the linked case on the deployed site.
- **Closed**: only after the retest passes. The retest date and result go in the Defect Log.

## 10. Deliverables

| Deliverable | File |
|---|---|
| Test plan | `docs/Test_Plan.md` |
| Test cases, execution results, defect log, summary dashboard | `Test_Suite.xlsx` |
| Accessibility audit (WCAG 2.1 AA mapping) | `docs/Accessibility_Audit.md` |
| Test summary report | `docs/Test_Summary_Report.md` |
| Automated reports | `reports/lighthouse/`, `reports/axe/`, `reports/api/` |
| Screenshots of failures | `evidence/screenshots/` |
| Public summary page | `index.html` (GitHub Pages) |

## 11. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Testnet outage or slow RPC | Chain-dependent cases cannot run | Mark them Blocked with the reason; re-run later; API-02 monitors the proxy |
| Live data changes between runs (block height, balance, intruder count) | Expected results cannot use fixed numbers | Expected results check behaviour and consistency, not exact values |
| Shared public record: *Run all* writes real attempts to the chain | Pollutes the public record | Limit full runs to FUN-11/12. The record switch can be turned off |
| Only one Android device | Device fragmentation not covered | Record the model and OS version. Lighthouse mobile emulation adds a second profile |
| No macOS/iOS device | Safari issues not found | Declared out of scope (section 4) |
| Single tester, who also built the site | Familiarity bias | Steps written before execution; expected results taken from the source; automated tools give an independent view |
| Automated tools report false positives during animations | Wrong defects | Every axe/Lighthouse finding is checked against the source before it is logged |

## 12. Schedule

| Phase | Date |
|---|---|
| Requirement analysis, test plan, case design | 9 Dec 2026 |
| Automated scans (Lighthouse, axe, API) | 9 Dec 2026 |
| Manual execution: desktop → Android → NVDA/keyboard | From 9 Dec 2026 |
| Defect retest and summary report | After execution |
