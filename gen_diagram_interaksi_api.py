#!/usr/bin/env python3
"""Bangkitkan peta interaksi API lintas divisi, terpisah dari diagram Bab II Keuangan.

Sumber urutan: SINKRONISASI-4-DIVISI.md bagian 4 dan 2. Bukan bagian dari
gen_diagram_graphviz.py, DIAGRAMS, maupun DIAGRAM-INDEX.md.
"""

from __future__ import annotations

import html
import os
import shutil
import subprocess
from pathlib import Path

import graphviz

BASE = Path(__file__).resolve().parent
OUT = BASE / "diagram-interaksi-api"
BUNDLED = BASE / "tools" / "graphviz" / "root"
FONT = "Noto Sans"

# isi, garis tepi, warna teks. Sama dengan palet diagram Bab II agar tidak ada dua konvensi.
C = {
    "fin": ("#E6F0FA", "#1D4ED8", "#153A63"),
    "hrm": ("#EDE9FE", "#6D28D9", "#3B1A75"),
    "crm": ("#FEF3C7", "#B45309", "#6B3A05"),
    "scm": ("#DCFCE7", "#15803D", "#134E2A"),
    "dec": ("#FFF1D6", "#C27914", "#7A4A05"),
    "bad": ("#FEE2E2", "#B91C1C", "#7F1D1D"),
    "neutral": ("#F1F5F9", "#475569", "#1E293B"),
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def theme(g: graphviz.Digraph) -> None:
    g.attr(dpi="130", bgcolor="white", rankdir="TB", splines="spline",
           nodesep="0.30", ranksep="0.42", fontname=FONT)
    g.attr("edge", fontname=FONT, fontsize="11", color="#64748B", penwidth="1.1", arrowsize="0.65")


def judul(g: graphviz.Digraph) -> None:
    legenda = "".join(
        f'<TD BGCOLOR="{C[k][0]}"><FONT POINT-SIZE="11" COLOR="{C[k][2]}">'
        f"<B>{label}</B></FONT></TD>"
        for k, label in (("fin", "Keuangan"), ("crm", "CRM"), ("scm", "SCM"),
                         ("hrm", "HRM"), ("neutral", "Eksternal"))
    )
    label = (
        '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="6" COLOR="#94A3B8">'
        '<TR><TD BGCOLOR="#1E293B"><FONT POINT-SIZE="15" COLOR="white"><B>'
        "Peta interaksi API lintas divisi</B></FONT></TD></TR>"
        '<TR><TD ALIGN="LEFT" BGCOLOR="#F8FAFC"><FONT POINT-SIZE="12">'
        "Urutan waktu dari lead sampai COMPLETED, ditambah cabang payroll. "
        "Warna header menandakan pemilik langkah.</FONT></TD></TR>"
        f"<TR>{legenda}</TR></TABLE>>"
    )
    g.node("judul", label=label, shape="none", margin="0")


def card(g: graphviz.Digraph, key: str, nomor: str, owner: str, aksi: str,
         detail: tuple[str, ...] = (), hasil: str = "", kunci: str = "") -> None:
    fill, border, text = C[owner]
    rows = [
        f'<TR><TD ALIGN="LEFT" BALIGN="LEFT"><B>{esc(baris)}</B></TD></TR>'
        for baris in aksi.split("\n")
    ]
    for item in detail:
        rows.append(f'<TR><TD ALIGN="LEFT" BALIGN="LEFT">{esc(item)}</TD></TR>')
    if kunci:
        rows.append(
            f'<TR><TD ALIGN="LEFT" BALIGN="LEFT"><FONT POINT-SIZE="11">'
            f"Idempotency-Key: {esc(kunci)}</FONT></TD></TR>"
        )
    if hasil:
        rows.append(
            f'<TR><TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="#F8FAFC">'
            f"{esc(hasil)}</TD></TR>"
        )
    label = (
        '<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" '
        f'COLOR="{border}">'
        f'<TR><TD BGCOLOR="{fill}"><FONT COLOR="{text}"><B>{esc(nomor)} · '
        f"{esc(owner.upper())}</B></FONT></TD></TR>"
        f'{"".join(rows)}</TABLE>>'
    )
    g.node(key, label=label, shape="none", margin="0")


def keputusan(g: graphviz.Digraph, key: str, nomor: str, pertanyaan: str) -> None:
    fill, border, text = C["dec"]
    g.node(key, label=f"{nomor}\n{pertanyaan}", shape="diamond", style="rounded,filled",
           fillcolor=fill, color=border, fontcolor=text, fontname=FONT,
           fontsize="13", margin="0.14,0.08", penwidth="1.1")


def arrow(g: graphviz.Digraph, a: str, b: str, label: str = "",
          dashed: bool = False, constraint: bool | None = None) -> None:
    attrs: dict[str, str] = {}
    if label:
        attrs["label"] = label
    if dashed:
        attrs["style"] = "dashed"
    if constraint is not None:
        attrs["constraint"] = "false" if constraint is False else "true"
    g.edge(a, b, **attrs)


def build() -> graphviz.Digraph:
    g = graphviz.Digraph("peta_interaksi_api")
    theme(g)
    judul(g)

    card(g, "s1", "1", "crm", "Lead → quotation",
         ("SO-2026-0042 · 90.000.000",), "OrderStatus = DRAFT")
    card(g, "s2", "2", "crm", "POST /v1/credit-checks",
         ("sales_order_id", "customer_id", "credit_limit_minor", "order_amount_minor"),
         "exposure = invoice belum lunas + nilai SO", "credit-check:{sales_order_id}")
    keputusan(g, "s3", "3", "exposure + SO ≤ limit?")
    card(g, "s3bad", "3a", "bad", "422 CREDIT_LIMIT_EXCEEDED",
         ("SO tetap DRAFT", "invoice ditahan"))

    card(g, "s4", "4", "crm", "SO CONFIRMED", ("OrderStatus = CONFIRMED",))
    keputusan(g, "s5", "5", "Customer baru atau SO > Rp 50.000.000?")
    card(g, "s6", "6", "crm", "POST /v1/customer-advances",
         ("sales_order_id", "amount_minor"),
         "CustomerAdvance sebagai liabilitas, dipotong saat invoice",
         "customer-advance:{sales_order_id}")

    card(g, "s7", "7", "scm", "POST /v1/scm/production-requests",
         ("order_id", "items: product_id + quantity", "requested_date"))
    card(g, "s8", "8", "scm", "GET /v1/budgets/{cost_center}/remaining\nPOST /v1/purchase-orders",
         ("po_code", "amount_minor"), "sisa anggaran dicek; reservasi lewat PO",
         "purchase-order:{po_code}")
    card(g, "s9", "9", "scm", "POST /v1/goods-receipts",
         ("gr_code", "lot_no", "kuantitas", "harga", "ownership"),
         "stok fisik tercatat", "goods-receipt:{gr_code}")
    card(g, "s10", "10", "scm", "POST /v1/vendor-bills",
         ("supplier_invoice_no", "po_code", "gr_code"),
         "three-way match eksak, anggaran dilepas", "vendor-bill:{supplier_invoice_no}")
    card(g, "s11", "11", "scm", "Produksi → SHIPPED", ("OrderStatus = SHIPPED",))

    card(g, "s12", "12", "crm", "POST /v1/invoices", ("sales_order_id",),
         "diterbitkan saat SHIPPED", "invoice:{sales_order_id}")
    card(g, "s13", "13", "fin", "Hitung dan terbitkan invoice",
         ("PPN 11%", "termin default 30 hari", "DP dipotong", "HPP dari SCM"),
         "PaymentStatus = UNPAID")
    keputusan(g, "s14", "14", "Komplain kualitas?")
    card(g, "s15", "15", "crm", "POST /v1/credit-notes",
         ("complaint_id", "lot_no", "amount_minor"),
         "piutang berkurang, VendorDebitNote ke supplier", "credit-note:{complaint_id}")
    card(g, "s16", "16", "fin", "Invoice final", ("amount_minor final",))
    card(g, "s17", "17", "neutral", "Customer melunasi invoice",
         ("pembayaran diterima Keuangan",))
    card(g, "s18", "18", "fin", "Alokasi pembayaran",
         ("jatuh tempo terdekat",), "PaymentStatus = PAID")
    card(g, "s19", "19", "fin",
         "POST /api/v1/external/invoices/{invoice_no}/payment-callback\n"
         "PATCH /sales-orders/{id}/status",
         ("callback payment dan status",), "OrderStatus = COMPLETED")
    card(g, "s20", "20", "crm", "SO COMPLETED", ("Status akhir sales order",))

    card(g, "p0", "P", "neutral", "Cabang payroll, berjalan paralel")
    card(g, "p1", "P1", "hrm", "POST /v1/payroll-accruals",
         ("payroll_run_id", "period", "cost_center", "total_minor"),
         "PayrollAccrual POSTED", "payroll-accrual:{payroll_run_id}:{period}")
    card(g, "p2", "P2", "fin", "Jurnal beban dan utang gaji",
         ("per cost center",), "utang gaji tercatat")
    card(g, "p3", "P3", "fin",
         "POST /api/v1/external/payroll/{batch_code}/payment-callback",
         ("PaymentStatus dari Keuangan",), "Payroll PAID")
    card(g, "p4", "P4", "hrm", "Slip gaji dicetak",
         ("syarat PaymentStatus = PAID",))

    utama = ["judul", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9",
             "s10", "s11", "s12", "s13", "s14", "s15", "s16", "s17", "s18",
             "s19", "s20"]
    for a, b in zip(utama, utama[1:]):
        g.edge(a, b, style="invis")

    payroll = ["p0", "p1", "p2", "p3", "p4"]
    for a, b in zip(payroll, payroll[1:]):
        g.edge(a, b, style="invis")

    arrow(g, "s2", "s3", label="cek 1")
    arrow(g, "s3", "s3bad", label="tidak", dashed=True)
    arrow(g, "s3", "s4", label="ya")
    arrow(g, "s5", "s6", label="ya")
    arrow(g, "s5", "s7", label="tidak")
    arrow(g, "s14", "s15", label="ya")
    arrow(g, "s14", "s16", label="tidak")
    arrow(g, "s17", "s18", label="terima pembayaran")
    return g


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


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    dot, env = dot_command()
    source = build().source
    dotfile = OUT / "gambar-interaksi-api.dot"
    dotfile.write_text(source, encoding="utf-8")
    for fmt in ("png", "svg"):
        subprocess.run(
            [dot, f"-T{fmt}", str(dotfile), "-o", str(OUT / f"gambar-interaksi-api.{fmt}")],
            env=env, check=True, capture_output=True, text=True,
        )
    print(f"gambar-interaksi-api: {source.count(chr(10))} baris DOT")


if __name__ == "__main__":
    main()
