"""Hasilkan API-ENDPOINT-MATRIX.docx dari API-ENDPOINT-MATRIX.md.

Jalankan: python3 gen_endpoint_matrix.py
DOCX adalah turunan; sunting MD lalu jalankan ulang generator ini.
"""

import re
from pathlib import Path

from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "API-ENDPOINT-MATRIX.md"
DST = ROOT / "API-ENDPOINT-MATRIX.docx"


def bersih(teks: str) -> str:
    return re.sub(r"[`*]", "", teks.strip())


doc = Document()
baris = SRC.read_text(encoding="utf-8").splitlines()
i = 0
while i < len(baris):
    potong = baris[i].strip()
    if not potong:
        i += 1
        continue

    if potong.startswith("```"):
        i += 1
        kode = []
        while i < len(baris) and not baris[i].strip().startswith("```"):
            kode.append(baris[i])
            i += 1
        i += 1
        par = doc.add_paragraph()
        run = par.add_run("\n".join(kode))
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        continue

    if potong.startswith("|"):
        tabel_baris = []
        while i < len(baris) and baris[i].strip().startswith("|"):
            sel = [s.strip() for s in baris[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", s) for s in sel):
                tabel_baris.append(sel)
            i += 1
        if tabel_baris:
            lebar = max(len(bar) for bar in tabel_baris)
            tabel = doc.add_table(rows=0, cols=lebar)
            tabel.style = "Table Grid"
            for bar in tabel_baris:
                sel = tabel.add_row().cells
                for j in range(lebar):
                    sel[j].text = bersih(bar[j]) if j < len(bar) else ""
        continue

    if potong.startswith("#"):
        level = len(potong) - len(potong.lstrip("#"))
        doc.add_heading(bersih(potong.lstrip("#")), level=min(level, 4))
    elif potong.startswith("- "):
        doc.add_paragraph(bersih(potong[2:]), style="List Bullet")
    elif potong.startswith("> "):
        doc.add_paragraph(bersih(potong[2:]), style="Intense Quote")
    else:
        doc.add_paragraph(bersih(potong))
    i += 1

doc.save(DST)
print(f"{DST.name}: {len(doc.paragraphs)} paragraf, {len(doc.tables)} tabel")
