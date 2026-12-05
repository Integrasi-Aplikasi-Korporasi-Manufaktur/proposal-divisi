#!/usr/bin/env python3
"""Regenerate proposal-crm.docx from the docx-engine academic A4 template.

Usage: uv run python gen_crm.py [output.docx]
"""

from __future__ import annotations

import sys
from pathlib import Path
from docx.shared import Pt

import docx

ENGINE_DIR = Path("/home/primarizki/.omp/agent/skills/docx-engine")
sys.path.insert(0, '/home/primarizki/.omp/agent/skills/docx-engine')

from scripts import sections, headings, paragraphs, tables, lists, typography

TEMPLATE = ENGINE_DIR / "templates" / "academic_standard_a4.docx"
DEFAULT_OUTPUT = Path(__file__).resolve().with_name("proposal-crm.docx")

COVER_TITLES = (
    "PROPOSAL FINAL PROJECT INTEGRASI APLIKASI KORPORASI",
    "RANCANG BANGUN SISTEM CUSTOMER RELATIONSHIP MANAGEMENT (CRM) "
    "TERINTEGRASI PADA PT PANATA JAYA MANDIRI",
)
GROUP_LINE = "Kelompok ............ SD-A1"
CAMPUS_IDENTITY = (
    "PROGRAM STUDI TEKNOLOGI SAINS DATA",
    "FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN",
    "UNIVERSITAS AIRLANGGA",
)

TABLE_SPECS = {
    "members": {
        "widths": (4250, 4250),
        "rows": (("", ""), ("", ""), ("", ""), ("", "")),
    },
    "features": {
        "widths": (2800, 5700),
        "rows": (
            ("Modul", "Fitur Utama"),
            ("Pelanggan dan kontak", "Data B2B/distributor, PIC, credit_limit_minor, status aktif"),
            ("Lead dan opportunity", "Pipeline Baru, Negosiasi, Deal/Gagal, sales dari HRM"),
            ("Quotation", "Produk dan harga snapshot dari SCM, diskon, status Draft sampai Ditolak"),
            ("Sales order", "Konfirmasi, cek kredit, DP, status boundary, production request"),
            ("Komplain produk", "Tiket per sales order dan lot, prioritas, keputusan SCM, credit note"),
            ("Dashboard dan integrasi", "Penjualan, aging, PaymentStatus, log integrasi"),
        ),
    },
    "technology": {
        "widths": (3500, 5000),
        "rows": (
            ("Komponen", "Teknologi"),
            ("Backend & REST API", "Python, FastAPI"),
            ("Database", "SQLite"),
            ("Pertukaran Data", "REST API, JSON"),
            ("Autentikasi API", "Bearer Token"),
            ("Dokumentasi API", "Swagger UI / OpenAPI"),
            ("Deployment", "Belum ditentukan"),
            ("Pengujian", "Stub mitra dan pengujian API"),
        ),
    },
    "database": {
        "widths": (3500, 5000),
        "rows": (
            ("Kelompok Data", "Tabel"),
            ("Customer", "customers, contacts, credit_checks"),
            ("Penjualan", "leads, quotations, quotation_items, sales_orders, sales_order_items"),
            ("Status dan komplain", "sales_order_status_history, complaints"),
            ("Referensi mitra", "customer_advance_refs, credit_note_refs, invoice_refs"),
            ("Integrasi", "integration_logs, callback_attempts"),
        ),
    },
    "partners": {
        "widths": (3500, 5000),
        "rows": (
            ("Sistem Mitra", "Data yang Dipertukarkan"),
            ("SCM", "Produk dan harga snapshot, production request, quality complaint + lot; balik: stok dan status produksi"),
            ("Keuangan", "Sales order, credit_limit_minor, termin, DP, credit note; balik: credit decision, invoice_id, PaymentStatus, aging"),
            ("HRM", "Sales employee id dan komisi; balik: daftar sales"),
        ),
    },
}

CHAPTER_1 = (
    "BAB I PENDAHULUAN",
    (
        ("heading2", "1.1 Latar Belakang"),
        (
            "body",
            "Divisi *Customer Relationship Management* (CRM) mengelola *customer*, *lead*, "
            "*quotation*, *sales order*, komplain, dan *dashboard*. CRM menjadi pintu masuk "
            "pesanan sekaligus penerima pembaruan status dari SCM dan Keuangan. Tanpa kontrak "
            "yang sama, limit kredit, DP, pemicu invoice, dan status pembayaran dapat berbeda "
            "di tiap modul. PT Panata Jaya Mandiri adalah perusahaan manufaktur komponen "
            "otomotif, yaitu suku cadang. Perusahaan ini dipakai sebagai studi kasus simulasi "
            "praktikum.",
        ),
        (
            "body",
            "Proposal ini mengikuti keputusan `HASIL-DISKUSI-FINAL.md` dan `API-CONTRACT.md`. "
            "Path, field, dan kode status tidak dikarang di sini; bila ada yang belum diputuskan, "
            "item tersebut ditandai sebagai usulan. Seluruh alur adalah asumsi simulasi untuk "
            "praktikum, bukan klaim atas proses bisnis PT Panata Jaya Mandiri.",
        ),
        ("heading2", "1.2 Tujuan Proyek"),
        (
            "numbered",
            (
                "Menjadikan CRM sebagai sumber kebenaran *customer*, *lead*, *quotation*, "
                "*sales order*, dan komplain.",
                "Mengirim *sales order*, `credit_limit_minor`, termin, DP, dan *credit note* "
                "ke Keuangan serta menerima keputusan kredit, `PaymentStatus`, dan *aging*.",
                "Mengirim *production request* dan komplain kualitas ke SCM serta komisi ke HRM, "
                "dengan setiap pertukaran tercatat pada *integration log*.",
            ),
        ),
        ("heading2", "1.3 Ruang Lingkup Proyek"),
        (
            "body",
            "CRM tetap menjadi sumber kebenaran *customer*, *lead*, *quotation*, *sales order*, "
            "dan komplain. Jatuh tempo berasal dari termin pada *sales order*; bila termin kosong, "
            "Keuangan memakai 30 hari. Rincian invoice tetap berada di Keuangan. CRM hanya "
            "menyimpan `invoice_id`, referensi DP, dan referensi *credit note*.",
        ),
        (
            "body",
            "CRM menerima keputusan kredit, `PaymentStatus`, dan ringkasan *aging* per *customer* "
            "per *bucket*, lalu mengirim komisi ke HRM. Kontrak memakai REST `/v1` JSON, "
            "`bearer token` demo, `X-Request-ID`, satu *error envelope*, `amount_minor` integer, "
            "dan `Idempotency-Key` deterministik. Antarmuka pengguna, *deployment*, dan klaim "
            "kesiapan produksi tidak masuk ruang lingkup.",
        ),
    ),
)

CHAPTER_2 = (
    "BAB II RANCANGAN SISTEM CRM",
    (
        ("heading2", "2.1 Gambaran Umum Sistem"),
        (
            "body",
            "Sistem CRM terdiri dari modul Pelanggan dan Kontak, Lead dan Opportunity, "
            "Quotation, Sales Order, Komplain Produk, Dashboard, serta Partner Gateway dan "
            "Integration Log. Antarmuka keluar menyampaikan *sales order*, `credit_limit_minor`, "
            "termin, DP, *credit note*, *production request*, *quality complaint*, dan komisi; "
            "antarmuka masuk menerima keputusan kredit, `invoice_id`, `PaymentStatus`, "
            "status produksi, dan ringkasan *aging*.",
        ),
        (
            "body",
            "Pertukaran data memakai *REST* `/v1` *JSON* dengan *bearer token* demo, "
            "`X-Request-ID`, `Idempotency-Key`, dan satu *error envelope*. Setiap modul memiliki "
            "satu database sendiri dan tidak ada akses langsung ke database modul lain.",
        ),
        ("heading2", "2.2 Fitur dan Modul Aplikasi"),
        ("body", "Modul dan fitur utama CRM dirangkum pada tabel berikut."),
        ("table", "features"),
        ("heading2", "2.3 Alur Proses Bisnis"),
        ("body", "Alur proses bisnis CRM dibagi menjadi enam tahap berikut."),
        ("heading3", "A. Pelanggan, Kontak, dan Lead"),
        (
            "body",
            "Staf penjualan membuat *customer* B2B atau distributor beserta kontak PIC, "
            "`credit_limit_minor`, dan status aktif. *Customer* nonaktif tidak dapat dibuatkan "
            "*quotation* baru. *Lead* bergerak dari Baru ke Negosiasi hingga *Deal* atau Gagal, "
            "dengan *sales* penanggung jawab yang dipilih dari daftar karyawan HRM.",
        ),
        ("heading3", "B. Quotation dan Sales Order"),
        (
            "body",
            "Saat *quotation* dibuat, nama dan harga produk dari SCM disalin sebagai *snapshot* "
            "agar nilai penawaran tidak berubah ketika harga master SCM diperbarui. Isi "
            "*quotation* hanya dapat diubah pada status Draft. *Quotation* yang disetujui "
            "dikonversi menjadi *sales order*; status *sales order* mengikuti boundary "
            "`DRAFT → CONFIRMED → IN_PRODUCTION → READY_TO_SHIP → SHIPPED → COMPLETED`.",
        ),
        ("heading3", "C. Cek Kredit dan DP"),
        (
            "body",
            "Saat *sales order* akan dikonfirmasi, CRM mengirim `credit_limit_minor`, nilai "
            "*sales order*, dan termin ke `POST /v1/credit-checks`. Keuangan menghitung "
            "`exposure = invoice belum lunas + nilai sales order baru`; bila melewati limit, "
            "CRM menerima `422 CREDIT_LIMIT_EXCEEDED` dan *sales order* tetap Draft. "
            "Cek kredit diulang sebelum invoice diterbitkan.",
        ),
        (
            "body",
            "Untuk *customer* baru atau nilai *sales order* di atas Rp 50.000.000, CRM meminta "
            "DP melalui `POST /v1/customer-advances` dengan key "
            "`customer-advance:{sales_order_id}`. DP dicatat Keuangan sebagai liabilitas dan "
            "dipotong saat invoice. Setelah kewajiban DP terpenuhi, CRM mengirim "
            "*production request* ke SCM.",
        ),
        ("heading3", "D. Invoice, PaymentStatus, dan Aging"),
        (
            "body",
            "Saat SCM mengubah status menjadi `SHIPPED`, CRM memanggil `POST /v1/invoices` "
            "dengan data pesanan dan pelanggan, lalu menyimpan `invoice_id` pada *sales order*. "
            "Keuangan menghitung PPN 11%, memakai termin *sales order* atau 30 hari bila kosong, "
            "dan memotong DP. Satu *sales order* hanya boleh memiliki satu invoice.",
        ),
        (
            "body",
            "Keuangan mengirim `PaymentStatus` ke "
            "`POST /api/v1/external/invoices/{invoice_no}/payment-callback` dan mengubah status "
            "pesanan menjadi `COMPLETED` melalui `PATCH /sales-orders/{id}/status` hanya setelah "
            "invoice lunas. CRM menerima ringkasan *aging* per *customer* per *bucket* "
            "0-30, 31-60, 61-90, dan lebih dari 90 hari dari `GET /v1/reports/aging`.",
        ),
        ("heading3", "E. Komplain Produk dan Credit Note"),
        (
            "body",
            "Tiket komplain terikat pada satu *sales order* dan satu `lot_no`, dengan kategori, "
            "prioritas, dan status. Komplain kualitas diteruskan ke SCM melalui "
            "`POST /v1/scm/quality-complaints`. SCM mengembalikan keputusan `DITOLAK`, "
            "`PENGGANTIAN`, atau `POTONGAN_HARGA` serta status `RECEIVED → INVESTIGATING "
            "→ RESOLVED` melalui `PATCH /v1/crm/complaints/{id}/status`.",
        ),
        (
            "body",
            "Keputusan `POTONGAN_HARGA` memicu `POST /v1/credit-notes` dengan key "
            "`credit-note:{complaint_id}`. *Credit note* memotong piutang; tidak ada refund "
            "tunai. Bila lot cacat berasal dari supplier, Keuangan menerbitkan *vendor debit "
            "note* dan mengirimkannya ke SCM.",
        ),
        ("heading3", "F. Komisi dan Integrasi"),
        (
            "body",
            "CRM mengirim komisi penjualan per karyawan ke HRM agar masuk ke *payroll*. "
            "Setiap pertukaran data dicatat pada *integration log*. Mutasi yang menyentuh uang "
            "memakai `Idempotency-Key` deterministik; key sama dengan payload berbeda "
            "menghasilkan `409`, dan callback gagal diulang dengan key asli. Tidak ada akses "
            "langsung ke database Keuangan, SCM, atau HRM.",
        ),
    ),
)

CHAPTER_3 = (
    "BAB III PERANCANGAN TEKNIS DAN IMPLEMENTASI",
    (
        ("heading2", "3.1 Arsitektur dan Teknologi Sistem"),
        (
            "body",
            "Arsitektur CRM memakai satu database per modul tanpa akses lintas database. "
            "Antarmuka HTTP /v1 memakai *JSON*, *bearer token* demo, X-Request-ID, dan satu "
            "*error envelope*. Swagger UI / OpenAPI dipakai untuk dokumentasi Application "
            "Programming Interface (API); pengujian dilakukan dengan *stub* mitra dan "
            "pengujian API.",
        ),
        ("table", "technology"),
        ("heading2", "3.2 Rancangan Basis Data"),
        (
            "body",
            "Entitas konseptual CRM meliputi *customer*, kontak, *lead*, *quotation*, "
            "*sales order*, riwayat status, komplain, dan entri log integrasi. CRM menyimpan "
            "`invoice_id`, referensi DP, dan referensi *credit note* sebagai referensi mitra, "
            "bukan sebagai tabel piutang. Pemetaan kelompok data ke tabel ditunjukkan berikut.",
        ),
        ("table", "database"),
        ("heading2", "3.3 Rancangan Integrasi Antarkelompok"),
        ("body", "Pertukaran data dengan SCM, Keuangan, dan HRM dirangkum pada tabel berikut."),
        ("table", "partners"),
        ("body", "Sepuluh langkah alur integrasi adalah sebagai berikut."),
        (
            "numbered",
            (
                "CRM membuat customer beserta credit_limit_minor dan kontak PIC.",
                "CRM membuat lead, quotation, lalu sales order beserta termin.",
                "CRM memanggil POST /v1/credit-checks saat konfirmasi sales order.",
                "CRM meminta DP via POST /v1/customer-advances bila customer baru atau SO di atas Rp 50.000.000.",
                "CRM mengirim production request ke SCM.",
                "SCM memproses produksi dan mengubah status menjadi SHIPPED.",
                "CRM memanggil POST /v1/invoices dan menyimpan invoice_id.",
                "Keuangan mengirim PaymentStatus dan mengubah status menjadi COMPLETED.",
                "Komplain kualitas memicu credit note dan vendor debit note.",
                "CRM mengirim komisi ke HRM dan membaca aging dari Keuangan.",
            ),
        ),
        ("heading2", "3.4 Rencana Implementasi dan Pengujian"),
        ("body", "Rencana implementasi dan pengujian terdiri dari empat tahap."),
        (
            "numbered",
            (
                "**Perancangan** — Memetakan modul CRM, antarmuka outbound dan inbound, "
                "serta path dan *field* sesuai `API-CONTRACT.md` dan `SINKRONISASI-4-DIVISI.md`.",
                "**Pengembangan** — Membangun modul Pelanggan dan Kontak, Lead dan Opportunity, "
                "Quotation, Sales Order, Komplain Produk, Dashboard, Partner Gateway, dan "
                "Integration Log dengan satu database per modul.",
                "**Integrasi dan Pengujian** — Menguji cek kredit yang ditolak, DP, "
                "pemicu invoice saat SHIPPED, callback PaymentStatus, komplain kualitas, "
                "dan credit note dengan *stub* Keuangan, SCM, dan HRM. Pengamatan dibatasi "
                "pada permintaan yang dipancarkan, *status code*, dan ringkasan yang diterima.",
                "**Evaluasi dan Demonstrasi** — Menunjukkan alur dari *customer* dan "
                "*sales order*, cek kredit, DP, invoice saat SHIPPED, pelunasan, "
                "komplain kualitas, dan *credit note*. Pencatatan setiap pertukaran data "
                "pada *integration log* juga ditunjukkan.",
            ),
        ),
    ),
)

CHAPTERS = (CHAPTER_1, CHAPTER_2, CHAPTER_3)


def add_blank(document, line_spacing: float = 1.5) -> None:
    p = document.add_paragraph()
    paragraphs.set_paragraph_spacing(
        p, before_pt=0.0, after_pt=0.0, line_spacing=line_spacing
    )


def add_cover_line(document, text: str) -> None:
    p = document.add_paragraph()
    paragraphs.set_paragraph_alignment(p, "center")
    paragraphs.set_paragraph_spacing(
        p, before_pt=0.0, after_pt=0.0, line_spacing=1.0
    )
    typography.add_formatted_run(p, text)


def add_grid_table(document, spec_key: str) -> None:
    spec = TABLE_SPECS[spec_key]
    widths = list(spec["widths"])
    rows = spec["rows"]
    table = tables.create_table(document, rows=len(rows), cols=len(widths))
    tables.set_table_col_widths_dxa(table, widths)
    for row, values in zip(table.rows, rows):
        for cell, value in zip(row.cells, values):
            cell.paragraphs[0].add_run(value)
    tables.format_table_cells(table, font_size_pt=10.0, vertical_center=False)


def add_numbered_group(document, items) -> None:
    num_id = lists.ensure_numbering_scheme(
        document,
        num_fmt="decimal",
        restart=True,
        ind_left_dxa=720,
        ind_hanging_dxa=360,
    )
    for item in items:
        lists.add_numbered_paragraph(
            document,
            item,
            num_fmt="decimal",
            num_id=num_id,
            line_spacing=1.5,
            ind_left_dxa=720,
            ind_hanging_dxa=360,
        )


def add_body_paragraph(document, text: str) -> None:
    p = document.add_paragraph()
    paragraphs.format_academic_paragraph(p)
    typography.add_markdown_runs(p, text)


def build_cover(document) -> None:
    for title in COVER_TITLES:
        headings.add_academic_heading(document, title, level=1)
    for _ in range(4):
        add_blank(document)
    add_cover_line(document, GROUP_LINE)
    add_grid_table(document, "members")
    for _ in range(5):
        add_blank(document)
    for line in CAMPUS_IDENTITY:
        add_cover_line(document, line)


def build_block(document, block) -> None:
    kind = block[0]
    if kind == "heading2":
        headings.add_academic_heading(document, block[1], level=2)
    elif kind == "heading3":
        headings.add_academic_heading(document, block[1], level=3)
    elif kind == "body":
        add_body_paragraph(document, block[1])
    elif kind == "numbered":
        add_numbered_group(document, block[1])
    elif kind == "table":
        add_grid_table(document, block[1])
    elif kind == "blank":
        add_blank(document)
    else:
        raise ValueError(f"Unknown block type: {kind!r}")


def generate(output_path: Path) -> None:
    document = docx.Document(str(TEMPLATE))
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    build_cover(document)
    for title, blocks in CHAPTERS:
        headings.add_chapter_heading(document, title)
        for block in blocks:
            build_block(document, block)

    for section in document.sections:
        sections.set_a4_page_size(section)
        sections.set_academic_margins(section)

    document.save(str(output_path))



def main() -> None:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    generate(output)


if __name__ == "__main__":
    main()
