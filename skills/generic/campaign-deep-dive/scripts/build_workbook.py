#!/usr/bin/env python3
"""Campaign deep-dive workbook builder -- layout/formatting scaffold.

Generic, company-agnostic. Reads campaign results from a JSON/CSV data file (produced by
your own pull + analysis scripts) and lays them out into the standard 6-sheet structure:
  0. Start here (headline + corrections)
  1. The funnel
  2. Calling/contact activity
  3. Test vs control
  4. What customers say
  5. Method & caveats

Fill in actual numbers via --data (a JSON file matching the shape documented below), or via
your own pull/analysis scripts that populate the same dict shape and call build(). This file
contains ONLY the formatting logic and sheet structure -- no real campaign data.

Usage:
    python3 build_workbook.py --data results.json --out Campaign_Deepdive.xlsx \
        --title "Pre-signup calling campaign"

Expected --data JSON shape (see sample_data() below for a runnable example with placeholder
numbers):
{
  "title": "...",
  "subtitle": "...",
  "headline_claims": [["bold claim", "evidence line"], ...],
  "corrections": [["what was wrong", "why it matters / what changed"], ...],
  "funnel_by_platform": {"cols": [...], "rows": [[...], ...]},
  "step_to_step": {"cols": [...], "rows": [[...], ...]},
  "dropoff_split": {"cols": [...], "rows": [[...], ...]},
  "calling_activity": {"cols": [...], "rows": [[...], ...]},
  "test_vs_control": {"cols": [...], "rows": [[...], ...]},
  "test_vs_control_by_platform": {"cols": [...], "rows": [[...], ...]},
  "reasons": {"cols": [...], "rows": [[...], ...]},
  "method_sources": [["source description", "note"], ...],
  "method_caveats": [["caveat", "detail"], ...]
}
"""
import argparse
import json

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ---- styling constants (tweak freely; not company-specific) ----
NAVY = "1F3A5F"
GREY = "F2F4F7"
RED = "FDE8E8"
GREEN = "E8F5E9"
AMBER = "FFF4E5"
WHITE = Font(color="FFFFFF", bold=True, size=11)
H1 = Font(bold=True, size=14, color="1F3A5F")
H2 = Font(bold=True, size=11, color="1F3A5F")
SMALL = Font(size=9, color="667085")
BOLD = Font(bold=True, size=10)
BODY = Font(size=10, color="344054")
ALERT = Font(bold=True, size=12, color="B42318")
thin = Side(style="thin", color="D0D5DD")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)


def sheet(wb, name, widths):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    return ws


def title(ws, r, t, s=None):
    ws.cell(r, 1, t).font = H1
    r += 1
    if s:
        ws.cell(r, 1, s).font = SMALL
        r += 1
    return r + 1


def head(ws, r, t):
    ws.cell(r, 1, t).font = H2
    return r + 1


def note(ws, r, t):
    ws.cell(r, 1, t).font = SMALL
    return r + 1


def alert(ws, r, t):
    ws.cell(r, 1, t).font = ALERT
    return r + 1


def table(ws, r, cols, data, fills=None, nf=None):
    for j, c in enumerate(cols, 1):
        x = ws.cell(r, j, c)
        x.font = WHITE
        x.border = BOX
        x.fill = PatternFill("solid", fgColor=NAVY)
        x.alignment = Alignment(horizontal="center", wrap_text=True, vertical="center")
    r += 1
    for i, row in enumerate(data):
        for j, v in enumerate(row, 1):
            x = ws.cell(r, j, v)
            x.border = BOX
            if j > 1 and isinstance(v, (int, float)):
                x.alignment = Alignment(horizontal="right")
                if nf and nf.get(j):
                    x.number_format = nf[j]
            if fills and (i, j) in fills:
                x.fill = PatternFill("solid", fgColor=fills[(i, j)])
        r += 1
    return r + 1


def bullets(ws, r, items):
    for b, body in items:
        ws.cell(r, 1, b).font = BOLD
        r += 1
        if body:
            ws.cell(r, 1, body).font = BODY
            r += 1
    return r + 1


def _tbl(d):
    """Pull a {'cols':..., 'rows':...} dict safely, defaulting to empty."""
    d = d or {}
    return d.get("cols", []), d.get("rows", [])


def build(data, out_path):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # ---------- 0. Start here ----------
    ws = sheet(wb, "0. Start here", [118])
    r = title(ws, 1, data.get("title", "Campaign deep dive"), data.get("subtitle", ""))
    r = head(ws, r, "Headline")
    r = bullets(ws, r, [tuple(x) for x in data.get("headline_claims", [])])
    r = head(ws, r, "Corrections to earlier versions")
    r = bullets(ws, r, [tuple(x) for x in data.get("corrections", [])])
    r = head(ws, r, "Where to look")
    r = note(ws, r, "1 The funnel  ·  2 Calling activity  ·  3 Test vs control  ·  "
                    "4 What customers say  ·  5 Method, corrections and caveats")

    # ---------- 1. The funnel ----------
    ws = sheet(wb, "1. The funnel", [30, 13, 12, 13, 12, 13, 12, 30])
    r = title(ws, 1, "The funnel -- unique users by step")
    cols, rows = _tbl(data.get("funnel_by_platform"))
    if rows:
        r = head(ws, r, "By platform")
        r = table(ws, r, cols, rows)
    cols, rows = _tbl(data.get("step_to_step"))
    if rows:
        r = head(ws, r, "Step-to-step conversion -- where customers are actually lost")
        r = table(ws, r, cols, rows)
    cols, rows = _tbl(data.get("dropoff_split"))
    if rows:
        r = head(ws, r, "Drop-off vs ineligibility split")
        r = note(ws, r, "Separate genuine behavioural drop-off from policy-driven "
                        "ineligibility at every step before reading a drop as a funnel problem.")
        r = table(ws, r, cols, rows)

    # ---------- 2. Calling activity ----------
    ws = sheet(wb, "2. Calling activity", [34, 14, 13, 14, 36])
    r = title(ws, 1, "Calling/contact activity -- and what 'connectivity' actually means")
    cols, rows = _tbl(data.get("calling_activity"))
    if rows:
        r = table(ws, r, cols, rows)

    # ---------- 3. Test vs control ----------
    ws = sheet(wb, "3. Test vs control", [26, 13, 13, 12, 11, 12, 34])
    r = title(ws, 1, "Does the campaign beat control?",
              "Equal observation window for every lead · skewed sources removed · "
              "pre-contact conversions excluded · two-proportion z-test, two-tailed.")
    cols, rows = _tbl(data.get("test_vs_control"))
    if rows:
        r = head(ws, r, "All platforms")
        r = table(ws, r, cols, rows)
    cols, rows = _tbl(data.get("test_vs_control_by_platform"))
    if rows:
        r = head(ws, r, "Split by platform")
        r = table(ws, r, cols, rows)

    # ---------- 4. What customers say ----------
    ws = sheet(wb, "4. What customers say", [32, 12, 11, 12, 11, 34])
    r = title(ws, 1, "What customers say, and which reasons convert")
    cols, rows = _tbl(data.get("reasons"))
    if rows:
        r = table(ws, r, cols, rows)
        r = note(ws, r, "Tags are not mutually exclusive; shares do not sum to 100%. "
                        "Outcome-adjacent tags (only possible after progressing past a "
                        "step) are excluded or greyed -- see references/reason-tagging.md.")

    # ---------- 5. Method ----------
    ws = sheet(wb, "5. Method & caveats", [118])
    r = title(ws, 1, "Method, corrections and caveats")
    r = head(ws, r, "Sources")
    r = bullets(ws, r, [tuple(x) for x in data.get("method_sources", [])])
    r = head(ws, r, "Caveats to state when presenting")
    r = bullets(ws, r, [tuple(x) for x in data.get("method_caveats", [])])

    wb.save(out_path)
    print("saved", out_path)


def sample_data():
    """Runnable placeholder data -- NOT real figures. Replace with your own pull/analysis."""
    return {
        "title": "Example campaign deep dive",
        "subtitle": "Rebuilt on live sources, equal observation window for every lead. "
                    "Replace this sample data with your own pull/analysis output.",
        "headline_claims": [
            ("Calling significantly lifts early-funnel steps.",
             "Placeholder figures -- see test-vs-control sheet."),
            ("It does not move the final conversion step.",
             "Placeholder figures -- see test-vs-control sheet."),
        ],
        "corrections": [
            ("Example correction entry.", "Why it mattered and what changed."),
        ],
        "funnel_by_platform": {
            "cols": ["Step", "app users", "app %", "web users", "web %", "ALL users", "ALL %"],
            "rows": [["Leads", 0, 100.0, 0, 100.0, 0, 100.0]],
        },
        "step_to_step": {
            "cols": ["Transition", "app %", "web %", "ALL %", "Read"],
            "rows": [["Step 1 to Step 2", 0.0, 0.0, 0.0, "placeholder"]],
        },
        "dropoff_split": {
            "cols": ["Step reached", "Users at step", "Progressed", "Flagged ineligible",
                     "TRUE drop-off", "True drop %"],
            "rows": [["Step 1", 0, 0, 0, 0, 0.0]],
        },
        "calling_activity": {
            "cols": ["Definition", "Numerator", "Denominator", "%", "When to use"],
            "rows": [["Per lead -- real conversation", 0, 0, 0.0, "placeholder"]],
        },
        "test_vs_control": {
            "cols": ["Step", "Test %", "Control %", "Diff pp", "Lift", "p-value", "Verdict"],
            "rows": [["Step 1", 0.0, 0.0, 0.0, 1.0, 1.0, "not significant"]],
        },
        "test_vs_control_by_platform": {
            "cols": ["Platform", "Step", "Test %", "Control %", "Diff pp", "p-value", "Verdict"],
            "rows": [["app", "Step 1", 0.0, 0.0, 0.0, 1.0, "not significant"]],
        },
        "reasons": {
            "cols": ["What the customer said", "Category", "Users", "Share %", "Conv %",
                     "vs control", "Note"],
            "rows": [["Placeholder reason", "UX", 0, 0.0, 0.0, 0.0, "placeholder"]],
        },
        "method_sources": [
            ("Cohort assignment -- a frozen snapshot.",
             "Used ONLY for who was test/control, platform, source, assignment timestamp. "
             "Every outcome is re-derived from live sources below."),
            ("Outcomes -- live event sources.", "Name your actual live sources here."),
        ],
        "method_caveats": [
            ("Control may be small.", "State power honestly; null results may be underpowered."),
            ("Reason tags are segmentation, not causation.",
             "Not mutually exclusive, keyword-derived from free text."),
        ],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", help="Path to a JSON file matching the documented shape. "
                                   "Omit to generate a placeholder sample workbook.")
    ap.add_argument("--out", default="Campaign_Deepdive.xlsx", help="Output .xlsx path.")
    args = ap.parse_args()

    if args.data:
        with open(args.data) as f:
            data = json.load(f)
    else:
        data = sample_data()

    build(data, args.out)


if __name__ == "__main__":
    main()
