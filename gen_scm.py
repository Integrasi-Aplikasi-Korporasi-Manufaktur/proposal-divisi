#!/usr/bin/env python3
"""Generate the SCM final-project proposal from the academic A4 template."""

from __future__ import annotations

import os
import sys

ENGINE_DIR = "/home/primarizki/.omp/agent/skills/docx-engine"
sys.path.insert(0, ENGINE_DIR)

import docx  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.shared import Pt  # noqa: E402

from scripts import (  # noqa: E402
    headings,
    lists,
    paragraphs,
    sections,
    tables,
    typography,
)

TEMPLATE = os.path.join(ENGINE_DIR, "templates", "academic_standard_a4.docx")
DEFAULT_OUTPUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "proposal-scm.docx"
)

# Complete document content, in body order. Blocks:
#   ("cover_heading", text)        Heading 1 on the cover, no section break
#   ("cover_line", text)           centered Normal line on the cover
#   ("member_table", widths)       empty grouped-member table
#   ("chapter", text)              Heading 1 BAB with a next-page section break
#   ("h2", text) / ("h3", text)    numbered subhead / A-E subsubbab
#   ("body", text)                 justified 1.5-spaced narrative paragraph
#   ("numbered", [text, ...])      one native numbered-list group
#   ("table", widths, rows)        8500-DXA full-grid table
CONTENT = [
    ("cover_heading", "PROPOSAL FINAL PROJECT INTEGRASI APLIKASI KORPORASI"),
    (
        "cover_heading",
        "RANCANG BANGUN SISTEM SUPPLY CHAIN MANAGEMENT (SCM) "
        "TERINTEGRASI PADA PT PANATA JAYA MANDIRI",
    ),
    ("cover_line", "Kelompok ............ SD-A1"),
    ("member_table", [4250, 4250]),
    ("cover_line", "PROGRAM STUDI TEKNOLOGI SAINS DATA"),
    ("cover_line", "FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN"),
    ("cover_line", "UNIVERSITAS AIRLANGGA"),
    ("chapter", "BAB I PENDAHULUAN"),
    ("h2", "1.1 Latar Belakang"),
    (
        "body",
        "Divisi SCM mengelola purchase order, goods receipt, stok, harga bahan, "
        "dan biaya produksi per order. Dokumen proposal SCM sebelumnya belum "
        "memuat gambaran makro alur data. Tanpa gambaran "
        "tersebut, data dari SCM dapat dikirim ke Keuangan dalam bentuk yang "
        "tidak dapat dicocokkan. Status pembayaran tidak dapat dipakai untuk "
        "prioritas produksi maupun blokir pengiriman. PT Panata Jaya Mandiri "
        "adalah perusahaan manufaktur komponen otomotif, yaitu suku cadang. "
        "Perusahaan ini dipakai sebagai studi kasus simulasi praktikum.",
    ),
    (
        "body",
        "Proposal ini merangkum batas SCM berdasarkan kontrak alur data dan "
        "keputusan arsitektur yang telah ada. Seluruh alur yang dipaparkan "
        "merupakan asumsi simulasi untuk praktikum, bukan klaim atas proses "
        "bisnis PT Panata Jaya Mandiri.",
    ),
    ("h2", "1.2 Tujuan Proyek"),
    (
        "numbered",
        [
            "Mempertahankan SCM sebagai sumber kebenaran purchase order, "
            "goods receipt, stok, harga bahan, dan biaya produksi per order.",
            "Mengirim purchase order, goods receipt + lot, vendor bill, material "
            "consumption, production cost, dan MaterialBudgetReservation ke "
            "Keuangan untuk three-way match dan HPP. Serta menerima status vendor "
            "bill, PaymentStatus, dan sisa anggaran.",
            "Mengirim permintaan tenaga kerja dan data lembur ke HRM serta "
            "menerima data operator aktif dan sertifikasi K3 untuk penugasan "
            "produksi.",
        ],
    ),
    ("h2", "1.3 Ruang Lingkup Proyek"),
    (
        "body",
        "Proyek difokuskan pada perancangan sistem SCM untuk simulasi "
        "operasional PT Panata Jaya Mandiri. Cakupannya mencakup modul Purchase "
        "Order, Goods Receipt, Inventory and Costing, Manpower Request, Partner "
        "Gateway, dan Integration Log, ditambah MaterialBudgetReservation, "
        "MaterialConsumption, lot, dan konsinyasi. Pertukaran data memakai REST "
        "/v1 JSON dengan bearer token demo, X-Request-ID, dan satu format respons "
        "error. Tidak ada akses langsung ke basis data modul lain.",
    ),
    (
        "body",
        "Path dan field mengikuti `API-CONTRACT.md` dan `SINKRONISASI-4-DIVISI.md`. "
        "Pencocokan three-way match bersifat eksak pada kuantitas dan harga, tanpa "
        "penerimaan sebagian. Proposal tidak mencakup implementasi sistem di "
        "repository, antarmuka pengguna, deployment, maupun klaim kesiapan produksi.",
    ),
    ("chapter", "BAB II RANCANGAN SISTEM SCM"),
    ("h2", "2.1 Gambaran Umum Sistem"),
    (
        "body",
        "Sistem SCM dirancang sebagai sumber kebenaran untuk purchase order, "
        "goods receipt, stok, harga bahan, dan biaya produksi per order. Data "
        "pengadaan dan biaya dikirim ke Keuangan melalui REST /v1 JSON untuk "
        "pencocokan vendor bill dan perhitungan HPP.",
    ),
    (
        "body",
        "Keuangan mengirim balik status vendor bill, PaymentStatus, dan sisa "
        "anggaran agar SCM dapat menetapkan prioritas produksi dan memblokir "
        "pengiriman. Untuk kapasitas produksi, SCM mengirim permintaan tenaga "
        "kerja dan data lembur ke HRM. SCM lalu menerima data operator aktif "
        "dan sertifikasi K3. Setiap pertukaran dicatat agar demonstrasi "
        "integrasi dapat diverifikasi.",
    ),
    ("h2", "2.2 Fitur dan Modul Aplikasi"),
    ("body", "Modul aplikasi SCM dan fitur utamanya dirangkum berikut."),
    (
        "table",
        [2800, 5700],
        [
            ["Modul", "Fitur Utama"],
            ["Purchase Order", "Pencatatan pesanan pembelian bahan baku dan MaterialBudgetReservation"],
            ["Goods Receipt dan Stok", "Penerimaan barang, lot, kepemilikan stok, harga bahan"],
            ["Biaya Produksi", "Biaya produksi per order untuk HPP"],
            ["Konsinyasi", "Stok milik supplier dan MaterialConsumption sebagai titik utang"],
            ["Manpower dan Lembur", "Permintaan tenaga kerja dan pengiriman data lembur ke HRM"],
            ["Integration Hub", "Pertukaran data dengan Keuangan dan HRM, pencatatan transaksi"],
        ],
    ),
    ("h2", "2.3 Alur Proses Bisnis"),
    ("h3", "A. Purchase Order dan Anggaran Bahan"),
    (
        "body",
        "SCM membuat purchase order untuk mencatat kebutuhan bahan baku. "
        "Dokumen ini menjadi sumber kebenaran dan dikirim ke Keuangan sebagai "
        "dasar pencocokan. Saat PO dibuat, SCM mengirim "
        "`POST /v1/material-budget-reservations` dengan key "
        "`material-budget:{po_code}`. Batas otomatis reservasi adalah "
        "Rp 250.000.000 per PO; reservasi yang melebihi sisa anggaran ditolak "
        "`422 BUDGET_INSUFFICIENT` tanpa reservasi sebagian.",
    ),
    ("h3", "B. Goods Receipt, Lot, dan Pencocokan"),
    (
        "body",
        "SCM mencatat goods receipt saat barang diterima, bersama harga bahan, "
        "`lot_no`, dan kepemilikan stok. Data dikirim ke "
        "`POST /v1/goods-receipts` dengan key `goods-receipt:{gr_code}`. "
        "Keuangan melakukan three-way match atas purchase order, goods receipt, "
        "dan vendor bill. Pencocokan eksak pada kuantitas dan harga tanpa "
        "toleransi; kuantitas ditagih harus sama dengan kuantitas diterima dan "
        "tidak melebihi kuantitas pesanan. Selisih ditolak 422, dan tidak ada "
        "penerimaan sebagian.",
    ),
    ("h3", "C. Vendor Bill, Utang, dan HPP"),
    (
        "body",
        "SCM mengirim vendor bill melalui `POST /v1/vendor-bills` dengan key "
        "`vendor-bill:{supplier_invoice_no}`. Utang vendor diakui saat vendor "
        "bill berhasil dicocokkan, dan `MaterialBudgetReservation` dilepas pada "
        "titik itu, bukan saat goods receipt. Invoice vendor dibayar penuh dan "
        "status pelunasan dikirim balik ke SCM. Untuk pembelian biasa, HPP "
        "dicatat saat invoice customer diterbitkan, bukan saat vendor bill "
        "dicocokkan.",
    ),
    ("h3", "D. Konsinyasi dan MaterialConsumption"),
    (
        "body",
        "Untuk stok konsinyasi, goods receipt mencatat stok fisik dengan "
        "`ownership=SUPPLIER`, tanpa utang dan tanpa pelepasan anggaran. Saat "
        "produksi menarik barang, SCM mengirim "
        "`POST /v1/material-consumptions` dengan key "
        "`material-consumption:{consumption_id}`. Di titik itu three-way match "
        "dijalankan terhadap PO dan konsumsi, utang diakui, anggaran dilepas, "
        "dan HPP terbentuk. `lot_no` menghubungkan goods receipt, produksi, "
        "invoice, dan klaim garansi. Lot cacat dari supplier memicu "
        "`VendorDebitNote` yang dikirim Keuangan ke SCM.",
    ),
    ("h3", "E. Permintaan Tenaga Kerja dan K3"),
    (
        "body",
        "SCM meminta operator tambahan ke HRM ketika kapasitas produksi perlu "
        "ditambah. Data lembur dikirim ke HRM agar penggajian memakai shift "
        "aktual. Data operator aktif dan sertifikasi K3 dari HRM dipakai untuk "
        "menugaskan operator yang memenuhi syarat; operator dengan sertifikat "
        "kedaluwarsa diblokir dari penugasan.",
    ),
    ("h3", "F. Integrasi Sistem"),
    (
        "body",
        "Semua pertukaran data berlangsung di batas REST /v1 JSON dengan bearer "
        "token demo, X-Request-ID, `Idempotency-Key`, dan satu format respons "
        "error. Status mitra memakai callback dan antrean ulang dengan key asli. "
        "SCM tidak mengakses basis data Keuangan atau HRM secara langsung, dan "
        "setiap pertukaran dicatat pada integration log.",
    ),
    ("chapter", "BAB III PERANCANGAN TEKNIS DAN IMPLEMENTASI"),
    ("h2", "3.1 Arsitektur dan Teknologi Sistem"),
    (
        "body",
        "Arsitektur sistem memakai satu basis data per modul dan batas "
        "pertukaran berupa REST /v1 JSON. Komponen teknisnya dirangkum berikut.",
    ),
    (
        "table",
        [3000, 5500],
        [
            ["Komponen", "Teknologi"],
            ["Backend & REST Application Programming Interface (API)", "Python, FastAPI"],
            ["Database", "SQLite"],
            ["Pertukaran Data", "REST API, JSON"],
            ["Autentikasi API", "Bearer Token"],
            ["Dokumentasi API", "Swagger UI / OpenAPI"],
            ["Deployment", "Belum ditentukan"],
            ["Pengujian", "Stub mitra dan pengujian API"],
        ],
    ),
    ("h2", "3.2 Rancangan Basis Data"),
    ("body", "Kelompok data SCM dan tabel yang dipakai dirangkum berikut."),
    (
        "table",
        [3500, 5000],
        [
            ["Kelompok Data", "Tabel"],
            ["Purchase Order", "purchase_orders, purchase_order_items"],
            ["Goods Receipt dan Stok", "goods_receipts, goods_receipt_items, stock_lots, material_prices"],
            ["Anggaran dan Konsumsi", "material_budget_reservations, material_consumptions"],
            ["Biaya dan Klaim", "production_costs, vendor_debit_notes"],
            ["Manpower", "manpower_requests, overtime_logs"],
            ["Integrasi", "integration_logs"],
        ],
    ),
    ("h2", "3.3 Rancangan Integrasi Antarkelompok"),
    (
        "table",
        [3000, 5500],
        [
            ["Sistem Mitra", "Data yang Dipertukarkan"],
            ["Keuangan", "PO, GR + lot, vendor bill, material consumption, production cost, material budget reservation"],
            ["HRM", "Permintaan tenaga kerja, data lembur, data operator aktif, sertifikasi K3"],
            ["Keuangan sebagai pengirim", "Status bill, PaymentStatus, sisa anggaran, VendorDebitNote"],
        ],
    ),
    ("body", "Urutan pertukaran data antarsistem adalah sebagai berikut."),
    (
        "numbered",
        [
            "SCM membuat purchase order dan mengirim MaterialBudgetReservation.",
            "SCM mencatat goods receipt beserta lot dan mengirimnya ke Keuangan.",
            "SCM mengirim vendor bill; Keuangan mencocokkan dan melepas reservasi bahan.",
            "Untuk konsinyasi, SCM mengirim material consumption sebagai titik utang dan HPP.",
            "SCM mengirim biaya produksi per order; HPP pembelian biasa dicatat saat invoice customer.",
            "Keuangan mengirim status pelunasan, PaymentStatus, sisa anggaran, dan VendorDebitNote.",
            "SCM meminta operator ke HRM dan mengirim data lembur; K3 memblokir operator kedaluwarsa.",
        ],
    ),
    ("h2", "3.4 Rencana Implementasi dan Pengujian"),
    (
        "numbered",
        [
            "Perancangan: memetakan modul SCM dan kontrak alur data dengan "
            "Keuangan dan HRM. Perancangan menetapkan batas REST /v1, path, "
            "field, dan aturan pencocokan eksak.",
            "Pengembangan: membangun modul Purchase Order, Goods Receipt, "
            "Inventory and Costing, Manpower Request, Partner Gateway, dan "
            "Integration Log. Amount_minor bertipe integer dan mata uang IDR.",
            "Integrasi dan Pengujian: menguji permintaan yang dikirim ke stub "
            "Keuangan dan HRM, kode status, serta perubahan state setelah "
            "callback. Kasus uji mencakup reservasi bahan yang ditolak 422, "
            "match yang selisih, konsinyasi yang baru mengakui utang saat "
            "konsumsi, dan idempotency yang menghasilkan 409.",
            "Evaluasi dan Demonstrasi: memverifikasi pencatatan setiap "
            "pertukaran melalui integration log. Tahap ini menunjukkan alur "
            "purchase order hingga pembayaran penuh, konsumsi konsinyasi, "
            "serta permintaan operator dan lembur.",
        ],
    ),
]


def add_cover_line(document, text):
    """Center a 12 pt Times New Roman cover line with 1.5 spacing."""
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Pt(0)
    typography.add_formatted_run(p, text)
    return p


def add_body(document, text):
    """Add a justified, first-line-indented academic body paragraph."""
    p = document.add_paragraph()
    paragraphs.format_academic_paragraph(p)
    typography.add_formatted_run(p, text)
    return p


def add_numbered_group(document, items):
    """Add one numbered list group with its own restarted Word numbering."""
    num_id = lists.ensure_numbering_scheme(document, num_fmt="decimal", restart=True)
    for item in items:
        lists.add_numbered_paragraph(
            document, item, num_id=num_id, line_spacing=1.5
        )


def add_grid_table(document, widths_dxa, rows):
    """Add a 10 pt full-grid table with exact DXA widths and no shading."""
    if sum(widths_dxa) != 8500:
        raise ValueError(f"Table width must be 8500 DXA, got {sum(widths_dxa)}")
    table = tables.create_table(
        document,
        rows=len(rows),
        cols=len(widths_dxa),
        border_style="grid",
        compact_margins=True,
        vertical_center=False,
    )
    tables.set_table_col_widths_dxa(table, widths_dxa)
    for row_idx, values in enumerate(rows):
        for col_idx, value in enumerate(values):
            table.cell(row_idx, col_idx).text = value
    tables.format_table_cells(
        table,
        font_size_pt=10.0,
        line_spacing=1.0,
        header_bold=True,
        header_center=True,
        vertical_center=False,
    )
    return table


def build(output_path):
    document = docx.Document(TEMPLATE)
    document.styles["Normal"].font.name = "Times New Roman"
    document.styles["Normal"].font.size = Pt(12)

    for kind, *payload in CONTENT:
        if kind == "cover_heading":
            headings.add_academic_heading(document, payload[0], level=1)
        elif kind == "cover_line":
            add_cover_line(document, payload[0])
        elif kind == "member_table":
            add_grid_table(document, payload[0], [["", ""] for _ in range(4)])
        elif kind == "chapter":
            headings.add_chapter_heading(document, payload[0])
        elif kind == "h2":
            headings.add_academic_heading(document, payload[0], level=2)
        elif kind == "h3":
            headings.add_academic_heading(document, payload[0], level=3)
        elif kind == "body":
            add_body(document, payload[0])
        elif kind == "numbered":
            add_numbered_group(document, payload[0])
        elif kind == "table":
            add_grid_table(document, payload[0], payload[1])
        else:
            raise ValueError(f"Unknown content block: {kind}")

    for section in document.sections:
        sections.set_a4_page_size(section)
        sections.set_academic_margins(section)

    document.save(output_path)
    return output_path


def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT
    print(build(output_path))


if __name__ == "__main__":
    main()
