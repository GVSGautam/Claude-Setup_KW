#!/usr/bin/env python3
"""Render Resume-Markdown to an editable one-page Word .docx.

Same source format as render.py (see its docstring). The Word output mirrors the
PDF geometry — same page size, margins, font, label-column width — so a bullet
that fits one line in the PDF also fits one line in Word.

Justification: every bullet is justified. A bullet whose measured fill ratio
clears --fill-threshold additionally gets Word's "Distributed" alignment, which
stretches the final (and for a one-liner, only) line flush to the right margin —
the Word equivalent of CSS text-align-last: justify. Fill ratios are measured by
rendering the same source through render.py and reading the real PDF geometry,
so the decision matches the PDF exactly.

Usage:
    python3 to_docx.py resume.md -o resume.docx
    python3 to_docx.py resume.md -o resume.docx --no-measure   # justify only
    python3 to_docx.py resume.md -o resume.docx --verify       # soffice -> PDF -> lint
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint as lintmod  # noqa: E402
import render as rendermod  # noqa: E402

BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
SOFFICE_CANDIDATES = [
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/opt/homebrew/bin/soffice",
    "/usr/bin/soffice",
]


def add_runs(par, text: str, size: float, font: str, bold=False, italic=False, color=None):
    """Append text to a paragraph, honouring **bold** and *italic* markup."""
    pos = 0
    pattern = re.compile(r"\*\*(.+?)\*\*|(?<!\*)\*([^*]+)\*(?!\*)")
    for m in pattern.finditer(text):
        if m.start() > pos:
            _run(par, text[pos : m.start()], size, font, bold, italic, color)
        if m.group(1) is not None:
            _run(par, m.group(1), size, font, True, italic, color)
        else:
            _run(par, m.group(2), size, font, bold, True, color)
        pos = m.end()
    if pos < len(text):
        _run(par, text[pos:], size, font, bold, italic, color)


def _run(par, text, size, font, bold, italic, color):
    r = par.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = RGBColor(*color)
    rpr = r._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rfonts.set(qn(attr), font)
    return r


def tight(par, before=0, after=0, line=1.08):
    pf = par.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    return par


def bottom_border(par):
    ppr = par._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    borders.append(bottom)
    ppr.append(borders)


def no_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        el.set(qn("w:sz"), "0")
        borders.append(el)
    tbl_pr.append(borders)
    for row in table.rows:
        for cell in row.cells:
            tc_pr = cell._tc.get_or_add_tcPr()
            margins = OxmlElement("w:tcMar")
            for side, width in (("top", 0), ("bottom", 0), ("start", 0), ("end", 60)):
                m = OxmlElement(f"w:{side}")
                m.set(qn("w:w"), str(width))
                m.set(qn("w:type"), "dxa")
                margins.append(m)
            tc_pr.append(margins)


def fix_table_width(table, widths_in: list[float]) -> None:
    """Pin column widths. Word ignores cell.width unless the layout is fixed and
    the grid itself carries the widths, which is why autofit=False alone leaves
    the text column narrower than intended."""
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)

    total = OxmlElement("w:tblW")
    total.set(qn("w:w"), str(int(sum(widths_in) * 1440)))
    total.set(qn("w:type"), "dxa")
    tbl_pr.append(total)

    grid = table._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        table._tbl.remove(grid)
    grid = OxmlElement("w:tblGrid")
    for w in widths_in:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(int(w * 1440)))
        grid.append(col)
    table._tbl.insert(list(table._tbl).index(tbl_pr) + 1, grid)

    for row in table.rows:
        for cell, w in zip(row.cells, widths_in):
            cell.width = Inches(w)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(w * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def measure_fill(source: Path, opt) -> dict[str, float]:
    """Fill ratio per bullet, measured on a PDF rendered from the same source."""
    name, header, sections = rendermod.parse(source.read_text(encoding="utf-8"))

    class O:
        pass

    o = O()
    for k, v in vars(opt).items():
        setattr(o, k, v)
    o.page = "Letter"
    o.margin = f"{opt.margin_in}in"
    o.font = f"'{opt.font}', Calibri, Carlito, Arial, sans-serif"
    o.font_size = opt.font_size
    o.line_height = "1.18"
    o.gap = 5.0
    o.bullet_gap = 1.2
    o.label_width = f"{opt.label_width_in}in"
    o.year_width = f"{opt.year_width_in}in"
    o.fill_threshold = opt.fill_threshold

    with tempfile.TemporaryDirectory() as td:
        pdf = Path(td) / "measure.pdf"
        rendermod.to_pdf(rendermod.build_html(name, header, sections, o), pdf, rendermod.find_chrome())
        _, bullets, _, _ = lintmod.extract_bullets(pdf)
        col_right: dict[int, float] = {}
        for b in bullets:
            key = round(b["text_x0"] / 6)
            col_right[key] = max(col_right.get(key, 0.0), b["x1"])
        ratios = {}
        for b in bullets:
            if b["lines"] > 1:
                # A wrapped bullet's last line is short; distributing it would
                # blow the final line apart. Leave it plain-justified.
                ratios[lintmod.norm_key(b["text"])] = 0.0
                continue
            right = col_right[round(b["text_x0"] / 6)]
            span = right - b["text_x0"]
            ratios[lintmod.norm_key(b["text"])] = (b["x1"] - b["text_x0"]) / span if span > 0 else 1.0
    return ratios


def strip_markup(text: str) -> str:
    return ITALIC.sub(r"\1", BOLD.sub(r"\1", text))


def build(source: Path, out: Path, opt) -> None:
    raw = source.read_text(encoding="utf-8")
    name, header, sections = rendermod.parse(raw)
    ratios = {} if opt.no_measure else measure_fill(source, opt)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left", "right", "top", "bottom"):
        setattr(sec, f"{side}_margin", Inches(opt.margin_in))
    text_width = 8.5 - 2 * opt.margin_in

    normal = doc.styles["Normal"]
    normal.font.name = opt.font
    normal.font.size = Pt(opt.font_size)
    tight(normal.paragraph_format and doc.add_paragraph(), 0, 0)
    doc.paragraphs[-1]._element.getparent().remove(doc.paragraphs[-1]._element)

    # ---- header -------------------------------------------------------
    p = tight(doc.add_paragraph(), 0, 1)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(p, name, opt.font_size + 7, opt.font, bold=True)
    for i, h in enumerate(header):
        p = tight(doc.add_paragraph(), 0, 0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        is_tagline = i == 0 and "@" not in h
        add_runs(
            p,
            h,
            opt.font_size if is_tagline else opt.font_size - 0.5,
            opt.font,
            bold=is_tagline,
        )

    def right_tab(par):
        par.paragraph_format.tab_stops.add_tab_stop(Inches(text_width), WD_TAB_ALIGNMENT.RIGHT)

    def emit_bullets(container, body_html_blocks, width_in):
        """Write bullet paragraphs into a cell or the document body."""
        for text in body_html_blocks:
            par = container.add_paragraph()
            tight(par, 0, opt.bullet_space_after, opt.line_spacing)
            pf = par.paragraph_format
            pf.left_indent = Inches(0.13)
            pf.first_line_indent = Inches(-0.13)
            key = lintmod.norm_key(text)
            fill = ratios.get(key, 0.0)
            par.alignment = (
                WD_ALIGN_PARAGRAPH.DISTRIBUTE
                if fill >= opt.fill_threshold and not opt.no_measure
                else WD_ALIGN_PARAGRAPH.JUSTIFY
            )
            _run(par, "\u2022\t", opt.font_size, opt.font, False, False, None)
            add_runs(par, text, opt.font_size, opt.font)

    # ---- sections -----------------------------------------------------
    for title, blocks in sections:
        h = tight(doc.add_paragraph(), opt.section_space_before, 1.5)
        add_runs(h, title.upper(), opt.font_size + 0.5, opt.font, bold=True)
        bottom_border(h)

        for b in blocks:
            if b.cls == "org":
                left, right = b.raw
                p = tight(doc.add_paragraph(), 3, 0)
                right_tab(p)
                add_runs(p, left, opt.font_size, opt.font, bold=True)
                if right:
                    _run(p, "\t", opt.font_size, opt.font, False, False, None)
                    add_runs(p, right, opt.font_size - 0.5, opt.font, color=(0x33, 0x33, 0x33))
                continue
            if b.cls == "role":
                left, right = b.raw
                p = tight(doc.add_paragraph(), 1, 0)
                right_tab(p)
                add_runs(p, left, opt.font_size, opt.font, bold=True, italic=True)
                if right:
                    _run(p, "\t", opt.font_size, opt.font, False, False, None)
                    add_runs(p, right, opt.font_size - 0.5, opt.font, color=(0x33, 0x33, 0x33))
                continue
            if b.cls == "context":
                p = tight(doc.add_paragraph(), 1, 1)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                add_runs(p, b.raw, opt.font_size - 0.5, opt.font, italic=True, color=(0x33, 0x33, 0x33))
                continue
            if b.cls == "para":
                p = tight(doc.add_paragraph(), 0, 2, opt.line_spacing)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                add_runs(p, b.raw, opt.font_size, opt.font)
                continue

            # bullet block, optionally with a left label and a right year column
            label, years, items = b.raw
            if label or years:
                cols = 1 + (1 if label else 0) + (1 if years else 0)
                table = doc.add_table(rows=1, cols=cols)
                table.alignment = WD_TABLE_ALIGNMENT.LEFT
                table.autofit = False
                widths = []
                if label:
                    widths.append(opt.label_width_in)
                widths.append(
                    text_width
                    - (opt.label_width_in if label else 0)
                    - (opt.year_width_in if years else 0)
                )
                if years:
                    widths.append(opt.year_width_in)
                cells = table.rows[0].cells
                idx = 0
                if label:
                    cell = cells[0]
                    cell.paragraphs[0].text = ""
                    lp = tight(cell.paragraphs[0], 0, 0, opt.line_spacing)
                    add_runs(lp, label, opt.font_size - 0.5, opt.font, bold=True)
                    idx = 1
                body = cells[idx]
                body.paragraphs[0]._element.getparent().remove(body.paragraphs[0]._element)
                emit_bullets(body, items, widths[idx])
                if years:
                    yc = cells[-1]
                    yp = tight(yc.paragraphs[0], 0, 0, opt.line_spacing)
                    yp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                    add_runs(yp, "\n".join(years), opt.font_size - 0.5, opt.font)
                no_table_borders(table)
                fix_table_width(table, widths)
            else:
                emit_bullets(doc, items, text_width)

    doc.save(str(out))


def find_soffice() -> str | None:
    for c in SOFFICE_CANDIDATES:
        if Path(c).exists():
            return c
    return None


def verify(docx: Path, source: Path) -> int:
    soffice = find_soffice()
    if not soffice:
        print("WARN  LibreOffice not found — cannot verify the Word layout.", file=sys.stderr)
        return 0
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", td, str(docx)],
            capture_output=True,
            text=True,
            timeout=180,
        )
        pdf = Path(td) / (docx.stem + ".pdf")
        if not pdf.exists():
            print("WARN  LibreOffice produced no PDF — skipping verification.", file=sys.stderr)
            return 0
        print(f"--- verifying rendered Word layout ({pdf.name}) ---")
        return subprocess.run(
            [sys.executable, str(Path(__file__).parent / "lint.py"), str(pdf), "--source", str(source)]
        ).returncode


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--font", default="Calibri")
    ap.add_argument("--font-size", type=float, default=10.0)
    ap.add_argument("--margin-in", type=float, default=0.45)
    ap.add_argument("--label-width-in", type=float, default=1.35)
    ap.add_argument("--year-width-in", type=float, default=0.42)
    ap.add_argument("--line-spacing", type=float, default=1.06)
    ap.add_argument("--bullet-space-after", type=float, default=1.2)
    ap.add_argument("--section-space-before", type=float, default=5.0)
    ap.add_argument("--fill-threshold", type=float, default=0.90)
    ap.add_argument("--no-measure", action="store_true", help="skip PDF measurement; justify only")
    ap.add_argument("--verify", action="store_true", help="convert back to PDF and lint it")
    args = ap.parse_args()

    src = Path(args.source).expanduser()
    out = Path(args.out).expanduser() if args.out else src.with_suffix(".docx")
    build(src, out, args)
    print(f"{out}  font={args.font} {args.font_size:g}pt")
    if args.verify:
        sys.exit(verify(out, src))


if __name__ == "__main__":
    main()
