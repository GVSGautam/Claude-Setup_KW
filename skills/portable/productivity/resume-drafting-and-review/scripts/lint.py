#!/usr/bin/env python3
"""Mechanical gate for a rendered resume. Judgement stays with the agent.

Checks (all measured on the RENDERED PDF, not guessed from the source):
  1. Page count > 1                                      -> FAIL
  2. A work-experience bullet wraps to a second line     -> WARN (FAIL with --strict)
  3. A bullet carries more than 2 numbers                -> WARN
  4. Per-role bullet count outside 2..6                  -> WARN
  5. Bottom whitespace: last text baseline vs page end   -> INFO (how much room is left)

Usage:
    python3 lint.py out.pdf [--source resume.md] [--strict]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pdfplumber

BULLET_GLYPHS = {"•", "◦", "‣", "▪", "∗"}
BULLET_CHARS = ("•", "◦", "‣", "▪", "-", "–", "∗", "*")
# A "number" = digit run with optional unit/scale, or a written scale token.
NUM = re.compile(
    r"(?<![A-Za-z0-9])"
    r"(?:[₹$€£]\s?)?\d[\d,.]*\s?"
    r"(?:%|x|k|K|mn|Mn|MN|bn|Bn|cr|Cr|CR|lakh|L|M|B|hrs?|hours?|ms|s|days?|months?|years?|\+)?"
    r"(?![A-Za-z0-9])"
)
# Tokens that are dates/tenure rather than impact metrics.
DATEISH = re.compile(
    r"\b(19|20)\d{2}\b|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b",
    re.I,
)


def count_numbers(text: str) -> int:
    body = DATEISH.sub(" ", text)
    return len(NUM.findall(body))


def lines_of(page) -> list[dict]:
    """Group words into visual lines by their vertical position."""
    words = page.extract_words(use_text_flow=False, keep_blank_chars=False)
    rows: list[dict] = []
    for w in sorted(words, key=lambda w: (round(w["top"], 1), w["x0"])):
        for r in rows:
            if abs(r["top"] - w["top"]) <= 2.0:
                r["words"].append(w)
                r["top"] = min(r["top"], w["top"])
                break
        else:
            rows.append({"top": w["top"], "words": [w]})
    out = []
    for r in sorted(rows, key=lambda r: r["top"]):
        ws = sorted(r["words"], key=lambda w: w["x0"])
        out.append(
            {
                "top": r["top"],
                "bottom": max(w["bottom"] for w in ws),
                "x0": ws[0]["x0"],
                "x1": max(w["x1"] for w in ws),
                "x0_second": ws[1]["x0"] if len(ws) > 1 else ws[0]["x0"],
                "words": ws,
                "text": " ".join(w["text"] for w in ws),
            }
        )
    return out


def bullet_split(row: dict) -> int | None:
    """Index of the bullet glyph in this row's words, if the row carries one.

    The first bullet of a labelled group shares its PDF line with the left-column
    label ("Pipelines  • Cut data processing..."), so the glyph is not always the
    row's first word.
    """
    for i, w in enumerate(row["words"]):
        if w["text"] in BULLET_GLYPHS:
            return i
    if row["text"].lstrip().startswith(BULLET_CHARS):
        return 0
    return None


def extract_bullets(pdf_path: Path):
    """Return [(page_no, text, line_count, x0)] for every bullet in the document."""
    bullets = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        pages = len(pdf.pages)
        last_bottom = 0.0
        page_height = pdf.pages[0].height
        for pno, page in enumerate(pdf.pages, 1):
            rows = lines_of(page)
            if rows:
                last_bottom = rows[-1]["bottom"]
                page_height = page.height
            cur = None
            for r in rows:
                idx = bullet_split(r)
                if idx is not None:
                    if cur:
                        bullets.append(cur)
                    tail = r["words"][idx + 1 :]
                    if not tail:
                        cur = None
                        continue
                    cur = {
                        "page": pno,
                        "text": " ".join(w["text"] for w in tail),
                        "lines": 1,
                        "x0": r["words"][idx]["x0"],
                        "x1": max(w["x1"] for w in tail),
                        "text_x0": tail[0]["x0"],
                        "last_top": r["top"],
                    }
                    continue
                # A continuation line of a wrapped bullet sits in the text
                # column (indented past the bullet glyph) and directly below.
                if (
                    cur
                    and abs(r["x0"] - cur["text_x0"]) < 3.0
                    and 0 < r["top"] - cur["last_top"] < 24
                ):
                    cur["lines"] += 1
                    cur["text"] += " " + r["text"]
                    cur["x1"] = max(cur["x1"], r["x1"])
                    cur["last_top"] = r["top"]
                    continue
                if cur:
                    bullets.append(cur)
                    cur = None
            if cur:
                bullets.append(cur)
    return pages, bullets, page_height, last_bottom


def source_experience_bullets(src: str, section_re: str) -> set[str]:
    """Normalised prefixes of bullets that live under an experience section."""
    want = re.compile(section_re, re.I)
    keys: set[str] = set()
    in_exp = False
    for line in src.splitlines():
        if line.startswith("## "):
            in_exp = bool(want.search(line[3:]))
        elif in_exp and line.startswith("- "):
            keys.add(norm_key(line[2:]))
    return keys


def norm_key(text: str) -> str:
    plain = re.sub(r"[*_`\[\]]", "", text)
    return re.sub(r"\s+", " ", plain).strip().lower()[:40]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--source", default=None, help="the .md source, for per-role counts and section scoping")
    ap.add_argument("--strict", action="store_true", help="treat wrapped experience bullets as failures")
    ap.add_argument("--experience-section", default=r"experience", help="regex matching experience headings")
    ap.add_argument(
        "--fill-threshold",
        type=float,
        default=0.90,
        help="warn when a one-line experience bullet fills less than this fraction of its column",
    )
    args = ap.parse_args()

    pdf = Path(args.pdf).expanduser()
    pages, bullets, page_h, last_bottom = extract_bullets(pdf)

    src = Path(args.source).expanduser().read_text(encoding="utf-8") if args.source else None
    exp_keys = source_experience_bullets(src, args.experience_section) if src else None

    fails: list[str] = []
    warns: list[str] = []
    notes: list[str] = []

    if pages > 1:
        fails.append(f"PAGES: {pages} pages. Hard rule is one. Cut content or shrink type.")

    wrapped = []
    # Right edge of each text column: the widest bullet sharing that left edge.
    col_right: dict[int, float] = {}
    for b in bullets:
        key = round(b["text_x0"] / 6)
        col_right[key] = max(col_right.get(key, 0.0), b["x1"])

    for b in bullets:
        is_exp = True if exp_keys is None else norm_key(b["text"]) in exp_keys
        if b["lines"] > 1:
            wrapped.append(b)
            msg = f"WRAPS to {b['lines']} lines ({len(b['text'])} chars): {b['text'][:100]}…"
            if is_exp:
                (fails if args.strict else warns).append(msg)
            else:
                notes.append("outside experience, " + msg)
        elif is_exp:
            right = col_right[round(b["text_x0"] / 6)]
            span = right - b["text_x0"]
            fill = (b["x1"] - b["text_x0"]) / span if span > 0 else 1.0
            if fill < args.fill_threshold:
                short_by = int(round((1 - fill) * len(b["text"])))
                warns.append(
                    f"SHORT LINE fills {fill:.0%} of the column (~{short_by} chars of room): "
                    f"{b['text'][:100]}…"
                )
        n = count_numbers(b["text"])
        if n > 2:
            warns.append(f"{n} NUMBERS in one bullet: {b['text'][:100]}…")

    fitting = [len(b["text"]) for b in bullets if b["lines"] == 1]
    if fitting:
        notes.append(f"longest bullet that fits on one line: {max(fitting)} chars")

    if src:
        role, count = None, 0
        for line in src.splitlines() + ["#### __END__"]:
            if line.startswith("#### "):
                if role and not (2 <= count <= 6):
                    warns.append(f"ROLE '{role}' has {count} bullets (aim 2–6).")
                role, count = line[5:].split("|")[0].strip(), 0
            elif line.startswith("- ") and role:
                count += 1

    room = page_h - last_bottom
    print(f"pages={pages}  bullets={len(bullets)}  wrapped={len(wrapped)}  bottom_whitespace={room:.0f}pt")
    for f in fails:
        print(f"FAIL  {f}")
    for w in warns:
        print(f"WARN  {w}")
    for n in notes:
        print(f"INFO  {n}")
    if not fails and not warns:
        print("OK    every mechanical rule passes.")
    if room > 90 and pages == 1:
        print(f"INFO  {room:.0f}pt of empty space at the bottom — room for another role or sub-section.")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
