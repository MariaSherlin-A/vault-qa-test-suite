# Manual & Accessibility Test Suite: Steal This Vault

A complete manual QA cycle for a live web app, from test plan to closure report:
**50 manual test cases** (functional, UI, cross-browser, Android device, accessibility) run by
hand, a **defect log** with severity, repro steps and expected vs actual results, and a
**WCAG 2.1 AA audit** using NVDA, keyboard-only navigation, Lighthouse and axe-core.

**Summary page:** <https://mariasherlin-a.github.io/vault-qa-test-suite/>
**Application under test:** <https://steal-this-vault.vercel.app> ([source](https://github.com/MariaSherlin-A/steal-this-vault))

## Why this app

Steal This Vault is a single-page React app that publishes a wallet's private key on purpose and
lets visitors attack the vault live on a blockchain testnet. It is a good test target:

- live, changing data (block height, balances, attempt counts)
- long-running actions (18 attacks, about 2 minutes) with stop/cancel and disabled states
- hash-based routing, deep links and browser history
- a modal menu, toggles, a radio group, animations and a reduced-motion path
- external links, network failure states and a third-party wallet error path

## What's in the repo

| File | What it is |
|---|---|
| [`docs/Test_Plan.md`](docs/Test_Plan.md) | IEEE 829-lite plan: scope, features, approach, environments, entry/exit criteria, severity/priority, defect life cycle, risks |
| [`Test_Suite.xlsx`](Test_Suite.xlsx) | QA tracker: *Summary* (live formulas), *Test Cases* (50 manual + 3 API), *Defect Log*, *Automated Evidence*. Status and severity dropdowns with Pass/Fail/Blocked colours |
| [`docs/Accessibility_Audit.md`](docs/Accessibility_Audit.md) | Findings mapped to WCAG 2.1 success criteria, manual NVDA/keyboard results, fixes |
| [`docs/Test_Summary_Report.md`](docs/Test_Summary_Report.md) | Planned / executed / passed / failed / blocked, pass % by module, defects by severity, chart, risks, exit criteria |
| [`reports/`](reports) | Raw Lighthouse (HTML + JSON), axe-core (JSON per view and viewport), API check results and the automated Firefox smoke run |
| [`evidence/screenshots/`](evidence/screenshots) | Folder for failure screenshots (none were submitted for the 2026-12-11 run; the failures are described in the tester's words) |
| [`automation/`](automation) | Scripts that produced the automated evidence |
| [`scripts/`](scripts) | Case definitions and the generators for the workbook, report, chart and summary page |
| [`data/`](data) | The execution log (results as reported by the tester) and the defect log |

## Method (STLC)

1. **Requirement analysis.** Read the app's source to list features, states and error paths; explored the live site.
2. **Test planning.** Scope, environments, entry/exit criteria, severity and priority scales, risks ([plan](docs/Test_Plan.md)).
3. **Test design.** 50 cases with preconditions, numbered steps, test data and expected results, using equivalence partitioning, state transitions, boundary values (200% zoom, largest font, 3G) and error guessing (network loss, double submit, missing wallet).
4. **Environment setup.** Chrome, Edge and Firefox on Windows 11; Chrome on a real Android phone; NVDA.
5. **Execution.** Every manual case run by hand. The actual result is recorded in the tester's words with environment, name and date. Failures should get a screenshot; for the 2026-12-11 run the failures were reported in writing without screenshots.
6. **Defect reporting.** Each defect has severity, priority, environment, steps, expected vs actual, evidence and WCAG reference. Life cycle: New → Open → Fixed → Retest → Closed.
7. **Closure.** [Test summary report](docs/Test_Summary_Report.md) and the [summary page](https://mariasherlin-a.github.io/vault-qa-test-suite/).

## Manual vs automated

| | Count | Who / what |
|---|---|---|
| Functional | 18 | Manual |
| UI | 8 | Manual |
| Cross-browser (Edge, Firefox) | 6 | Manual |
| Mobile, real Android device | 8 | Manual |
| Accessibility (keyboard, focus, NVDA, alt text, labels, contrast, zoom, motion) | 10 | Manual |
| **Manual total** | **50** | |
| API checks (status codes, headers, response times) | 3 | Automated, `automation/api-checks.mjs` |
| Lighthouse (desktop + mobile), axe-core (4 views × 2 viewports) | — | Automated evidence; **not counted** as manual execution |
| Firefox smoke run of the CB-02/03/05/06 flows (Puppeteer, Firefox 153) | — | Automated evidence; **not counted** as manual execution |

## Results

**50 of 50 manual cases executed by hand (2026-12-11), all with a Pass/Fail verdict: 47 Pass, 3 Fail.** 3 of 3 API checks passed (automated).
11 defects logged: 10 found by the automated scans (4 of them confirmed in manual runs: DEF-001, 002, 003, 005) and 1 found by hand (DEF-011, skip link not appearing for keyboard users).
Full numbers are in the [test summary report](docs/Test_Summary_Report.md), generated from the execution log.

![Execution status by test type](docs/img/execution_status.png)

## Screenshots

Captured on 2026-12-11 with `automation/capture-readme.mjs` (headless Chrome, 1366×768) to show what was tested. These are illustrations, not test evidence.

| Application under test (home) | Attack lab |
|---|---|
| ![Steal This Vault home page showing the published key and the 9,989 QOR balance](docs/img/app-home.png) | ![Attack lab page listing the attacks with Try it buttons](docs/img/app-lab.png) |

![Summary page: 50 of 50 manual cases with a verdict, 94% pass rate, 11 defects](docs/img/summary-page.png)

## Tools

Excel (openpyxl-generated tracker) · Chrome DevTools · NVDA · Lighthouse 12 · axe-core 4.14 ·
puppeteer-core · Node.js fetch (Postman-style API checks) · Python + matplotlib (report and chart) · Git/GitHub Pages

## Reproduce

```sh
# automated evidence (needs Google Chrome)
cd automation && npm install
npm run api          # 3 API checks -> reports/api/
npm run axe          # axe-core on 4 views x 2 viewports -> reports/axe/
npm run lighthouse   # desktop + mobile -> reports/lighthouse/
npm run firefox      # Firefox smoke run -> reports/firefox/ (needs Firefox installed)

# rebuild the tracker, report, chart and summary page from data/
cd ..
pip install openpyxl matplotlib
python scripts/build_workbook.py
python scripts/build_report.py
```

## Author

Maria Sherlin A, B.E. Computer Science and Engineering.
