# Test Summary Report: Steal This Vault

| | |
|---|---|
| **Report ID** | STV-TSR-01 |
| **Application** | <https://steal-this-vault.vercel.app> |
| **Test plan** | [Test_Plan.md](Test_Plan.md) |
| **Tester** | Maria Sherlin A |
| **Manual execution period** | 2026-12-11 |
| **Report generated** | 2026-12-11 |

## 1. Summary

> **Execution is incomplete: 18 of 50 manual cases have been run.** The other 32 are *Not Run* and are not counted as passed or failed.

- Manual cases: **50 planned, 18 executed** — 13 passed, 0 failed, 5 blocked, 32 not run. Pass rate of executed cases: **72%**.
- API checks (automated, Postman-style): 3 planned, 3 executed, 3 passed.
- Defects logged: **10** (10 from automated scans, 0 from manual execution), 0 closed.
- Lighthouse accessibility score: 95 (desktop) / 95 (mobile). Mobile performance: 31.

![Execution status by test type](img/execution_status.png)

## 2. Execution by test type

| Test type | Planned | Executed | Pass | Fail | Blocked | Not Run | Pass % (of executed) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Functional | 18 | 18 | 13 | 0 | 5 | 0 | 72% |
| UI | 8 | 0 | 0 | 0 | 0 | 8 | – |
| Cross-browser | 6 | 0 | 0 | 0 | 0 | 6 | – |
| Mobile (Android) | 8 | 0 | 0 | 0 | 0 | 8 | – |
| Accessibility | 10 | 0 | 0 | 0 | 0 | 10 | – |
| API | 3 | 3 | 3 | 0 | 0 | 0 | 100% |
| **Manual total** | **50** | **18** | **13** | **0** | **5** | **32** | **72%** |
| All incl. API | 53 | 21 | 16 | 0 | 5 | 32 | 76% |

## 3. Pass rate by module

| Module | Cases | Executed | Pass | Pass % |
|---|---:|---:|---:|---:|
| Attack lab | 9 | 5 | 2 | 40% |
| Bands | 1 | 0 | 0 | – |
| Branding | 1 | 0 | 0 | – |
| Chain proxy | 1 | 1 | 1 | 100% |
| Colour contrast | 1 | 0 | 0 | – |
| Controls | 1 | 0 | 0 | – |
| Focus | 2 | 0 | 0 | – |
| Header | 1 | 0 | 0 | – |
| Home | 9 | 5 | 4 | 80% |
| Hosting | 1 | 1 | 1 | 100% |
| Intruders | 1 | 1 | 1 | 100% |
| Keyboard | 1 | 0 | 0 | – |
| Labels & roles | 1 | 0 | 0 | – |
| Layout | 1 | 0 | 0 | – |
| Links | 1 | 1 | 0 | 0% |
| Locks animation | 1 | 0 | 0 | – |
| Navigation | 8 | 5 | 5 | 100% |
| Network loss | 1 | 0 | 0 | – |
| Network throttling | 1 | 0 | 0 | – |
| Non-text content | 1 | 0 | 0 | – |
| Orientation | 1 | 0 | 0 | – |
| Reduced motion | 1 | 0 | 0 | – |
| Routing | 1 | 1 | 1 | 100% |
| Screen reader (NVDA) | 2 | 0 | 0 | – |
| Small screen | 1 | 0 | 0 | – |
| Typography | 1 | 0 | 0 | – |
| Wallet | 1 | 1 | 1 | 100% |
| Zoom & reflow | 1 | 0 | 0 | – |

## 4. Defects

| Severity | Logged | Open | Closed |
|---|---:|---:|---:|
| Critical | 0 | 0 | 0 |
| High | 0 | 0 | 0 |
| Medium | 5 | 5 | 0 |
| Low | 5 | 5 | 0 |
| **Total** | **10** | **10** | **0** |

| ID | Title | Severity | Priority | WCAG | Found by | Status |
|---|---|---|---|---|---|---|
| DEF-001 | Red tag and alert text fail colour contrast (4.02:1) | Medium | P2 | 1.4.3 Contrast (Minimum), AA | axe-core 4.14.1 (automated) | New |
| DEF-002 | '[NN] // NEXT' label on the violet next-page link fails contrast (3.7:1) | Medium | P3 | 1.4.3 Contrast (Minimum), AA | axe-core 4.14.1 and Lighthouse 12.8.2 (automated) | New |
| DEF-003 | Two-locks step text stays dimmed to 18% opacity after the animation (1.28:1) | Medium | P2 | 1.4.3 Contrast (Minimum), AA | axe-core 4.14.1 and Lighthouse 12.8.2 (automated) | New |
| DEF-004 | 'Skip to the attack lab' link has no target on the home, Intruders and Technical views | Low | P3 | 2.4.1 Bypass Blocks, A (best-practice rule) | axe-core 4.14.1 and Lighthouse 12.8.2 (automated) | New |
| DEF-005 | Lab, Intruders and Technical views have no level-1 heading; Intruders skips from h2 to h4 | Low | P3 | 1.3.1 Info and Relationships, 2.4.6 Headings and Labels (best-practice rules) | axe-core 4.14.1 (automated) | New |
| DEF-006 | Intruder tally uses an invalid <dl> structure | Low | P3 | 1.3.1 Info and Relationships, A | axe-core 4.14.1 (automated) | New |
| DEF-007 | Loading skeleton puts aria-label on a plain <span> | Low | P3 | 4.1.2 Name, Role, Value, A | axe-core 4.14.1 (automated) | New |
| DEF-008 | Scrollable code block on Technical cannot be scrolled by keyboard on small screens | Medium | P2 | 2.1.1 Keyboard, A | axe-core 4.14.1 (automated) | New |
| DEF-009 | /robots.txt returns the HTML app shell instead of a robots file | Low | P3 | n/a | Lighthouse 12.8.2 (automated) | New |
| DEF-010 | Slow first load and layout shift on mobile (Lighthouse mobile performance 31) | Medium | P2 | n/a | Lighthouse 12.8.2 (automated) | New |

Full steps, expected vs actual results and evidence: `Test_Suite.xlsx` → *Defect Log*.

### Failed and blocked cases

| Case | Title | Status | Actual result (tester's words) | Defect |
|---|---|---|---|---|
| FUN-04 | 'Copy the key' copies the exact published key | Blocked | Clipboard paste could not be independently verified. |  |
| FUN-12 | 'Stop after this one' stops a running batch cleanly | Blocked | Not fully verified: the test expected stopping at 2/18 or 3/18; the run completed instead. |  |
| FUN-13 | 'Write my attempts into the public record' switch toggles and explains itself | Blocked | Not fully verified: the note's behaviour in both switch states wasn't confirmed. |  |
| FUN-14 | Other buttons are disabled while an attack runs (no double submit) | Blocked | Concurrent attack behaviour wasn't verified. |  |
| FUN-17 | External links open in a new tab and reach the right page | Blocked | Not fully verified: opening both external links in new tabs wasn't fully confirmed. |  |

## 5. Automated evidence (not counted as manual execution)

| Tool | Run | Result |
|---|---|---|
| Lighthouse 12.8.2 (desktop) | 2026-12-09 | Performance 78, Accessibility 95, Best practices 100, SEO 91 · LCP 1.7 s, CLS 0.127 |
| Lighthouse 12.8.2 (mobile) | 2026-12-09 | Performance 31, Accessibility 95, Best practices 100, SEO 91 · LCP 7.7 s, CLS 0.223 |
| axe-core 4.14.1 (desktop, 4 views) | 2026-12-09 | 14 rule violations across views: color-contrast, definition-list, heading-order, page-has-heading-one, region, skip-link |
| axe-core 4.14.1 (mobile, 4 views) | 2026-12-09 | 16 rule violations across views: aria-prohibited-attr, color-contrast, definition-list, heading-order, page-has-heading-one, region, scrollable-region-focusable, skip-link |

## 6. Risks and open items

- 32 manual cases have not been run yet; their features are untested by hand.
- Open Medium-or-higher defects: DEF-001, DEF-002, DEF-003, DEF-008, DEF-010. Users with low vision or keyboard-only use are the most affected.
- Live testnet data changes between runs (block height, balance, intruder count); results check behaviour, not fixed values.
- One Android device and no Safari/iOS coverage (declared out of scope in the plan).
- The tester also built the application; mitigated by writing steps and expected results before execution and by independent automated tools.

## 7. Exit criteria

| Criterion | Met? |
|---|---|
| All 50 manual cases run, or each one not run is listed with a reason | No: 32 not run |
| Every failure has a defect with severity, steps, expected vs actual and evidence | Yes |
| No open Critical defects | Yes |
