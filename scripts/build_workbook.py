"""Builds Test_Suite.xlsx from the case definitions, the execution log and the defect log.

    python scripts/build_workbook.py

Inputs (all in the repo):
  scripts/test_cases.py        what to test (design)
  data/execution_log.json      what happened when each case was run (results, verbatim)
  data/defects.json            defects found
  reports/*/summary.json       automated Lighthouse / axe / API evidence
"""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from test_cases import CASES, URL  # noqa: E402

LOG = {e["id"]: e for e in json.loads((ROOT / "data/execution_log.json").read_text(encoding="utf-8"))}
DEFECTS = json.loads((ROOT / "data/defects.json").read_text(encoding="utf-8"))

NAVY = "1F2A44"
HEAD = PatternFill("solid", fgColor=NAVY)
SUB = PatternFill("solid", fgColor="E8ECF4")
WHITE_B = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
BOLD = Font(name="Calibri", bold=True, size=11)
TITLE = Font(name="Calibri", bold=True, size=16, color=NAVY)
THIN = Side(style="thin", color="C9CED8")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

FILLS = {
    "Pass": ("C6EFCE", "006100"),
    "Fail": ("FFC7CE", "9C0006"),
    "Blocked": ("FFEB9C", "9C5700"),
    "Not Run": ("EDEDED", "595959"),
}
SEV_FILLS = {"Critical": ("7B0011", "FFFFFF"), "High": ("FFC7CE", "9C0006"), "Medium": ("FFEB9C", "9C5700"), "Low": ("DDEBF7", "1F4E78")}
DSTATUS_FILLS = {"New": ("FFEB9C", "9C5700"), "Open": ("FFC7CE", "9C0006"), "Fixed": ("DDEBF7", "1F4E78"), "Retest": ("E4DFEC", "5B3D8A"), "Closed": ("C6EFCE", "006100"), "Rejected": ("EDEDED", "595959"), "Deferred": ("EDEDED", "595959")}

STATUSES = ["Not Run", "Pass", "Fail", "Blocked"]
TYPES = ["Functional", "UI", "Cross-browser", "Mobile (Android)", "Accessibility", "API"]
SEVERITIES = ["Critical", "High", "Medium", "Low"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
DSTATUSES = list(DSTATUS_FILLS)


def header(ws, row, titles, widths):
    for i, (t, w) in enumerate(zip(titles, widths), 1):
        c = ws.cell(row=row, column=i, value=t)
        c.fill, c.font, c.alignment, c.border = HEAD, WHITE_B, CENTER, BOX
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[row].height = 30


def colour_rules(ws, rng, mapping):
    for value, (bg, fg) in mapping.items():
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{value}"'], fill=PatternFill("solid", fgColor=bg), font=Font(color=fg, bold=True)))


def dropdown(ws, rng, values_ref):
    dv = DataValidation(type="list", formula1=values_ref, allow_blank=True, showDropDown=False)
    dv.error, dv.errorTitle = "Pick a value from the list", "Invalid entry"
    ws.add_data_validation(dv)
    dv.add(rng)


wb = Workbook()

# ------------------------------------------------------------------ Lists (hidden, for dropdowns)
lists = wb.active
lists.title = "Lists"
for col, (name, vals) in enumerate([("Status", STATUSES), ("Type", TYPES), ("Severity", SEVERITIES), ("Priority", PRIORITIES), ("Defect status", DSTATUSES)], 1):
    lists.cell(row=1, column=col, value=name).font = BOLD
    for r, v in enumerate(vals, 2):
        lists.cell(row=r, column=col, value=v)
REF = {
    "status": f"=Lists!$A$2:$A${len(STATUSES)+1}",
    "type": f"=Lists!$B$2:$B${len(TYPES)+1}",
    "sev": f"=Lists!$C$2:$C${len(SEVERITIES)+1}",
    "pri": f"=Lists!$D$2:$D${len(PRIORITIES)+1}",
    "dstat": f"=Lists!$E$2:$E${len(DSTATUSES)+1}",
}

# ------------------------------------------------------------------ Test Cases
tc = wb.create_sheet("Test Cases")
cols = ["ID", "Module", "Type", "Title", "Preconditions", "Steps", "Test Data", "Expected Result", "Actual Result", "Status", "Environment", "Executed By", "Date", "Defect ID"]
widths = [10, 18, 15, 34, 30, 52, 22, 48, 48, 11, 26, 20, 12, 12]
header(tc, 1, cols, widths)
for r, c in enumerate(CASES, 2):
    e = LOG.get(c["id"], {})
    row = [c["id"], c["module"], c["type"], c["title"], c["pre"], c["steps"], c["data"], c["expected"],
           e.get("actual", ""), e.get("status", "Not Run"), e.get("environment", ""), e.get("executed_by", ""), e.get("date", ""), e.get("defect_id", "")]
    for col, v in enumerate(row, 1):
        cell = tc.cell(row=r, column=col, value=v)
        cell.alignment, cell.border = WRAP, BOX
    tc.cell(row=r, column=1).font = BOLD
    tc.cell(row=r, column=10).alignment = CENTER
last = len(CASES) + 1
tc.freeze_panes = "E2"
tc.auto_filter.ref = f"A1:N{last}"
dropdown(tc, f"J2:J{last}", REF["status"])
dropdown(tc, f"C2:C{last}", REF["type"])
colour_rules(tc, f"J2:J{last}", FILLS)
# shade API rows lightly so the automated checks stand apart from the manual 50
tc.conditional_formatting.add(f"A2:I{last}", FormulaRule(formula=['$C2="API"'], fill=PatternFill("solid", fgColor="F4F6FA")))

# ------------------------------------------------------------------ Defect Log
dl = wb.create_sheet("Defect Log")
dcols = ["Defect ID", "Title", "Severity", "Priority", "Environment", "Steps to Reproduce", "Expected Result", "Actual Result", "Evidence", "Status", "WCAG Ref", "Found By", "Linked Case", "Date Found"]
dwidths = [10, 40, 11, 9, 30, 50, 36, 48, 40, 10, 28, 26, 11, 12]
header(dl, 1, dcols, dwidths)
for r, d in enumerate(DEFECTS, 2):
    row = [d["id"], d["title"], d["severity"], d["priority"], d["environment"], d["steps"], d["expected"], d["actual"], d["evidence"], d["status"], d["wcag"], d["found_by"], d["linked_case"], d["date_found"]]
    for col, v in enumerate(row, 1):
        cell = dl.cell(row=r, column=col, value=v)
        cell.alignment, cell.border = WRAP, BOX
    dl.cell(row=r, column=1).font = BOLD
    for col in (3, 4, 10):
        dl.cell(row=r, column=col).alignment = CENTER
dlast = max(len(DEFECTS) + 1, 2)
dl.freeze_panes = "C2"
dl.auto_filter.ref = f"A1:N{dlast}"
spare = dlast + 30  # leave dropdowns on empty rows for new defects
dropdown(dl, f"C2:C{spare}", REF["sev"])
dropdown(dl, f"D2:D{spare}", REF["pri"])
dropdown(dl, f"J2:J{spare}", REF["dstat"])
colour_rules(dl, f"C2:C{spare}", SEV_FILLS)
colour_rules(dl, f"J2:J{spare}", DSTATUS_FILLS)

# ------------------------------------------------------------------ Summary (live formulas)
sm = wb.create_sheet("Summary", 0)
sm.column_dimensions["A"].width = 26
for col in "BCDEFGH":
    sm.column_dimensions[col].width = 13
sm["A1"] = "Steal This Vault: Test Execution Summary"
sm["A1"].font = TITLE
sm["A2"] = f"Application under test: {URL}  ·  Counts update from the Test Cases and Defect Log sheets."
sm["A2"].font = Font(italic=True, color="595959")

R = 4
heads = ["Test type", "Planned", "Executed", "Pass", "Fail", "Blocked", "Not Run", "Pass %"]
for i, h in enumerate(heads, 1):
    c = sm.cell(row=R, column=i, value=h)
    c.fill, c.font, c.alignment, c.border = HEAD, WHITE_B, CENTER, BOX
TCR = f"'Test Cases'!$C$2:$C${last}"
TSR = f"'Test Cases'!$J$2:$J${last}"
for i, t in enumerate(TYPES, R + 1):
    sm.cell(row=i, column=1, value=t)
    sm.cell(row=i, column=2, value=f'=COUNTIF({TCR},A{i})')
    sm.cell(row=i, column=4, value=f'=COUNTIFS({TCR},A{i},{TSR},"Pass")')
    sm.cell(row=i, column=5, value=f'=COUNTIFS({TCR},A{i},{TSR},"Fail")')
    sm.cell(row=i, column=6, value=f'=COUNTIFS({TCR},A{i},{TSR},"Blocked")')
    sm.cell(row=i, column=7, value=f'=COUNTIFS({TCR},A{i},{TSR},"Not Run")')
    sm.cell(row=i, column=3, value=f"=D{i}+E{i}+F{i}")
    sm.cell(row=i, column=8, value=f'=IF(C{i}=0,"–",D{i}/C{i})')
tot_manual = R + len(TYPES) + 1
tot_all = tot_manual + 1
first, lastt = R + 1, R + len(TYPES) - 1  # manual types exclude the API row
sm.cell(row=tot_manual, column=1, value="Total manual (50)")
sm.cell(row=tot_all, column=1, value="Total incl. API checks")
for col in range(2, 8):
    L = get_column_letter(col)
    sm.cell(row=tot_manual, column=col, value=f"=SUM({L}{first}:{L}{lastt})")
    sm.cell(row=tot_all, column=col, value=f"=SUM({L}{first}:{L}{R + len(TYPES)})")
for rr in (tot_manual, tot_all):
    sm.cell(row=rr, column=8, value=f'=IF(C{rr}=0,"–",D{rr}/C{rr})')
    for col in range(1, 9):
        sm.cell(row=rr, column=col).font = BOLD
        sm.cell(row=rr, column=col).fill = SUB
for rr in range(R + 1, tot_all + 1):
    for col in range(1, 9):
        sm.cell(row=rr, column=col).border = BOX
        if col > 1:
            sm.cell(row=rr, column=col).alignment = CENTER
    sm.cell(row=rr, column=8).number_format = "0%"

D0 = tot_all + 2
sm.cell(row=D0, column=1, value="Defects by severity")
for i, h in enumerate(["Severity", "Total", "Open*", "Closed"], 1):
    c = sm.cell(row=D0 + 1, column=i, value=h)
    c.fill, c.font, c.alignment, c.border = HEAD, WHITE_B, CENTER, BOX
SEVR = f"'Defect Log'!$C$2:$C${spare}"
STR = f"'Defect Log'!$J$2:$J${spare}"
for i, s in enumerate(SEVERITIES, D0 + 2):
    sm.cell(row=i, column=1, value=s)
    sm.cell(row=i, column=2, value=f"=COUNTIF({SEVR},A{i})")
    sm.cell(row=i, column=4, value=f'=COUNTIFS({SEVR},A{i},{STR},"Closed")+COUNTIFS({SEVR},A{i},{STR},"Rejected")')
    sm.cell(row=i, column=3, value=f"=B{i}-D{i}")
    for col in range(1, 5):
        sm.cell(row=i, column=col).border = BOX
        if col > 1:
            sm.cell(row=i, column=col).alignment = CENTER
tr = D0 + 2 + len(SEVERITIES)
sm.cell(row=tr, column=1, value="Total")
for col in range(2, 5):
    L = get_column_letter(col)
    sm.cell(row=tr, column=col, value=f"=SUM({L}{D0+2}:{L}{tr-1})")
for col in range(1, 5):
    c = sm.cell(row=tr, column=col)
    c.font, c.fill, c.border = BOLD, SUB, BOX
    if col > 1:
        c.alignment = CENTER
colour_rules(sm, f"A{D0+2}:A{tr-1}", SEV_FILLS)
sm.cell(row=tr + 1, column=1, value="*Open = New, Open, Fixed, Retest or Deferred").font = Font(italic=True, size=9, color="595959")
sm.cell(row=D0, column=1).font = BOLD

# ------------------------------------------------------------------ Automated Evidence
ev = wb.create_sheet("Automated Evidence")
ev.column_dimensions["A"].width = 22
for col in "BCDEFG":
    ev.column_dimensions[col].width = 16
ev["A1"] = "Automated evidence (does not count as manual execution)"
ev["A1"].font = TITLE
row = 3
lh = json.loads((ROOT / "reports/lighthouse/summary.json").read_text(encoding="utf-8"))
ev.cell(row=row, column=1, value=f"Lighthouse {lh[0]['lighthouseVersion']}  ·  run {lh[0]['fetchTime'][:10]}").font = BOLD
row += 1
for i, h in enumerate(["Form factor", "Performance", "Accessibility", "Best practices", "SEO", "LCP", "CLS"], 1):
    c = ev.cell(row=row, column=i, value=h)
    c.fill, c.font, c.alignment, c.border = HEAD, WHITE_B, CENTER, BOX
for s in lh:
    row += 1
    vals = [s["form"], s["scores"]["performance"], s["scores"]["accessibility"], s["scores"]["best-practices"], s["scores"]["seo"], s["metrics"]["LCP"], s["metrics"]["CLS"]]
    for i, v in enumerate(vals, 1):
        c = ev.cell(row=row, column=i, value=v)
        c.border, c.alignment = BOX, CENTER
row += 2
ax = json.loads((ROOT / "reports/axe/summary.json").read_text(encoding="utf-8"))
ev.cell(row=row, column=1, value=f"axe-core {ax['axeVersion']}  ·  tags {', '.join(ax['tags'])}  ·  run {ax['scannedAt'][:10]}").font = BOLD
row += 1
for i, h in enumerate(["Viewport", "View", "Violations", "Affected nodes", "Needs review", "Rules"], 1):
    c = ev.cell(row=row, column=i, value=h)
    c.fill, c.font, c.alignment, c.border = HEAD, WHITE_B, CENTER, BOX
ev.column_dimensions["F"].width = 70
for r_ in ax["runs"]:
    row += 1
    vals = [r_["form"], r_["page"], len(r_["violations"]), sum(v["nodes"] for v in r_["violations"]), len(r_["incomplete"]), ", ".join(f"{v['id']} ({v['impact']})" for v in r_["violations"])]
    for i, v in enumerate(vals, 1):
        c = ev.cell(row=row, column=i, value=v)
        c.border = BOX
        c.alignment = WRAP if i == 6 else CENTER

wb.move_sheet("Lists", offset=10)
lists.sheet_state = "hidden"
wb.active = 0
out = ROOT / "Test_Suite.xlsx"
wb.save(out)

done = [c for c in CASES if LOG.get(c["id"], {}).get("status", "Not Run") != "Not Run"]
print(f"Wrote {out.name}: {len(CASES)} cases ({len(done)} executed), {len(DEFECTS)} defects")
