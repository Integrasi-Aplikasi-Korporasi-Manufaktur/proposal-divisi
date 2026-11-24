#!/usr/bin/env python3
"""Render PATCH-GOOGLE-DOCS.md to a copy-paste-ready DOCX.

Only the Markdown subset used by the patch file is supported: headings,
paragraphs, blockquotes, bullets, numbered items, pipe tables, bold, and
inline code. Tables become real Word tables so they paste as tables into
Google Docs.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

TEMPLATE = "/home/primarizki/.omp/agent/skills/docx-engine/templates/academic_standard_a4.docx"
SOURCE = Path(__file__).resolve().with_name("PATCH-GOOGLE-DOCS.md")
DEFAULT_OUTPUT = Path(__file__).resolve().with_name("PATCH-GOOGLE-DOCS.docx")


def add_inline(paragraph, text: str, size_pt: float = 11.0) -> None:
    """Add text, honouring **bold** and `code` spans."""
    pattern = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")
    for part in pattern.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(size_pt - 0.5)
        else:
            run = paragraph.add_run(part)
        if run.font.size is None:
            run.font.size = Pt(size_pt)


def add_body(document, text: str, style: str | None = None, indent: float = 0.0) -> None:
    p = document.add_paragraph(style=style)
    if text.startswith("**") and ":" in text[:40]:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    add_inline(p, text)


def add_table(document, rows: list[list[str]]) -> None:
    if not rows:
        return
    cols = max(len(r) for r in rows)
    table = document.add_table(rows=len(rows), cols=cols)
    table.style = "Table Grid"
    table.autofit = True
    for r, values in enumerate(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            add_inline(p, values[c] if c < len(values) else "", size_pt=9.0)
            if r == 0:
                for run in p.runs:
                    run.bold = True
    document.add_paragraph().paragraph_format.space_after = Pt(0)


def flush_table(document, buffer: list[str]) -> None:
    if not buffer:
        return
    rows = []
    for line in buffer:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    add_table(document, rows)
    buffer.clear()


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else SOURCE
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else source.with_suffix(".docx")
    lines = source.read_text(encoding="utf-8").splitlines()
    document = docx.Document(TEMPLATE)

    for section in document.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.2)
        section.left_margin = Cm(2.4)
        section.right_margin = Cm(2.4)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)

    table_buffer: list[str] = []
    first_tab = True

    for raw in lines:
        line = raw.rstrip()
        if line.strip().startswith("|"):
            table_buffer.append(line)
            continue
        flush_table(document, table_buffer)

        if not line.strip():
            continue
        if line.strip() == "---":
            continue

        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if text.startswith("Tab ") and not first_tab:
                document.add_page_break()
            if text.startswith("Tab "):
                first_tab = False
            p = document.add_heading(level=level)
            p.paragraph_format.space_before = Pt(10 if level <= 2 else 6)
            p.paragraph_format.space_after = Pt(4)
            add_inline(p, text, size_pt=14 if level == 1 else 12)
            continue

        if line.startswith(">"):
            content = line[1:].lstrip()
            if content:
                add_body(document, content, indent=0.6)
            continue
        if line.startswith("- "):
            add_body(document, line[2:].strip(), style="List Bullet")
            continue
        if re.match(r"^\d+\.\s", line):
            add_body(document, line, style="List Number")
            continue

        add_body(document, line.strip())

    flush_table(document, table_buffer)
    document.save(str(output))
    print(output)


if __name__ == "__main__":
    main()
