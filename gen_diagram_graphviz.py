#!/usr/bin/env python3
"""Bangkitkan diagram Bab II modul Keuangan memakai DOT Graphviz.

Gambar 2.1.2 (ERD) memakai sumber Draw.io:
diagram/gambar-2-1-2-erd.drawio -> PNG/SVG lewat `drawio -x`.

Jalankan: uv run --with graphviz python gen_diagram_graphviz.py
Hasil Graphviz: folder diagram/ berisi .dot, .svg, dan .png.
Hasil ERD: .drawio, .svg, .png.

Biner `dot` dicari di PATH. Bila tidak ada, skrip memakai salinan lokal
di tools/graphviz/root (disiapkan tanpa sudo lewat apt-get download + dpkg-deb -x).
"""

from __future__ import annotations

import html
import os
import shutil
import subprocess
import struct
from contextlib import contextmanager
from pathlib import Path

import graphviz

BASE = Path(__file__).resolve().parent
OUT = BASE / "diagram"
BUNDLED = BASE / "tools" / "graphviz" / "root"
FONT = "Noto Sans"

LEGIBILITY_MIN_PT = 7
LEGIBILITY_FONT = {
    "gambar-2-1-1-arsitektur": 14,
    "gambar-2-2-1-persetujuan-anggaran": 14,
    "gambar-2-2-2-riwayat-anggaran": 13,
    "gambar-2-3-1-pembayaran-payroll": 14,
    "gambar-2-3-2-daftar-tagihan-payroll": 13,
    "gambar-2-3-3-status-pembayaran-payroll": 13,
    "gambar-2-4-1-limit-kredit": 14,
    "gambar-2-4-2-invoice-pelunasan": 14,
    "gambar-2-4-3-pencatatan-pembayaran": 13,
    "gambar-2-5-1-kredensial-audit-log": 14,
    "gambar-2-5-2-audit-log": 13,
    "gambar-2-6-1-swimlane-end-to-end": 20,
    "gambar-2-6-2-peta-api": 14,
    "gambar-2-6-3-dp-credit-note": 14,
    "gambar-2-6-4-anggaran-konsinyasi": 14,
    "gambar-2-6-5-status-close": 14,
}

# isi, garis tepi, warna teks — empat peran divisi tidak boleh bertabrakan
C = {
    "fin": ("#E6F0FA", "#1D4ED8", "#153A63"),
    "hrm": ("#EDE9FE", "#6D28D9", "#3B1A75"),
    "crm": ("#FEF3C7", "#B45309", "#6B3A05"),
    "scm": ("#DCFCE7", "#15803D", "#134E2A"),
    "dec": ("#FFF1D6", "#C27914", "#7A4A05"),
    "ok": ("#D1FAE5", "#047857", "#065F46"),
    "bad": ("#FEE2E2", "#B91C1C", "#7F1D1D"),
    "neutral": ("#F1F5F9", "#475569", "#1E293B"),
    "dark": ("#1E293B", "#1E293B", "#FFFFFF"),
}

CLUSTER_TINT = {
    "fin": ("#EFF6FF", "#1D4ED8", "#1E3A8A"),
    "hrm": ("#FAF8FF", "#7C3AED", "#5B21B6"),
    "crm": ("#FFFBEB", "#D97706", "#92400E"),
    "scm": ("#F0FDF4", "#16A34A", "#166534"),
    "neutral": ("#F8FAFC", "#94A3B8", "#475569"),
}


def theme(g: graphviz.Digraph, rankdir: str = "TB", compound: bool = False) -> None:
    g.attr(
        dpi="130",
        bgcolor="white",
        rankdir=rankdir,
        splines="spline",
        nodesep="0.35",
        ranksep="0.60",
        fontname=FONT,
    )
    if compound:
        g.attr(compound="true")
    g.attr(
        "node",
        fontname=FONT,
        fontsize="14",
        shape="box",
        style="rounded,filled",
        margin="0.18,0.10",
        penwidth="1.1",
    )
    g.attr("edge", fontname=FONT, fontsize="11", color="#64748B", penwidth="1.1", arrowsize="0.65")


def box(g, key: str, label: str, kind: str = "neutral", shape: str = "box", **kw):
    fill, border, text = C[kind]
    attrs = dict(
        label=label,
        shape=shape,
        style="rounded,filled",
        fillcolor=fill,
        color=border,
        fontcolor=text,
    )
    attrs.update(kw)
    g.node(key, **attrs)


def diamond(g, key: str, label: str, kind: str = "dec", **kw):
    box(g, key, label, kind, shape="diamond", **kw)


@contextmanager
def cluster(g, name: str, label: str, kind: str = "neutral", **kw):
    fill, border, text = CLUSTER_TINT[kind]
    attrs = dict(
        label=label,
        style="rounded,filled",
        fillcolor=fill,
        color=border,
        fontcolor=text,
        fontname=FONT,
        fontsize="13",
        labeljust="l",
        penwidth="1.1",
    )
    attrs.update(kw)
    with g.subgraph(name=name) as c:
        c.attr(**attrs)
        yield c


def arrow(g, a: str, b: str, label: str = "", dashed: bool = False, color: str | None = None,
          constraint: bool | None = None, **kw):
    attrs = dict(kw)
    if label:
        attrs["label"] = label
    if dashed:
        attrs["style"] = "dashed"
    if color:
        attrs["color"] = color
    if constraint is not None:
        attrs["constraint"] = "true" if constraint else "false"
    g.edge(a, b, **attrs)


def same_rank(g, *keys) -> None:
    """Letakkan node pada satu baris tanpa mengubah atributnya."""
    with g.subgraph() as s:
        s.attr(rank="same")
        for key in keys:
            s.node(key)


def table_label(title: str, rows: list[str], kind: str) -> str:
    fill, border, _ = C[kind]
    body = "".join(
        '<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + html.escape(r) + "</TD></TR>" for r in rows
    )
    return (
        '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" '
        f'COLOR="{border}" BGCOLOR="#FFFFFF">'
        f'<TR><TD BGCOLOR="{fill}"><B>{html.escape(title)}</B></TD></TR>'
        f"{body}</TABLE>>"
    )


def ui_table(g, name: str, judul: str, subjudul: str, kolom: list[str],
             baris: list[list[str]], catatan: str = "") -> None:
    n = len(kolom)
    lebar = max(80, 600 // n)
    head = "".join(
        f'<TD WIDTH="{lebar}" BGCOLOR="#DCE6F1"><FONT POINT-SIZE="13"><B>{html.escape(k)}</B></FONT></TD>'
        for k in kolom
    )
    isi = ""
    for row in baris:
        cells = ""
        for cell in row:
            teks, warna = cell if isinstance(cell, tuple) else (cell, "#1E293B")
            cells += (
                f'<TD ALIGN="LEFT"><FONT POINT-SIZE="13" COLOR="{warna}">'
                f"{html.escape(teks)}</FONT></TD>"
            )
        isi += f"<TR>{cells}</TR>"
    kaki = (
        f'<TR><TD COLSPAN="{n}" ALIGN="LEFT" BGCOLOR="#F8FAFC">'
        f'<FONT POINT-SIZE="11">{html.escape(catatan)}</FONT></TD></TR>' if catatan else ""
    )
    label = (
        '<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" COLOR="#94A3B8">'
        f'<TR><TD COLSPAN="{n}" BGCOLOR="#1D4ED8"><FONT POINT-SIZE="15" COLOR="white">'
        f"<B>{html.escape(judul)}</B></FONT></TD></TR>"
        f'<TR><TD COLSPAN="{n}" ALIGN="LEFT" BGCOLOR="#E6F0FA">'
        f'<FONT POINT-SIZE="13">{html.escape(subjudul)}</FONT></TD></TR>'
        f"<TR>{head}</TR>{isi}{kaki}</TABLE>>"
    )
    g.node(name, label=label, shape="none", margin="0")



def theme_compact(g: graphviz.Digraph, rankdir: str = "TB", compound: bool = False) -> None:
    """Layout padat dan simetris untuk diagram yang diperbaiki."""
    g.attr(
        dpi="130", bgcolor="white", rankdir=rankdir, splines="ortho",
        nodesep="0.22", ranksep="0.40", fontname=FONT,
    )
    if compound:
        g.attr(compound="true")
    g.attr(
        "node", fontname=FONT, fontsize="15", shape="box",
        style="rounded,filled", margin="0.12,0.06", penwidth="1.0",
    )
    g.attr("edge", fontname=FONT, fontsize="11", color="#64748B", penwidth="1.0", arrowsize="0.6")


def esc_lines(text: object) -> str:
    """Escape tiap baris lalu gabung dengan <BR/> untuk label HTML."""
    return "<BR/>".join(html.escape(part) for part in str(text).split("\n"))


def wrap_label(text: str, width: int = 26, max_lines: int = 3) -> str:
    """Potong label menjadi beberapa baris pendek agar tidak bertumpuk."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        if len(current) + len(word) + 1 <= width:
            current = f"{current} {word}".strip()
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: width - 1] + "…"
    return "\n".join(lines)


def legend_table(g, name: str, judul: str, kolom: list[str], baris: list[list[str]],
                 catatan: str = "") -> None:
    """Tabel legenda ringkas: font 9, padding 3, tanpa baris panjang."""
    n = len(kolom)
    head = "".join(
        f'<TD BGCOLOR="#E2E8F0"><FONT POINT-SIZE="14"><B>{html.escape(k)}</B></FONT></TD>'
        for k in kolom
    )
    body = ""
    for row in baris:
        cells = "".join(
            f'<TD ALIGN="LEFT" BALIGN="LEFT"><FONT POINT-SIZE="14">{esc_lines(c)}</FONT></TD>'
            for c in row
        )
        body += f"<TR>{cells}</TR>"
    kaki = (
        f'<TR><TD COLSPAN="{n}" ALIGN="LEFT" BGCOLOR="#F8FAFC">'
        f'<FONT POINT-SIZE="14">{html.escape(catatan)}</FONT></TD></TR>'
        if catatan else ""
    )
    label = (
        '<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3" COLOR="#94A3B8">'
        f'<TR><TD COLSPAN="{n}" BGCOLOR="#E6F0FA">'
        f'<FONT POINT-SIZE="14"><B>{html.escape(judul)}</B></FONT></TD></TR>'
        f"<TR>{head}</TR>{body}{kaki}</TABLE>>"
    )
    g.node(name, label=label, shape="none", margin="0")


def flow_table(g, name: str, judul: str, subjudul: str,
               baris: list[tuple[str, str, str]], catatan: str = "") -> None:
    """Alur dua lajur dalam satu tabel: pemicu kiri, aksi Keuangan kanan."""
    cols = '<TR>\
<TD WIDTH="26" BGCOLOR="#1E293B"><FONT POINT-SIZE="14" COLOR="white"><B>No</B></FONT></TD>\
<TD WIDTH="190" BGCOLOR="#E2E8F0"><FONT POINT-SIZE="14"><B>Pemicu / Mitra</B></FONT></TD>\
<TD WIDTH="20" BGCOLOR="#E2E8F0"></TD>\
<TD WIDTH="250" BGCOLOR="#1D4ED8"><FONT POINT-SIZE="14" COLOR="white"><B>Aksi Keuangan / Hasil</B></FONT></TD>\
</TR>'
    rows = ""
    for no, kiri, kanan in baris:
        rows += (
            '<TR>'
            f'<TD ALIGN="CENTER" BGCOLOR="#F8FAFC"><FONT POINT-SIZE="14">{html.escape(no)}</FONT></TD>'
            f'<TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="#FEF3C7">'
            f'<FONT POINT-SIZE="14" COLOR="#6B3A05">{esc_lines(kiri)}</FONT></TD>'
            '<TD ALIGN="CENTER" BGCOLOR="#FFFFFF"><FONT POINT-SIZE="14">→</FONT></TD>'
            f'<TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="#E6F0FA">'
            f'<FONT POINT-SIZE="14" COLOR="#153A63">{esc_lines(kanan)}</FONT></TD>'
            '</TR>'
        )
    kaki = (
        '<TR><TD COLSPAN="4" ALIGN="LEFT" BGCOLOR="#F8FAFC">'
        f'<FONT POINT-SIZE="14">{html.escape(catatan)}</FONT></TD></TR>'
        if catatan else ""
    )
    label = (
        '<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3" COLOR="#94A3B8">'
        '<TR><TD COLSPAN="4" BGCOLOR="#E6F0FA">'
        f'<FONT POINT-SIZE="15"><B>{html.escape(judul)}</B></FONT></TD></TR>'
        f'<TR><TD COLSPAN="4" ALIGN="LEFT" BGCOLOR="#FFFFFF">'
        f'<FONT POINT-SIZE="14">{html.escape(subjudul)}</FONT></TD></TR>'
        + cols + rows + kaki + "</TABLE>>"
    )
    g.node(name, label=label, shape="none", margin="0")



# --------------------------------------------------------------------------
# Gambar 2.1.1 — Arsitektur sistem
# --------------------------------------------------------------------------
def arsitektur() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_1_1")
    theme(g, rankdir="TB", compound=True)
    g.attr(splines="ortho", nodesep="0.35", ranksep="0.42")
    g.attr("node", fontsize="13", margin="0.12,0.06")

    box(g, "staf", "Staf Keuangan\n(browser)", "neutral", shape="box")
    with cluster(g, "cluster_mitra", "Sistem Mitra", "neutral") as c:
        box(c, "hrm", "HRM\nKelompok 12", "hrm")
        box(c, "crm", "CRM\nKelompok 7", "crm")
        box(c, "scm", "SCM\nKelompok 8", "scm")
        same_rank(c, "hrm", "crm", "scm")
    with cluster(g, "cluster_fin", "Aplikasi Keuangan (FastAPI)", "fin") as c:
        box(c, "ui", "Lapisan Tampilan\nJinja2 + Tailwind\nDashboard · Anggaran · Payroll\nPiutang · Utang · Jurnal · Laporan", "fin")
        box(c, "api", "Lapisan REST API\n/oauth/token · /v1/*\nJSON · Bearer · X-Request-ID", "fin")
        box(c, "svc", "Lapisan Layanan\nAturan bisnis · jurnal otomatis\nDP · credit note · period close\nmaker–checker", "fin")
        box(c, "hub", "Integration Hub\ncallback ke mitra\naudit log append-only", "fin")
        box(c, "db", "Basis Data Keuangan\nSQLite\nhanya diakses\nlapisan layanan", "neutral",
            shape="cylinder", style="filled")
        same_rank(c, "ui", "api")
        same_rank(c, "hub", "db")

    arrow(g, "staf", "ui", label="HTTP")
    arrow(g, "hrm", "api", label="anggaran\npayroll", color=C["hrm"][1])
    arrow(g, "crm", "api", label="limit\ninvoice", color=C["crm"][1])
    arrow(g, "scm", "api", label="PO · GR\nbill", color=C["scm"][1])
    arrow(g, "ui", "svc", label="aksi")
    arrow(g, "api", "svc", label="validasi")
    arrow(g, "svc", "db")
    arrow(g, "svc", "hub", label="callback & log")
    arrow(g, "hub", "db", label="audit log", dashed=True)
    return g




# --------------------------------------------------------------------------
# Gambar 2.1.2 — ERD
# --------------------------------------------------------------------------
# Gambar 2.1.2 (ERD) tidak dibuat di sini. Sumbernya Draw.io:
# diagram/gambar-2-1-2-erd.drawio -> PNG/SVG lewat `drawio -x`.
# Ekspor: drawio -x -f png -s 2 -o diagram/gambar-2-1-2-erd.png \
#           diagram/gambar-2-1-2-erd.drawio




# --------------------------------------------------------------------------
# Gambar 2.2.1 — Persetujuan anggaran rekrutmen
# --------------------------------------------------------------------------
def anggaran() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_2_1")
    theme(g, rankdir="TB")
    g.attr(splines="polyline", nodesep="0.20", ranksep="0.26")
    g.attr("node", fontsize="11", margin="0.07,0.04")

    box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
    box(g, "req", "HRM kirim BudgetReservation\n(Peminta: SCM / CRM / Admin HR)\nPOST /v1/budget-reservations",
        "hrm", style="filled")
    diamond(g, "d1", "Sisa anggaran\ncukup?", "dec")
    box(g, "reject1", "422 BUDGET_INSUFFICIENT", "bad", style="filled")
    diamond(g, "d2", "Total ≤ Rp 100 jt\nper bulan?", "dec")
    diamond(g, "d3", "PENDING_APPROVAL\nfinance manager setuju?", "dec")
    box(g, "reject2", "REJECTED", "bad", style="filled")
    box(g, "approve", "Setujui reservasi\nFIN-BGT-xxx", "ok", style="filled")
    box(g, "open", "HRM buka lowongan\nOPEN", "hrm", style="filled")
    box(g, "end", "Selesai", "dark", shape="box", style="rounded,filled", width="0.9")

    arrow(g, "start", "req")
    arrow(g, "req", "d1")
    arrow(g, "d1", "d2", label="Ya", color=C["ok"][1])
    arrow(g, "d1", "reject1", label="Tidak", color=C["bad"][1])
    arrow(g, "d2", "approve", label="Ya", color=C["ok"][1])
    arrow(g, "d2", "d3", label="Tidak", color=C["bad"][1])
    arrow(g, "d3", "approve", label="Ya", color=C["ok"][1])
    arrow(g, "d3", "reject2", label="Tidak", color=C["bad"][1])
    arrow(g, "approve", "open")
    arrow(g, "open", "end")
    arrow(g, "reject1", "end")
    arrow(g, "reject2", "end")
    same_rank(g, "d2", "reject1")
    same_rank(g, "approve", "d3")
    same_rank(g, "open", "reject2")
    return g



# --------------------------------------------------------------------------
# Gambar 2.3.1 — Pembayaran payroll
# --------------------------------------------------------------------------
def payroll() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_3_1")
    theme(g, rankdir="TB")
    g.attr(splines="polyline", nodesep="0.20", ranksep="0.26")
    g.attr("node", fontsize="11", margin="0.07,0.04")

    box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
    box(g, "accrual", "HRM hitung + kirim PayrollAccrual\nPOST /v1/payroll-accruals", "hrm", style="filled")
    diamond(g, "d1", "Total rekap\ncocok?", "dec")
    box(g, "mismatch", "422 PAYROLL_TOTAL_MISMATCH\nkirim ulang", "bad", style="filled")
    box(g, "post", "Jurnal accrual\nDr Beban Gaji / Cr Utang Gaji\nstatus POSTED", "fin", style="filled")
    diamond(g, "d2", "Maker–checker\nsetujui?", "dec")
    box(g, "fail", "Gagal bayar\nstatus tetap POSTED", "bad", style="filled")
    box(g, "pay", "Transfer dana\nstatus PAID", "ok", style="filled")
    box(g, "callback", "Kirim PaymentStatus\nPAID / FAILED", "fin", style="filled")
    box(g, "hrm_status", "HRM terima PaymentStatus\nPAID: slip gaji dicetak", "hrm", style="filled")
    box(g, "end", "Selesai", "dark", shape="box", style="rounded,filled", width="0.9")

    arrow(g, "start", "accrual")
    arrow(g, "accrual", "d1")
    arrow(g, "d1", "post", label="Ya", color=C["ok"][1])
    arrow(g, "d1", "mismatch", label="Tidak", color=C["bad"][1])
    arrow(g, "mismatch", "accrual", label="kirim ulang", color=C["bad"][1], dashed=True, constraint=False)
    arrow(g, "post", "d2")
    arrow(g, "d2", "pay", label="Ya", color=C["ok"][1])
    arrow(g, "d2", "fail", label="Tidak", color=C["bad"][1])
    arrow(g, "pay", "callback")
    arrow(g, "fail", "callback")
    arrow(g, "callback", "hrm_status")
    arrow(g, "hrm_status", "end")
    same_rank(g, "post", "mismatch")
    same_rank(g, "pay", "fail")
    return g



# --------------------------------------------------------------------------
# Gambar 2.4.1 — Pengecekan limit kredit
# --------------------------------------------------------------------------
def limit_kredit() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_4_1")
    theme(g, rankdir="TB")
    g.attr(splines="polyline", nodesep="0.20", ranksep="0.26")
    g.attr("node", fontsize="11", margin="0.07,0.04")

    box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
    box(g, "so", "CRM: SO DRAFT\nnilai + termin\nPOST /v1/credit-checks", "crm", style="filled")
    box(g, "exposure", "Keuangan hitung exposure\ninvoice belum lunas + SO", "fin", style="filled")
    diamond(g, "d1", "Exposure ≤\nlimit?", "dec")
    box(g, "approved", "APPROVED + sisa limit\nSO CONFIRMED → produksi", "ok", style="filled")
    box(g, "rejected", "REJECTED\n422 CREDIT_LIMIT_EXCEEDED", "bad", style="filled")
    diamond(g, "d2", "Cek ulang saat invoice:\nmasih ≤ limit?", "dec")
    box(g, "hold", "Invoice ditahan\n422 CREDIT_LIMIT_EXCEEDED", "bad", style="filled")
    box(g, "invoice", "Invoice terbit", "ok", style="filled")
    box(g, "end", "Selesai", "dark", shape="box", style="rounded,filled", width="0.9")

    arrow(g, "start", "so")
    arrow(g, "so", "exposure")
    arrow(g, "exposure", "d1")
    arrow(g, "d1", "approved", label="Ya", color=C["ok"][1])
    arrow(g, "d1", "rejected", label="Tidak", color=C["bad"][1])
    arrow(g, "approved", "d2")
    arrow(g, "d2", "invoice", label="Ya", color=C["ok"][1])
    arrow(g, "d2", "hold", label="Tidak", color=C["bad"][1])
    arrow(g, "rejected", "end")
    arrow(g, "hold", "end")
    arrow(g, "invoice", "end")
    same_rank(g, "approved", "rejected")
    same_rank(g, "hold", "invoice")
    return g



# --------------------------------------------------------------------------
# Gambar 2.4.2–2.4.3 — Invoice dan pelunasan
# --------------------------------------------------------------------------
def invoice() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_4_2")
    theme(g, rankdir="TB")
    g.attr(splines="polyline", nodesep="0.20", ranksep="0.26")
    g.attr("node", fontsize="11", margin="0.07,0.04")

    box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
    box(g, "shipped", "SCM ubah status\nsales order menjadi SHIPPED", "scm", style="filled")
    box(g, "crm", "CRM POST /v1/invoices\npesanan, pelanggan, termin\nKeuangan cek ulang kredit", "crm", style="filled")
    diamond(g, "d1", "Lolos limit?", "dec")
    box(g, "reject", "422 CREDIT_LIMIT_EXCEEDED\ninvoice ditahan", "bad", style="filled")
    box(g, "inv", "Terbitkan invoice\nPPN 11% · termin 30 hari\npotong CustomerAdvance · 1 SO = 1 invoice",
        "fin", style="filled")
    box(g, "journal", "Jurnal piutang + PPN 11%\nHPP pembelian biasa", "fin", style="filled")
    box(g, "back", "Kembalikan invoice_id\nke CRM", "crm", style="filled")
    box(g, "end", "Selesai", "dark", shape="box", style="rounded,filled", width="0.9")

    arrow(g, "start", "shipped")
    arrow(g, "shipped", "crm")
    arrow(g, "crm", "d1")
    arrow(g, "d1", "inv", label="Ya", color=C["ok"][1])
    arrow(g, "d1", "reject", label="Tidak", color=C["bad"][1])
    arrow(g, "inv", "journal")
    arrow(g, "journal", "back")
    arrow(g, "back", "end")
    arrow(g, "reject", "end")
    same_rank(g, "inv", "reject")
    return g



# --------------------------------------------------------------------------
# Gambar 2.5.1–2.5.2 — Kredensial mitra dan audit log
# --------------------------------------------------------------------------
def kredensial() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_5_1")
    theme(g, rankdir="TB")
    g.attr(splines="polyline", nodesep="0.16", ranksep="0.18")
    g.attr("node", fontsize="10", margin="0.06,0.03")

    box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
    box(g, "issue", "Keuangan terbitkan kredensial\nMitra POST /oauth/token", "fin", style="filled")
    diamond(g, "d1", "Kredensial\nvalid?", "dec")
    box(g, "bad", "401", "bad", style="filled")
    box(g, "req", "Request /v1/*\nBearer + X-Request-ID", "neutral", style="filled")
    diamond(g, "d2", "Token/scope\nvalid?", "dec")
    box(g, "deny", "401 / 403", "bad", style="filled")
    box(g, "log", "Proses endpoint +\naudit log", "neutral", shape="note", style="filled")
    box(g, "end", "Selesai", "dark", shape="box", style="rounded,filled", width="0.9")

    arrow(g, "start", "issue")
    arrow(g, "issue", "d1")
    arrow(g, "d1", "bad", label="Tidak", color=C["bad"][1])
    arrow(g, "d1", "req", label="Ya", color=C["ok"][1])
    arrow(g, "req", "d2")
    arrow(g, "d2", "deny", label="Tidak", color=C["bad"][1])
    arrow(g, "d2", "log", label="Ya", color=C["ok"][1])
    arrow(g, "bad", "log")
    arrow(g, "deny", "log")
    arrow(g, "log", "end")
    same_rank(g, "bad", "req")
    same_rank(g, "deny", "log")
    return g



# --------------------------------------------------------------------------
# Gambar 2.2.2 — Riwayat permintaan anggaran rekrutmen
# --------------------------------------------------------------------------
def riwayat_anggaran() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_2_2")
    theme(g)
    g.attr(nodesep="0.2", ranksep="0.2")
    ui_table(
        g, "tabel", "Riwayat Permintaan Anggaran Rekrutmen",
        "Permintaan masuk dari HRM — Kelompok 12",
        ["No. Referensi FIN", "Kode MR", "Posisi / Jumlah", "Total per bulan", "Keputusan"],
        [["FIN-BGT-001", "MR-2026-001", "Operator gudang (2 orang)", "Rp 13.000.000",
          ("Disetujui", "#047857")]],
        "Estimasi gaji Rp 6.500.000 per orang per bulan · nomor referensi tersimpan di HRM",
    )
    return g


# --------------------------------------------------------------------------
# Gambar 2.3.2 — Daftar tagihan payroll
# --------------------------------------------------------------------------
def daftar_tagihan_payroll() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_3_2")
    theme(g)
    g.attr(nodesep="0.2", ranksep="0.2")
    ui_table(
        g, "tabel", "Daftar Tagihan Payroll dari HRM",
        "Batch payroll yang masuk dari HRM — Kelompok 12",
        ["Kode batch", "Referensi FIN", "Periode", "Jumlah karyawan", "Total gaji", "Status"],
        [["PAY-2026-11", "FIN-PAY-202611-01", "2026-11", "8", "Rp 80.218.841",
          ("Menunggu pembayaran", "#B45309")]],
        "Rincian per karyawan: bank, nomor rekening, gaji bersih, dan PPh 21",
    )
    return g


# --------------------------------------------------------------------------
# Gambar 2.3.3 — Status pembayaran batch payroll
# --------------------------------------------------------------------------
def status_pembayaran_payroll() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_3_3")
    theme(g)
    g.attr(nodesep="0.2", ranksep="0.2")
    ui_table(
        g, "tabel", "Status Pembayaran Batch Payroll",
        "Dana ditransfer ke rekening karyawan, lalu callback dikirim ke HRM",
        ["Kode batch", "Referensi FIN", "Jumlah karyawan", "Total gaji", "Status akhir"],
        [["PAY-2026-11", "FIN-PAY-202611-01", "8", "Rp 80.218.841", ("PAID", "#047857")]],
        "Status PAID tampil di HRM tanpa input ulang; slip gaji dapat dicetak",
    )
    return g


# --------------------------------------------------------------------------
# Gambar 2.4.3 — Pencatatan pembayaran invoice
# --------------------------------------------------------------------------
def pencatatan_pembayaran() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_4_3")
    theme(g, rankdir="TB")
    g.attr(splines="polyline", nodesep="0.20", ranksep="0.26")
    g.attr("node", fontsize="11", margin="0.07,0.04")

    box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
    box(g, "record", "Staf Keuangan catat pembayaran\nterhadap invoice", "fin", style="filled")
    box(g, "maker", "Maker–checker\n> Rp 100 jt: finance manager", "fin", style="filled")
    box(g, "allocate", "Alokasi ke invoice paling tua\nyang jatuh tempo", "fin", style="filled")
    diamond(g, "d1", "Sisa tagihan\nnol?", "dec")
    box(g, "partial", "PARTIALLY_PAID\njurnal penerimaan kas", "dec", style="filled")
    box(g, "paid", "PAID\njurnal penerimaan kas", "ok", style="filled")
    box(g, "callback", wrap_label("Kirim PaymentStatus ke CRM POST /api/v1/external/invoices/{invoice_no}/payment-callback", 30),
        "fin", style="filled")
    diamond(g, "d2", "Status PAID?", "dec")
    box(g, "completed", "CRM PATCH /sales-orders/{id}/status\n→ COMPLETED", "crm", style="filled")
    box(g, "end", "Selesai", "dark", shape="box", style="rounded,filled", width="0.9")

    arrow(g, "start", "record")
    arrow(g, "record", "maker")
    arrow(g, "maker", "allocate")
    arrow(g, "allocate", "d1")
    arrow(g, "d1", "paid", label="Ya", color=C["ok"][1])
    arrow(g, "d1", "partial", label="Tidak", color=C["bad"][1])
    arrow(g, "paid", "callback")
    arrow(g, "partial", "callback")
    arrow(g, "callback", "d2")
    arrow(g, "d2", "completed", label="Ya", color=C["ok"][1])
    arrow(g, "d2", "end", label="Tidak", color=C["bad"][1])
    arrow(g, "completed", "end")
    same_rank(g, "paid", "partial")
    return g


# --------------------------------------------------------------------------
# Gambar 2.5.2 — Audit log pertukaran data
# --------------------------------------------------------------------------
def audit_log() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_5_2")
    theme(g)
    g.attr(nodesep="0.2", ranksep="0.2")
    ui_table(
        g, "tabel", "Audit Log Pertukaran Data",
        "Setiap permintaan masuk dan keluar dicatat — waktu ISO-8601 UTC",
        ["Waktu (UTC)", "Arah", "Mitra", "Method & URL", "Status", "Keterangan"],
        [
            ["UTC", "Masuk", "—", "POST /v1/payroll-accruals",
             ("401", "#B91C1C"), "Ditolak, tetap dicatat"],
            ["UTC", "Keluar", "HRM", "POST /oauth/token",
             ("200", "#047857"), "Token diterbitkan"],
            ["UTC", "Masuk", "HRM", "POST /v1/payroll-accruals",
             ("200", "#047857"), "Rekap payroll diterima"],
            ["UTC", "Keluar", "CRM", "PATCH /sales-orders/{id}/status",
             ("200", "#047857"), "Status pelunasan dikirim"],
        ],
        "Isi permintaan dan respons disimpan; token tidak disimpan di log",
    )
    return g


# --------------------------------------------------------------------------
# Gambar 2.6 — Perluasan hasil diskusi final
# --------------------------------------------------------------------------
def swimlane_end_to_end() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_6_1")
    theme_compact(g)
    g.attr("node", shape="none", margin="0")

    lanes = [
        ("CRM", "CRM — Kel. 7", C["crm"][0], C["crm"][2]),
        ("SCM", "SCM — Kel. 8", C["scm"][0], C["scm"][2]),
        ("HRM", "HRM — Kel. 12", C["hrm"][0], C["hrm"][2]),
        ("FIN", "Keuangan — Kel. 2", C["fin"][0], C["fin"][2]),
        ("EXT", "Eksternal", C["neutral"][0], C["neutral"][2]),
    ]
    steps = [
        ("1", "CRM", "Lead → Quotation"),
        ("2", "CRM", "SO DRAFT\n90.000.000"),
        ("3", "CRM", "Credit check\nlimit 150.000.000"),
        ("4", "FIN", "Exposure ≤ limit\nAPPROVED"),
        ("5", "CRM", "DP 27.000.000"),
        ("6", "HRM", "BudgetReservation\nFIN-BGT-001"),
        ("7", "SCM", "PO + GR + lot"),
        ("9", "HRM", "K3 gate\nEMP-104 / EMP-105"),
        ("10", "SCM", "Produksi\nREADY_TO_SHIP"),
        ("11", "SCM", "SHIPPED → CRM"),
        ("12", "CRM", "POST /v1/invoices"),
        ("13", "FIN", "Invoice 99.900.000\nPPN 11%, DP dipotong"),
        ("15", "CRM", "Komplain + lot"),
        ("16", "FIN", "CreditNote\nVendorDebitNote"),
        ("—", "EXT", "Customer melunasi"),
        ("17", "SCM", "Vendor bill + konsumsi"),
        ("18", "FIN", "Terima → PAID\ncallback + aging"),
        ("19", "CRM", "SO COMPLETED"),
        ("20", "HRM", "PayrollAccrual"),
        ("21", "FIN", "Payroll POSTED → PAID"),
        ("22", "HRM", "PaymentStatus PAID"),
    ]

    head = '<TR><TD WIDTH="28" BGCOLOR="#1E293B"><FONT POINT-SIZE="20" COLOR="white"><B>No</B></FONT></TD>'
    for _, label, fill, fg in lanes:
        head += (
            f'<TD WIDTH="120" BGCOLOR="{fill}">'
            f'<FONT POINT-SIZE="20" COLOR="{fg}"><B>{html.escape(label)}</B></FONT></TD>'
        )
    head += "</TR>"

    rows = ""
    for no, lane, text in steps:
        cells = (
            '<TD ALIGN="CENTER" BGCOLOR="#F8FAFC">'
            f'<FONT POINT-SIZE="20">{html.escape(no)}</FONT></TD>'
        )
        for key, _, fill, fg in lanes:
            if key == lane:
                cells += (
                    f'<TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="{fill}">'
                    f'<FONT POINT-SIZE="20" COLOR="{fg}">{esc_lines(text)}</FONT></TD>'
                )
            else:
                cells += '<TD BGCOLOR="#FFFFFF"></TD>'
        rows += f"<TR>{cells}</TR>"

    label = (
        '<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3" COLOR="#94A3B8">'
        "<TR><TD COLSPAN=\"6\" BGCOLOR=\"#E6F0FA\">"
        "<FONT POINT-SIZE=\"20\"><B>Alur end-to-end — PT Panata Jaya Mandiri</B></FONT></TD></TR>"
        + head + rows
        + '<TR><TD COLSPAN="6" ALIGN="LEFT" BGCOLOR="#F8FAFC">'
          '<FONT POINT-SIZE="20">Urutan mengikuti nomor. Callback: 18 → 19 (SO COMPLETED), '
          '21 → 22 (PaymentStatus PAID). Langkah 8 dan 14 tidak dipakai.</FONT></TD></TR>'
          "</TABLE>>"
    )
    g.node("swimlane", label=label, shape="none", margin="0")
    return g



def peta_api() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_6_2")
    theme_compact(g)
    g.attr("node", shape="none", margin="0")
    flow_table(
        g, "peta", "Peta API Keuangan",
        "Endpoint yang dilayani, internal, dan callback ke mitra",
        [
            ("1", "Semua mitra", "REST /v1 JSON · Bearer Token · X-Request-ID"),
            ("2", "HRM", "POST /v1/budget-reservations · /v1/payroll-accruals\n"
                         "GET /v1/payroll-accruals/{run_id}"),
            ("3", "CRM", "POST /v1/credit-checks · /v1/customer-advances\n"
                         "POST /v1/invoices · /v1/credit-notes\nGET /v1/reports/aging"),
            ("4", "SCM", "POST /v1/purchase-orders · /v1/goods-receipts\n"
                         "POST /v1/vendor-bills · /v1/vendor-debit-notes\n"
                         "POST /v1/production-costs · /v1/material-consumptions\n"
                         "POST /v1/material-budget-reservations (via PO)\n"
                         "GET /v1/budgets/{cost_center}/remaining · /v1/reports/budget"),
            ("5", "Internal", "POST /v1/payments · /v1/payments/{id}/approve\n"
                              "POST /v1/periods/{period}/close\n"
                              "GET /v1/reports/profit-loss · /v1/reports/balance-sheet"),
            ("6", "Callback ke HRM", "POST /api/v1/external/payroll/{batch_code}/payment-callback"),
            ("7", "Callback ke CRM", "PATCH /sales-orders/{id}/status\n"
                                     "POST /api/v1/external/invoices/{invoice_no}/payment-callback"),
            ("8", "Callback ke SCM", "POST /api/v1/external/vendor-bills/{bill_no}/status\n"
                                     "POST /api/v1/external/vendor-debit-notes/{debit_note_no}"),
        ],
        catatan="Callback gagal diulang dengan Idempotency-Key yang sama; "
                "VDN memakai key vendor-debit-note:{complaint_id}",
    )
    return g




def dp_credit_note() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_6_3")
    theme_compact(g)
    g.attr("node", shape="none", margin="0")
    flow_table(
        g, "alur", "DP dan Credit Note",
        "Dari uang muka sampai klaim balik ke supplier",
        [
            ("1", "CRM: SO DRAFT\n90.000.000 · customer baru", "—"),
            ("2", "CRM: DP wajib > 0 atau customer baru\nPOST /v1/customer-advances",
             "CustomerAdvance 27.000.000\nDr Kas / Cr CustomerAdvance"),
            ("3", "—", "Invoice 99.900.000\nDP dipotong → 72.900.000"),
            ("4", "CRM: komplain CMP-2026-006\n5 unit cacat",
             "SCM: lot LOT-2026-11-014\nDITOLAK / PENGGANTIAN / POTONGAN_HARGA"),
            ("5", "Investigasi SCM setuju potongan?", "—"),
            ("6", "CRM: POST /v1/credit-notes\nkey: credit-note:{complaint_id}",
             "CreditNote 2.497.500\nDr Retur / Cr Piutang"),
            ("7", "—", "VendorDebitNote 2.497.500\nDr Utang Usaha / Cr Beban"),
            ("8", "—", "GR retur 5 unit\nDr Persediaan / Cr HPP 1.550.000"),
            ("9", "Ditolak → tanpa potongan", "Tagihan 70.402.500 → PAID\ncallback ke CRM"),
        ],
        catatan="Credit note memotong piutang; tidak ada refund tunai",
    )
    return g



def anggaran_konsinyasi() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_6_4")
    theme_compact(g)
    g.attr("node", shape="none", margin="0")
    flow_table(
        g, "alur", "Anggaran Bahan dan Konsinyasi",
        "Kapan anggaran dilepas dan kapan utang diakui",
        [
            ("1", "SCM: buat PO\nPOST /v1/purchase-orders",
             "MaterialBudgetReservation 18.000.000\nbatas auto 250.000.000"),
            ("2", "HRM: BudgetReservation gaji\n13.000.000 · WH-01",
             "GET /v1/budgets/{cost_center}/remaining\nsisa anggaran → SCM & HRM"),
            ("3", "SCM: GR + lot\nownership=SUPPLIER untuk konsinyasi",
             "Three-way match eksak kuantitas & harga\n422 bila selisih"),
            ("4", "SCM: POST /v1/material-consumptions\n20 unit × 85.000 = 1.700.000",
             "AP diakui saat konsumsi, bukan GR\nDr Persediaan + PPN / Cr Utang"),
            ("5", "SCM: produksi → biaya per order\nPOST /v1/production-costs",
             "HPP saat invoice customer\nDr HPP / Cr Persediaan"),
            ("6", "HRM: PayrollAccrual melepas reservasi\nbukan dipotong dua kali",
             "POST /v1/payments penuh per invoice\nstatus ke SCM"),
        ],
        catatan="Konsinyasi: GR hanya mencatat stok fisik; utang baru ada saat konsumsi",
    )
    return g



def status_close() -> graphviz.Digraph:
    g = graphviz.Digraph("gambar_2_6_5")
    theme_compact(g)
    g.attr("node", shape="none", margin="0")
    flow_table(
        g, "alur", "Status Boundary, Maker–Checker, dan Period Close",
        "Status internal tetap; boundary dipakai kontrak",
        [
            ("1", "Status boundary (kontrak)",
             "PaymentStatus\nUNPAID → PARTIAL → PAID\nFAILED tidak mengubah status"),
            ("2", "—", "OrderStatus\nDRAFT → CONFIRMED → IN_PRODUCTION\n"
                        "→ READY_TO_SHIP → SHIPPED → COMPLETED"),
            ("3", "—", "Status internal tetap di HRM, CRM, SCM\n"
                        "dipetakan lewat tabel kontrak"),
            ("4", "Maker: POST /v1/payments\npayment:{type}:{ref}",
             "Checker: /v1/payments/{id}/approve\n> Rp 100.000.000 butuh finance manager"),
            ("5", "—", "Posting jurnal ke periode"),
            ("6", "—", "Periode masih dibuka?"),
            ("7", "Tidak", "422 PERIOD_CLOSED\nbutuh pembukaan dengan audit"),
            ("8", "Ya", "POST /v1/periods/{period}/close\nkunci tanggal 5 bulan berikutnya"),
            ("9", "—", "GET /v1/reports/profit-loss\nGET /v1/reports/balance-sheet"),
        ],
        catatan="PaymentStatus dikirim ke mitra; callback gagal diulang dengan key yang sama",
    )
    return g



DIAGRAMS = [
    ("gambar-2-1-1-arsitektur", arsitektur),
    ("gambar-2-2-1-persetujuan-anggaran", anggaran),
    ("gambar-2-2-2-riwayat-anggaran", riwayat_anggaran),
    ("gambar-2-3-1-pembayaran-payroll", payroll),
    ("gambar-2-3-2-daftar-tagihan-payroll", daftar_tagihan_payroll),
    ("gambar-2-3-3-status-pembayaran-payroll", status_pembayaran_payroll),
    ("gambar-2-4-1-limit-kredit", limit_kredit),
    ("gambar-2-4-2-invoice-pelunasan", invoice),
    ("gambar-2-4-3-pencatatan-pembayaran", pencatatan_pembayaran),
    ("gambar-2-5-1-kredensial-audit-log", kredensial),
    ("gambar-2-5-2-audit-log", audit_log),
    ("gambar-2-6-1-swimlane-end-to-end", swimlane_end_to_end),
    ("gambar-2-6-2-peta-api", peta_api),
    ("gambar-2-6-3-dp-credit-note", dp_credit_note),
    ("gambar-2-6-4-anggaran-konsinyasi", anggaran_konsinyasi),
    ("gambar-2-6-5-status-close", status_close),
]


def dot_command() -> tuple[str, dict[str, str]]:
    found = shutil.which("dot")
    env = os.environ.copy()
    if found:
        return found, env
    dot = BUNDLED / "usr" / "bin" / "dot"
    if not dot.exists():
        raise SystemExit("Biner dot tidak ditemukan. Pasang Graphviz atau siapkan tools/graphviz/root.")
    lib = BUNDLED / "usr" / "lib" / "x86_64-linux-gnu"
    env["LD_LIBRARY_PATH"] = f"{lib}{os.pathsep}{env.get('LD_LIBRARY_PATH', '')}"
    env["GVBINDIR"] = str(lib / "graphviz")
    return str(dot), env


def png_width(path: Path) -> int:
    with path.open("rb") as handle:
        header = handle.read(24)
    return struct.unpack(">I", header[16:20])[0]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    dot, env = dot_command()
    warnings: list[str] = []
    for name, build in DIAGRAMS:
        source = build().source
        dotfile = OUT / f"{name}.dot"
        dotfile.write_text(source, encoding="utf-8")
        for fmt in ("png", "svg"):
            target = OUT / f"{name}.{fmt}"
            subprocess.run(
                [dot, f"-T{fmt}", str(dotfile), "-o", str(target)],
                env=env, check=True, capture_output=True, text=True,
            )
        natural_pt = png_width(OUT / f"{name}.png") * 72 / 130
        effective = LEGIBILITY_FONT.get(name, 14) * 425 / natural_pt
        status = "OK" if effective >= LEGIBILITY_MIN_PT else "LOW"
        if status == "LOW":
            warnings.append(f"{name} ({effective:.1f} pt)")
        print(f"{name}: {source.count(chr(10))} baris DOT · font efektif {effective:.1f} pt [{status}]")
    if warnings:
        print(f"WARNING font efektif < {LEGIBILITY_MIN_PT} pt: " + ", ".join(warnings))


if __name__ == "__main__":
    main()
