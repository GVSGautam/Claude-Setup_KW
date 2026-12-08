#!/usr/bin/env python3
"""Render a resume written in Resume-Markdown (.rmd.md) to a 1-page PDF.

Source format
-------------
    # Full Name
    Tagline line (optional)
    contact | contact | contact        <- any lines before the first '##'

    ## EXPERIENCE
    ### Org Name | Location
    #### Role Title | Jul 2023 - Present | 29 months
    @ Group Label                      <- left-column sub-section label
    > Context line                     <- optional 'why', italic, full width
    - Bullet text
    - Bullet with a year tag [[2023]]  <- right-aligned year column

    ## SKILLS
    - Languages: Python, SQL           <- 'Label: value' renders two-column

Usage
-----
    python3 render.py resume.md -o out.pdf [--autofit] [--font-size 10]
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

YEAR_TAG = re.compile(r"\s*\[\[([^\]]+)\]\]\s*$")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")


def find_chrome() -> str:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("No Chrome/Chromium found — install one or pass --chrome PATH.")


def inline(text: str) -> str:
    out = html.escape(text)
    out = BOLD.sub(r"<strong>\1</strong>", out)
    out = ITALIC.sub(r"<em>\1</em>", out)
    return out


def split_year(text: str) -> tuple[str, str]:
    m = YEAR_TAG.search(text)
    if not m:
        return text, ""
    return text[: m.start()].rstrip(), m.group(1)


class Block:
    """One rendered row: optional left label, body html, optional right year.

    `raw` carries the same content unrendered (plain strings / lists) so other
    back-ends — to_docx.py — can build from the one parser instead of
    re-implementing the format.
    """

    def __init__(self, label: str = "", body: str = "", year: str = "", cls: str = "", raw=None):
        self.label, self.body, self.year, self.cls = label, body, year, cls
        self.raw = raw


def parse(src: str):
    name = ""
    header: list[str] = []
    sections: list[tuple[str, list[Block]]] = []
    cur: list[Block] | None = None
    pending_label = ""
    bullets: list[str] = []

    def flush_bullets():
        nonlocal bullets, pending_label
        if not bullets:
            return
        items = []
        years = []
        raw_items = []
        for b in bullets:
            txt, yr = split_year(b)
            items.append(f'<li><span class="bdot">\u2022</span>{inline(txt)}</li>')
            raw_items.append(txt)
            if yr:
                years.append(yr)
        cur.append(
            Block(
                label=inline(pending_label) if pending_label else "",
                body="<ul>" + "".join(items) + "</ul>",
                year="<br>".join(html.escape(y) for y in years),
                cls="bullets",
                raw=(pending_label, years, raw_items),
            )
        )
        bullets = []
        pending_label = ""

    for raw in src.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if line.startswith("# ") and not name:
            name = line[2:].strip()
            continue
        if line.startswith("## "):
            if cur is not None:
                flush_bullets()
            cur = []
            sections.append((line[3:].strip(), cur))
            continue
        if cur is None:
            header.append(line.strip())
            continue
        if line.startswith("### "):
            flush_bullets()
            parts = [p.strip() for p in line[4:].split("|")]
            left = parts[0]
            right = " | ".join(parts[1:])
            cur.append(
                Block(
                    body=f'<div class="orgline"><span class="org">{inline(left)}</span>'
                    f'<span class="orgmeta">{inline(right)}</span></div>',
                    cls="org",
                    raw=(left, right),
                )
            )
            continue
        if line.startswith("#### "):
            flush_bullets()
            parts = [p.strip() for p in line[5:].split("|")]
            role = parts[0]
            meta_raw = " | ".join(parts[1:])
            meta = " &nbsp;|&nbsp; ".join(inline(p) for p in parts[1:])
            cur.append(
                Block(
                    body=f'<div class="roleline"><span class="role">{inline(role)}</span>'
                    f'<span class="rolemeta">{meta}</span></div>',
                    cls="role",
                    raw=(role, meta_raw),
                )
            )
            continue
        if line.startswith("@ "):
            flush_bullets()
            pending_label = line[2:].strip()
            continue
        if line.startswith("> "):
            flush_bullets()
            cur.append(
                Block(
                    body=f'<div class="context">{inline(line[2:].strip())}</div>',
                    cls="context",
                    raw=line[2:].strip(),
                )
            )
            continue
        if line.startswith("- "):
            bullets.append(line[2:].strip())
            continue
        flush_bullets()
        cur.append(Block(body=f'<p class="para">{inline(line.strip())}</p>', cls="para", raw=line.strip()))

    if cur is not None:
        flush_bullets()
    return name, header, sections


CSS = """
@page {{ size: {page}; margin: {margin}; }}
* {{ box-sizing: border-box; }}
body {{
  font-family: {font};
  font-size: {fs}pt;
  line-height: {lh};
  color: #111;
  margin: 0;
  -webkit-print-color-adjust: exact;
}}
h1 {{ font-size: {h1}pt; margin: 0 0 1pt 0; letter-spacing: .3px; font-weight: 700; }}
.header {{ text-align: center; margin-bottom: {gap}pt; }}
.header .sub {{ font-size: {fs}pt; font-weight: 600; }}
.header .contact {{ font-size: {small}pt; color: #333; }}
h2 {{
  font-size: {h2}pt; font-weight: 700; text-transform: uppercase;
  letter-spacing: .6px; margin: {gap}pt 0 2pt 0; padding-bottom: 1pt;
  border-bottom: .8pt solid #111;
}}
.row {{ display: grid; grid-template-columns: {labelw} 1fr {yearw}; column-gap: 6pt; }}
.row.noyear {{ grid-template-columns: {labelw} 1fr; }}
.row.nolabel {{ grid-template-columns: 1fr {yearw}; }}
.row.plain {{ display: block; }}
.label {{ font-weight: 700; font-size: {small}pt; padding-top: .5pt; }}
.year {{ font-size: {small}pt; text-align: right; white-space: nowrap; }}
ul {{ margin: 0; padding-left: 0; list-style: none; }}
li {{
  margin: 0 0 {bgap}pt 0; position: relative; padding-left: 8pt;
  text-align: justify;
}}
/* A bullet that nearly fills its column is stretched to the right edge so the
   block reads as a justified rectangle. Applied by the inline script below only
   when the natural fill ratio clears --fill-threshold, so short lines are left
   ragged (and flagged by lint.py) instead of being blown apart. */
li.flush {{ text-align-last: justify; }}
li.short {{ text-align-last: left; }}
.para {{ margin: 0 0 2pt 0; text-align: justify; }}
/* real text bullet, not a ::marker, so it lands in the PDF text layer and
   lint.py can detect where each bullet starts */
.bdot {{ position: absolute; left: 0; top: 0; font-size: {small}pt; }}
.orgline, .roleline {{ display: flex; justify-content: space-between; align-items: baseline; }}
.orgline {{ margin-top: {gap}pt; }}
.org {{ font-weight: 700; }}
.orgmeta {{ font-size: {small}pt; color: #333; }}
.role {{ font-weight: 600; font-style: italic; }}
.rolemeta {{ font-size: {small}pt; color: #333; }}
.context {{ font-size: {small}pt; font-style: italic; color: #333; margin: 1pt 0; }}
"""

# Runs inside Chrome before the PDF is printed. Measures the natural width of
# every single-line bullet and stretches only those already close to the column
# edge, so the right margin reads flush without mangling genuinely short lines.
FILL_SCRIPT = """
<script>
(function () {
  var THRESHOLD = __THRESHOLD__;
  var probe = document.createElement('span');
  probe.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;left:-9999px;';
  document.body.appendChild(probe);
  document.querySelectorAll('li').forEach(function (li) {
    var avail = li.clientWidth - parseFloat(getComputedStyle(li).paddingLeft || 0);
    var cs = getComputedStyle(li);
    probe.style.font = cs.font;
    probe.style.letterSpacing = cs.letterSpacing;
    probe.innerHTML = li.innerHTML.replace(/<span class="bdot">[^<]*<\\/span>/, '');
    var natural = probe.getBoundingClientRect().width;
    var lineCount = Math.round(li.getBoundingClientRect().height / parseFloat(cs.lineHeight));
    var ratio = lineCount > 1 ? 1 : natural / avail;
    li.setAttribute('data-fill', ratio.toFixed(3));
    li.classList.add(ratio >= THRESHOLD ? 'flush' : 'short');
  });
  probe.remove();
})();
</script>
"""


def build_html(name, header, sections, opt) -> str:
    fs = opt.font_size
    parts = [
        "<!doctype html><html><head><meta charset='utf-8'><style>",
        CSS.format(
            page=opt.page,
            margin=opt.margin,
            font=opt.font,
            fs=f"{fs:g}",
            small=f"{fs - 0.5:g}",
            h1=f"{fs + 7:g}",
            h2=f"{fs + 0.5:g}",
            lh=opt.line_height,
            gap=f"{opt.gap:g}",
            bgap=f"{opt.bullet_gap:g}",
            labelw=opt.label_width,
            yearw=opt.year_width,
        ),
        "</style></head><body>",
        f"<div class='header'><h1>{inline(name)}</h1>",
    ]
    for i, h in enumerate(header):
        cls = "sub" if i == 0 and "@" not in h else "contact"
        parts.append(f"<div class='{cls}'>{inline(h)}</div>")
    parts.append("</div>")

    for title, blocks in sections:
        parts.append(f"<h2>{inline(title)}</h2>")
        for b in blocks:
            if b.cls in ("org", "role", "context", "para"):
                parts.append(b.body)
                continue
            if b.label and b.year:
                parts.append(
                    f"<div class='row'><div class='label'>{b.label}</div>"
                    f"<div class='content'>{b.body}</div>"
                    f"<div class='year'>{b.year}</div></div>"
                )
            elif b.label:
                parts.append(
                    f"<div class='row noyear'><div class='label'>{b.label}</div>"
                    f"<div class='content'>{b.body}</div></div>"
                )
            elif b.year:
                parts.append(
                    f"<div class='row nolabel'><div class='content'>{b.body}</div>"
                    f"<div class='year'>{b.year}</div></div>"
                )
            else:
                parts.append(f"<div class='row plain'><div class='content'>{b.body}</div></div>")
    parts.append(FILL_SCRIPT.replace("__THRESHOLD__", str(opt.fill_threshold)))
    parts.append("</body></html>")
    return "".join(parts)


def to_pdf(html_text: str, out: Path, chrome: str) -> None:
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "resume.html"
        src.write_text(html_text, encoding="utf-8")
        profile = Path(td) / "prof"
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={profile}",
            "--no-pdf-header-footer",
            "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=4000",
            f"--print-to-pdf={out}",
            src.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if not out.exists():
            sys.exit(f"Chrome failed to produce a PDF:\n{res.stderr[-2000:]}")


def page_count(pdf: Path) -> int:
    from pypdf import PdfReader

    return len(PdfReader(str(pdf)).pages)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--html-out", default=None, help="also write the intermediate HTML here")
    ap.add_argument("--page", default="Letter")
    ap.add_argument("--margin", default="0.45in")
    ap.add_argument("--font", default="'Helvetica Neue', Helvetica, Arial, sans-serif")
    ap.add_argument("--font-size", type=float, default=10.0)
    ap.add_argument("--line-height", default="1.22")
    ap.add_argument("--gap", type=float, default=5.0, help="vertical gap before section headings")
    ap.add_argument("--bullet-gap", type=float, default=1.2)
    ap.add_argument("--label-width", default="1.35in")
    ap.add_argument("--year-width", default="0.42in")
    ap.add_argument("--chrome", default=None)
    ap.add_argument(
        "--fill-threshold",
        type=float,
        default=0.90,
        help="stretch a one-line bullet to the right edge once it naturally fills "
        "this fraction of the column (0 disables, 1 never stretches)",
    )
    ap.add_argument("--autofit", action="store_true", help="shrink font until it fits one page")
    ap.add_argument("--min-font-size", type=float, default=8.0)
    args = ap.parse_args()

    src_path = Path(args.source).expanduser()
    out = Path(args.out).expanduser() if args.out else src_path.with_suffix(".pdf")
    chrome = args.chrome or find_chrome()
    name, header, sections = parse(src_path.read_text(encoding="utf-8"))

    size = args.font_size
    while True:
        args.font_size = size
        doc = build_html(name, header, sections, args)
        if args.html_out:
            Path(args.html_out).expanduser().write_text(doc, encoding="utf-8")
        to_pdf(doc, out, chrome)
        pages = page_count(out)
        if not args.autofit or pages <= 1 or size <= args.min_font_size:
            break
        size = round(size - 0.25, 2)

    print(f"{out}  font-size={size:g}pt  pages={pages}")
    if pages > 1:
        print(f"WARNING: {pages} pages — cut content, this resume is not a one-pager.", file=sys.stderr)


if __name__ == "__main__":
    main()
