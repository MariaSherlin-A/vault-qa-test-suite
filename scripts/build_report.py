"""Builds the summary outputs from the real data:

  docs/img/execution_status.png   chart of execution status by test type
  docs/Test_Summary_Report.md     test summary (status) report
  docs/Accessibility_Audit.md     manual-results table between the MANUAL-A11Y markers
  index.html                      GitHub Pages summary page

    python scripts/build_report.py

Every number comes from data/execution_log.json, data/defects.json and reports/*/summary.json.
"""
import html
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402,F401

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from test_cases import CASES, URL  # noqa: E402

REPO = "https://github.com/MariaSherlin-A/vault-qa-test-suite"
PAGES = "https://mariasherlin-a.github.io/vault-qa-test-suite/"
LOG = {e["id"]: e for e in json.loads((ROOT / "data/execution_log.json").read_text(encoding="utf-8"))}
DEFECTS = json.loads((ROOT / "data/defects.json").read_text(encoding="utf-8"))
LH = json.loads((ROOT / "reports/lighthouse/summary.json").read_text(encoding="utf-8"))
AX = json.loads((ROOT / "reports/axe/summary.json").read_text(encoding="utf-8"))

TYPES = ["Functional", "UI", "Cross-browser", "Mobile (Android)", "Accessibility", "API"]
STATUSES = ["Pass", "Fail", "Blocked", "Not Run"]
COLORS = {"Pass": "#0aac23", "Fail": "#dc3c3d", "Blocked": "#fbb315", "Not Run": "#d9d9d9"}
INK = {"Pass": "#ffffff", "Fail": "#ffffff", "Blocked": "#0b0b0b", "Not Run": "#0b0b0b"}
SEVERITIES = ["Critical", "High", "Medium", "Low"]


def status(c):
    return LOG.get(c["id"], {}).get("status", "Not Run")


# ------------------------------------------------------------------ numbers
rows = []
for t in TYPES:
    cs = [c for c in CASES if c["type"] == t]
    k = Counter(status(c) for c in cs)
    ex = k["Pass"] + k["Fail"] + k["Blocked"]
    rows.append(dict(type=t, planned=len(cs), executed=ex, **{s: k[s] for s in STATUSES}, pct=(k["Pass"] / ex * 100) if ex else None))


def total(rs):
    t = {s: sum(r[s] for r in rs) for s in STATUSES}
    ex = t["Pass"] + t["Fail"] + t["Blocked"]
    return dict(planned=sum(r["planned"] for r in rs), executed=ex, **t, pct=(t["Pass"] / ex * 100) if ex else None)


manual = total([r for r in rows if r["type"] != "API"])
everything = total(rows)
sev = {s: sum(1 for d in DEFECTS if d["severity"] == s) for s in SEVERITIES}
closed = sum(1 for d in DEFECTS if d["status"] in ("Closed", "Rejected"))
manual_found = [d for d in DEFECTS if "automated" not in d["found_by"].lower()]
auto_found = [d for d in DEFECTS if "automated" in d["found_by"].lower()]
dates = sorted({LOG[c["id"]]["date"] for c in CASES if c["type"] != "API" and c["id"] in LOG and LOG[c["id"]].get("status", "Not Run") != "Not Run"})
period = (dates[0] if len(dates) == 1 else f"{dates[0]} to {dates[-1]}") if dates else "not started"
pct = lambda v: "–" if v is None else f"{v:.0f}%"  # noqa: E731

# ------------------------------------------------------------------ chart
(ROOT / "docs/img").mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(8.6, 3.9), dpi=150)
labels = [f"{r['type']} ({r['planned']})" + (" · automated" if r["type"] == "API" else "") for r in rows][::-1]
left = [0] * len(rows)
for s in STATUSES:
    vals = [r[s] for r in rows][::-1]
    bars = ax.barh(labels, vals, left=left, color=COLORS[s], edgecolor="#ffffff", linewidth=2, height=0.62, label=s)
    for b, v, l0 in zip(bars, vals, left):
        if v:
            ax.text(l0 + v / 2, b.get_y() + b.get_height() / 2, str(v), ha="center", va="center", color=INK[s], fontsize=9, fontweight="bold")
    left = [a + b for a, b in zip(left, vals)]
ax.set_xlabel("Test cases")
ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
ax.xaxis.grid(True, color="#e7e7e7", linewidth=0.8)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#c2c2c2")
ax.tick_params(axis="y", length=0)
ax.set_title(f"Execution status by test type  ·  {manual['Pass'] + manual['Fail']} of {manual['planned']} manual cases with a Pass/Fail verdict ({manual['Blocked']} blocked)", loc="left", fontsize=11, fontweight="bold", color="#1f2a44")
ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, -0.32), frameon=False)
fig.tight_layout()
fig.savefig(ROOT / "docs/img/execution_status.png", facecolor="#ffffff")
plt.close(fig)

# ------------------------------------------------------------------ summary report (markdown)
md = []
w = md.append
w("# Test Summary Report: Steal This Vault\n")
w("| | |\n|---|---|")
w(f"| **Report ID** | STV-TSR-01 |\n| **Application** | <{URL}> |\n| **Test plan** | [Test_Plan.md](Test_Plan.md) |\n| **Tester** | Maria Sherlin A |\n| **Manual execution period** | {period} |\n| **Report generated** | {date.today().isoformat()} |\n")
w("## 1. Summary\n")
if manual["executed"] < manual["planned"]:
    w(f"> **Execution is incomplete: {manual['executed']} of {manual['planned']} manual cases have been run.** "
      f"The other {manual['planned'] - manual['executed']} are *Not Run* and are not counted as passed or failed.\n")
if manual["Blocked"]:
    w(f"> **{manual['Pass'] + manual['Fail']} of {manual['planned']} manual cases have a Pass/Fail verdict.** "
      f"{manual['Blocked']} were attempted but are *Blocked*: the expected result could not be verified, so they are neither passed nor failed and need a rerun "
      f"({', '.join(sorted(k for k, v in LOG.items() if v['status'] == 'Blocked'))}).\n")
w(f"- Manual cases: **{manual['planned']} planned, {manual['executed']} attempted, {manual['Pass'] + manual['Fail']} with a Pass/Fail verdict** — {manual['Pass']} passed, {manual['Fail']} failed, {manual['Blocked']} blocked, {manual['Not Run']} not run. Pass rate of attempted cases: **{pct(manual['pct'])}** ({manual['Pass']}/{manual['executed']}).")
api = next(r for r in rows if r["type"] == "API")
w(f"- API checks (automated, Postman-style): {api['planned']} planned, {api['executed']} executed, {api['Pass']} passed.")
w(f"- Defects logged: **{len(DEFECTS)}** ({len(auto_found)} from automated scans, {len(manual_found)} from manual execution), {closed} closed.")
w(f"- Lighthouse accessibility score: {LH[0]['scores']['accessibility']} (desktop) / {LH[1]['scores']['accessibility']} (mobile). Mobile performance: {LH[1]['scores']['performance']}.\n")
w("![Execution status by test type](img/execution_status.png)\n")
w("## 2. Execution by test type\n")
w("| Test type | Planned | Executed | Pass | Fail | Blocked | Not Run | Pass % (of executed) |\n|---|---:|---:|---:|---:|---:|---:|---:|")
for r in rows:
    w(f"| {r['type']} | {r['planned']} | {r['executed']} | {r['Pass']} | {r['Fail']} | {r['Blocked']} | {r['Not Run']} | {pct(r['pct'])} |")
w(f"| **Manual total** | **{manual['planned']}** | **{manual['executed']}** | **{manual['Pass']}** | **{manual['Fail']}** | **{manual['Blocked']}** | **{manual['Not Run']}** | **{pct(manual['pct'])}** |")
w(f"| All incl. API | {everything['planned']} | {everything['executed']} | {everything['Pass']} | {everything['Fail']} | {everything['Blocked']} | {everything['Not Run']} | {pct(everything['pct'])} |\n")
w("## 3. Pass rate by module\n")
w("| Module | Cases | Executed | Pass | Pass % |\n|---|---:|---:|---:|---:|")
mods = {}
for c in CASES:
    m = c["module"].split(" / ")[0]
    mods.setdefault(m, []).append(c)
for m, cs in sorted(mods.items()):
    ex = [c for c in cs if status(c) != "Not Run"]
    p = sum(1 for c in ex if status(c) == "Pass")
    w(f"| {m} | {len(cs)} | {len(ex)} | {p} | {pct(p / len(ex) * 100 if ex else None)} |")
w("")
w("## 4. Defects\n")
w("| Severity | Logged | Open | Closed |\n|---|---:|---:|---:|")
for s in SEVERITIES:
    c_ = sum(1 for d in DEFECTS if d["severity"] == s and d["status"] in ("Closed", "Rejected"))
    w(f"| {s} | {sev[s]} | {sev[s] - c_} | {c_} |")
w(f"| **Total** | **{len(DEFECTS)}** | **{len(DEFECTS) - closed}** | **{closed}** |\n")
w("| ID | Title | Severity | Priority | WCAG | Found by | Status |\n|---|---|---|---|---|---|---|")
for d in DEFECTS:
    w(f"| {d['id']} | {d['title']} | {d['severity']} | {d['priority']} | {d['wcag']} | {d['found_by']} | {d['status']} |")
w("\nFull steps, expected vs actual results and evidence: `Test_Suite.xlsx` → *Defect Log*.\n")
fails = [c for c in CASES if status(c) in ("Fail", "Blocked")]
if fails:
    w("### Failed and blocked cases\n")
    w("| Case | Title | Status | Actual result (tester's words) | Defect |\n|---|---|---|---|---|")
    for c in fails:
        e = LOG[c["id"]]
        w(f"| {c['id']} | {c['title']} | {e['status']} | {e['actual'].replace('|', '/')} | {e.get('defect_id', '')} |")
    w("")
w("## 5. Automated evidence (not counted as manual execution)\n")
w("| Tool | Run | Result |\n|---|---|---|")
for s in LH:
    w(f"| Lighthouse {s['lighthouseVersion']} ({s['form']}) | {s['fetchTime'][:10]} | Performance {s['scores']['performance']}, Accessibility {s['scores']['accessibility']}, Best practices {s['scores']['best-practices']}, SEO {s['scores']['seo']} · LCP {s['metrics']['LCP']}, CLS {s['metrics']['CLS']} |")
for form in ("desktop", "mobile"):
    rs = [r for r in AX["runs"] if r["form"] == form]
    rules = sorted({v["id"] for r in rs for v in r["violations"]})
    w(f"| axe-core {AX['axeVersion']} ({form}, 4 views) | {AX['scannedAt'][:10]} | {sum(len(r['violations']) for r in rs)} rule violations across views: {', '.join(rules)} |")
w("")
w("## 6. Risks and open items\n")
risk = []
if manual["Not Run"]:
    risk.append(f"{manual['Not Run']} manual cases have not been run yet; their features are untested by hand.")
open_med = [d["id"] for d in DEFECTS if d["severity"] in ("Medium", "High", "Critical") and d["status"] not in ("Closed", "Rejected")]
if open_med:
    risk.append(f"Open Medium-or-higher defects: {', '.join(open_med)}. Users with low vision or keyboard-only use are the most affected.")
risk += [
    "Live testnet data changes between runs (block height, balance, intruder count); results check behaviour, not fixed values.",
    "One Android device and no Safari/iOS coverage (declared out of scope in the plan).",
    "The tester also built the application; mitigated by writing steps and expected results before execution and by independent automated tools.",
]
for r_ in risk:
    w(f"- {r_}")
w("")
w("## 7. Exit criteria\n")
w("| Criterion | Met? |\n|---|---|")
w(f"| All 50 manual cases run, or each one not run is listed with a reason | {'No: ' + str(manual['Not Run']) + ' not run' if manual['Not Run'] else ('Partly: all attempted, ' + str(manual['Blocked']) + ' Blocked (not verified, listed above)' if manual['Blocked'] else 'Yes')} |")
w(f"| Every failure has a defect with severity, steps, expected vs actual and evidence | {'Yes' if all(LOG[c['id']].get('defect_id') for c in CASES if status(c) == 'Fail') else 'No'} |")
w(f"| No open Critical defects | {'Yes' if not any(d['severity'] == 'Critical' and d['status'] not in ('Closed', 'Rejected') for d in DEFECTS) else 'No'} |")
(ROOT / "docs/Test_Summary_Report.md").write_text("\n".join(md) + "\n", encoding="utf-8")

# ------------------------------------------------------------------ accessibility audit: manual table
audit_path = ROOT / "docs/Accessibility_Audit.md"
if audit_path.exists():
    t = ["| Case | Check | Status | Actual result (tester's words) | Environment | Date |", "|---|---|---|---|---|---|"]
    for c in CASES:
        if c["type"] != "Accessibility":
            continue
        e = LOG.get(c["id"], {})
        t.append(f"| {c['id']} | {c['title']} | {e.get('status', 'Not Run')} | {e.get('actual', '').replace('|', '/') or '—'} | {e.get('environment', '') or '—'} | {e.get('date', '') or '—'} |")
    text = audit_path.read_text(encoding="utf-8")
    text = re.sub(r"(<!-- MANUAL-A11Y:START -->).*?(<!-- MANUAL-A11Y:END -->)", lambda m: m.group(1) + "\n" + "\n".join(t) + "\n" + m.group(2), text, flags=re.S)
    audit_path.write_text(text, encoding="utf-8")

# ------------------------------------------------------------------ index.html (GitHub Pages)
e = html.escape


def bar(r):
    segs = []
    for s in STATUSES:
        if r[s]:
            segs.append(f'<span class="seg seg--{s.lower().replace(" ", "")}" style="flex:{r[s]}">{r[s]}</span>')
    return "".join(segs)


trs = "\n".join(
    f'<tr><th scope="row">{e(r["type"])}</th><td>{r["planned"]}</td><td>{r["executed"]}</td><td>{r["Pass"]}</td><td>{r["Fail"]}</td><td>{r["Blocked"]}</td><td>{r["Not Run"]}</td><td>{pct(r["pct"])}</td>'
    f'<td class="barcell"><div class="bar" aria-hidden="true">{bar(r)}</div></td></tr>'
    for r in rows
)
drs = "\n".join(
    f'<tr><th scope="row">{e(d["id"])}</th><td>{e(d["title"])}</td><td><span class="sev sev--{d["severity"].lower()}">{e(d["severity"])}</span></td><td>{e(d["priority"])}</td><td>{e(d["wcag"])}</td><td>{e(d["found_by"])}</td><td>{e(d["status"])}</td></tr>'
    for d in DEFECTS
)
lhr = "\n".join(
    f'<tr><th scope="row">{s["form"].title()}</th><td>{s["scores"]["performance"]}</td><td>{s["scores"]["accessibility"]}</td><td>{s["scores"]["best-practices"]}</td><td>{s["scores"]["seo"]}</td><td>{e(s["metrics"]["LCP"])}</td><td>{e(s["metrics"]["CLS"])}</td></tr>'
    for s in LH
)
incomplete = (
    f'<p class="note" role="note"><strong>Execution in progress:</strong> {manual["executed"]} of {manual["planned"]} manual cases have been run. Cases not yet run are shown as “Not Run”, not as passed.</p>'
    if manual["executed"] < manual["planned"]
    else f'<p class="note" role="note"><strong>{manual["Blocked"]} case(s) blocked:</strong> attempted, but the expected result could not be verified, so they count as neither passed nor failed and need a rerun.</p>'
    if manual["Blocked"]
    else ""
)
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Steal This Vault: Manual &amp; Accessibility Test Suite</title>
<meta name="description" content="Test plan, 50 manual test cases, defect log and WCAG 2.1 AA accessibility audit for a live web app.">
<style>
:root {{ --ink:#1b1f29; --muted:#4a5263; --navy:#1f2a44; --line:#d5dae3; --bg:#f7f8fb; --card:#ffffff;
  --pass:#0a7d1c; --fail:#b3261e; --blocked:#8a5a00; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; color:var(--ink); background:var(--bg); }}
a {{ color:#1d4ed8; }}
a:focus-visible, summary:focus-visible, .tablewrap:focus-visible {{ outline:3px solid #1d4ed8; outline-offset:2px; }}
.skip {{ position:absolute; left:-999px; top:8px; background:var(--navy); color:#fff; padding:8px 12px; }}
.skip:focus {{ left:8px; }}
header {{ background:var(--navy); color:#fff; padding:40px 20px 32px; }}
header a {{ color:#cfe0ff; }}
.wrap {{ max-width:1080px; margin:0 auto; padding:0 20px; }}
h1 {{ font-size:clamp(1.7rem,4vw,2.5rem); margin:0 0 8px; line-height:1.15; }}
h2 {{ font-size:1.35rem; margin:40px 0 12px; color:var(--navy); }}
.lead {{ max-width:60ch; color:#e3e8f2; margin:0; }}
.kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-top:-20px; }}
.kpi {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px; }}
.kpi strong {{ display:block; font-size:1.9rem; line-height:1.1; color:var(--navy); }}
.kpi span {{ color:var(--muted); font-size:.92rem; }}
.note {{ background:#fff7e0; border:1px solid #e8c766; border-radius:8px; padding:12px 14px; margin:24px 0 0; }}
.tablewrap {{ overflow-x:auto; background:var(--card); border:1px solid var(--line); border-radius:10px; }}
table {{ border-collapse:collapse; width:100%; font-size:.94rem; }}
caption {{ text-align:left; padding:12px 14px 4px; font-weight:600; color:var(--muted); }}
th, td {{ padding:9px 12px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; }}
thead th {{ background:#eef1f7; color:var(--navy); font-weight:600; white-space:nowrap; }}
tbody tr:last-child > * {{ border-bottom:0; }}
td:not(:nth-child(2)) {{ white-space:nowrap; }}
.barcell {{ width:34%; min-width:160px; }}
.bar {{ display:flex; gap:2px; height:22px; border-radius:4px; overflow:hidden; }}
.seg {{ display:flex; align-items:center; justify-content:center; font-size:.78rem; font-weight:700; }}
.seg--pass {{ background:#0a7d1c; color:#fff; }} .seg--fail {{ background:#b3261e; color:#fff; }}
.seg--blocked {{ background:#fbb315; color:#0b0b0b; }} .seg--notrun {{ background:#e3e6ec; color:#1b1f29; }}
.legend {{ display:flex; flex-wrap:wrap; gap:16px; margin:10px 2px 0; color:var(--muted); font-size:.9rem; list-style:none; padding:0; }}
.legend li::before {{ content:""; display:inline-block; width:12px; height:12px; border-radius:3px; margin-right:6px; vertical-align:-1px; background:var(--c); }}
.sev {{ display:inline-block; padding:1px 8px; border-radius:999px; font-size:.82rem; font-weight:600; border:1px solid currentColor; }}
.sev--critical, .sev--high {{ color:var(--fail); }} .sev--medium {{ color:var(--blocked); }} .sev--low {{ color:#1f4e78; }}
.grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:16px; }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px 18px; }}
.card h3 {{ margin:0 0 6px; font-size:1.05rem; }}
.card ul {{ margin:6px 0 0; padding-left:20px; }}
footer {{ margin:48px 0 0; padding:24px 0 40px; border-top:1px solid var(--line); color:var(--muted); font-size:.92rem; }}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header>
  <div class="wrap">
    <h1>Manual &amp; Accessibility Test Suite</h1>
    <p class="lead">Test plan, {manual["planned"]} manual test cases, defect log and a WCAG 2.1 AA audit of <a href="{URL}">Steal This Vault</a>, a live web app, tested in Chrome, Edge and Firefox on Windows 11, on a real Android phone, and with the NVDA screen reader.</p>
  </div>
</header>
<main id="main" class="wrap">
  <section aria-label="Key figures" class="kpis" style="margin-top:24px">
    <div class="kpi"><strong>{manual["Pass"] + manual["Fail"]}/{manual["planned"]}</strong><span>manual cases with a Pass/Fail verdict ({manual["Blocked"]} blocked)</span></div>
    <div class="kpi"><strong>{pct(manual["pct"])}</strong><span>pass rate of executed cases</span></div>
    <div class="kpi"><strong>{len(DEFECTS)}</strong><span>defects logged ({closed} closed)</span></div>
    <div class="kpi"><strong>{LH[0]["scores"]["accessibility"]}</strong><span>Lighthouse accessibility score</span></div>
  </section>
  {incomplete}

  <h2 id="exec">Execution by test type</h2>
  <div class="tablewrap" role="region" aria-labelledby="exec" tabindex="0">
  <table>
    <thead><tr><th scope="col">Type</th><th scope="col">Planned</th><th scope="col">Executed</th><th scope="col">Pass</th><th scope="col">Fail</th><th scope="col">Blocked</th><th scope="col">Not run</th><th scope="col">Pass %</th><th scope="col">Status</th></tr></thead>
    <tbody>
{trs}
    </tbody>
  </table>
  </div>
  <ul class="legend" aria-label="Bar colours">
    <li style="--c:#0a7d1c">Pass</li><li style="--c:#b3261e">Fail</li><li style="--c:#fbb315">Blocked</li><li style="--c:#e3e6ec">Not run</li>
  </ul>
  <p>API checks are automated and listed separately from the {manual["planned"]} manual cases.</p>

  <h2 id="defects">Defect log</h2>
  <div class="tablewrap" role="region" aria-labelledby="defects" tabindex="0">
  <table>
    <thead><tr><th scope="col">ID</th><th scope="col">Title</th><th scope="col">Severity</th><th scope="col">Priority</th><th scope="col">WCAG</th><th scope="col">Found by</th><th scope="col">Status</th></tr></thead>
    <tbody>
{drs}
    </tbody>
  </table>
  </div>

  <h2 id="auto">Automated evidence</h2>
  <p>Lighthouse and axe-core support the manual audit; they are not counted as manual execution.</p>
  <div class="tablewrap" role="region" aria-labelledby="auto" tabindex="0">
  <table>
    <caption>Lighthouse {e(LH[0]["lighthouseVersion"])}, run {e(LH[0]["fetchTime"][:10])}</caption>
    <thead><tr><th scope="col">Form factor</th><th scope="col">Performance</th><th scope="col">Accessibility</th><th scope="col">Best practices</th><th scope="col">SEO</th><th scope="col">LCP</th><th scope="col">CLS</th></tr></thead>
    <tbody>
{lhr}
    </tbody>
  </table>
  </div>

  <h2 id="method">Method</h2>
  <div class="grid2">
    <div class="card"><h3>STLC</h3><p>Requirement analysis → test plan → case design → environment setup → execution → defect reporting → closure report.</p></div>
    <div class="card"><h3>Environments</h3><ul><li>Chrome, Edge, Firefox on Windows 11</li><li>Chrome on a real Android phone</li><li>NVDA screen reader with Chrome</li></ul></div>
    <div class="card"><h3>Tools</h3><ul><li>Excel tracker (openpyxl)</li><li>Lighthouse, axe-core, Chrome DevTools</li><li>Node fetch API checks (status, headers, timing)</li></ul></div>
  </div>

  <h2 id="docs">Documents</h2>
  <ul>
    <li><a href="{REPO}/blob/main/docs/Test_Plan.md">Test plan (IEEE 829-lite)</a></li>
    <li><a href="{REPO}/raw/main/Test_Suite.xlsx">Test_Suite.xlsx: test cases, results and defect log</a></li>
    <li><a href="{REPO}/blob/main/docs/Accessibility_Audit.md">Accessibility audit (WCAG 2.1 AA)</a></li>
    <li><a href="{REPO}/blob/main/docs/Test_Summary_Report.md">Test summary report</a></li>
    <li><a href="{REPO}">Source repository</a></li>
  </ul>
</main>
<footer class="wrap">Tested and written by Maria Sherlin A. Generated from the repository data on {date.today().isoformat()}.</footer>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")
print(f"manual executed {manual['executed']}/{manual['planned']}  pass {manual['Pass']} fail {manual['Fail']} blocked {manual['Blocked']}  defects {len(DEFECTS)}")
