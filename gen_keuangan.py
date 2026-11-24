"""Generate proposal-keuangan.docx from the academic A4 template.

The content below mirrors the existing Keuangan proposal. Run with an optional
output path; the default is the sibling proposal-keuangan.docx.
"""

from __future__ import annotations

import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

sys.path.insert(0, "/home/primarizki/.omp/agent/skills/docx-engine")
from scripts import sections, headings, paragraphs, tables, lists, typography

TEMPLATE = "/home/primarizki/.omp/agent/skills/docx-engine/templates/academic_standard_a4.docx"
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "proposal-keuangan.docx"

COVER_TITLE_LINES = (
    "PROPOSAL FINAL PROJECT INTEGRASI APLIKASI KORPORASI",
    "RANCANG BANGUN SISTEM KEUANGAN TERINTEGRASI PADA PT PANATA JAYA MANDIRI",
)
COVER_GROUP_LINE = "Kelompok ............ SD-A1"
CAMPUS_LINES = (
    "PROGRAM STUDI TEKNOLOGI SAINS DATA",
    "FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN",
    "UNIVERSITAS AIRLANGGA",
)

TABLE_WIDTHS = {
    "anggota": [4250, 4250],
    "fitur": [2600, 5900],
    "teknologi": [3000, 5500],
    "basis_data": [3000, 5500],
    "integrasi": [2000, 6500],
}

TABLE_ROWS = {
    "anggota": [["", ""] for _ in range(4)],
    "fitur": [
        ["Modul", "Fitur Utama"],
        ["Anggaran", "BudgetReservation dan MaterialBudgetReservation, sisa anggaran, pelepasan saat accrual atau vendor bill"],
        ["Payroll dan Jurnal", "PayrollAccrual per cost center, jurnal dua tahap, status POSTED dan PAID"],
        ["Utang Vendor", "Three-way match eksak, konsinyasi lewat MaterialConsumption, VendorDebitNote, HPP"],
        ["Piutang Customer", "Invoice saat SHIPPED, DP, credit note, termin, pelunasan sebagian, aging"],
        ["Pembayaran", "Maker-checker, Idempotency-Key, callback PaymentStatus, antrean retry"],
        ["Pelaporan dan Close", "Laba rugi, neraca, aging, sisa anggaran, period close"],
        ["Audit Log", "X-Request-ID, error envelope, audit log append-only"],
    ],
    "teknologi": [
        ["Komponen", "Teknologi"],
        ["Backend & REST Application Programming Interface (API)", "Python, FastAPI"],
        ["Database", "SQLite"],
        ["Pertukaran Data", "REST API, JSON"],
        ["Autentikasi API", "Bearer Token"],
        ["Dokumentasi API", "Swagger UI / OpenAPI"],
        ["Deployment", "Belum ditentukan"],
        ["Pengujian", "Stub mitra dan pengujian API"],
    ],
    "basis_data": [
        ["Kelompok Data", "Tabel"],
        ["Anggaran", "budget_reservations, material_budget_reservations"],
        ["Payroll", "payroll_accruals, journal_entries, journal_lines"],
        ["Utang vendor", "purchase_orders, goods_receipts, vendor_bills, material_consumptions, vendor_debit_notes"],
        ["Piutang", "invoices, invoice_items, customer_advances, credit_notes, payments"],
        ["Pembayaran dan Close", "payment_approvals, period_closes"],
        ["Integrasi", "callback_attempts, audit_logs"],
    ],
    "integrasi": [
        ["Sistem Mitra", "Data yang Dipertukarkan"],
        ["SCM", "PO, GR + lot, vendor bill, material consumption, production cost, material budget reservation; balik: status bill, sisa anggaran, VendorDebitNote"],
        ["CRM", "Sales order, customer, credit_limit_minor, termin, DP, credit note, komplain; balik: PaymentStatus, aging"],
        ["HRM", "BudgetReservation, PayrollAccrual, PaymentStatus; cost center"],
    ],
}

BAB_I = [
    ("subhead", "1.1", "Latar Belakang"),
    ("body", "Tim keuangan belum memiliki satu sumber kebenaran untuk nilai uang. "
             "Anggaran, utang vendor, piutang, dan pembayaran datang dari tiga divisi lain tanpa kontrak yang sama. "
             "Status pembayaran tidak dapat dipakai untuk blokir pengiriman, prioritas produksi, atau keputusan kredit. "
             "PT Panata Jaya Mandiri adalah perusahaan manufaktur komponen otomotif, yaitu suku cadang. "
             "Perusahaan ini dipakai sebagai studi kasus simulasi praktikum."),
    ("body", "Proposal ini membatasi diri pada gambaran makro tentang apa yang diterima Keuangan, "
             "apa yang dicatat, dan apa yang dikembalikan. "
             "Path, field, dan kode status mengikuti API-CONTRACT.md dan SINKRONISASI-4-DIVISI.md; "
             "proposal tidak mengarang field baru. "
             "Seluruh alur yang diuraikan adalah asumsi simulasi untuk praktikum, bukan klaim atas proses bisnis PT Panata Jaya Mandiri."),
    ("subhead", "1.2", "Tujuan Proyek"),
    ("body", "Tujuan proyek ini dirumuskan sebagai berikut."),
    ("list", [
        "Menyatukan pencatatan anggaran, utang vendor, piutang, dan pembayaran dalam satu modul Keuangan sebagai sumber kebenaran nilai uang.",
        "Menahan anggaran, memposting jurnal dua tahap untuk gaji, mencatat utang vendor dan piutang customer, serta memproses pembayaran secara idempoten.",
        "Mengembalikan PaymentStatus, status invoice, sisa anggaran, dan ringkasan aging kepada mitra. Mencatat setiap perubahan saldo atau status dalam audit log.",
    ]),
    ("subhead", "1.3", "Ruang Lingkup Proyek"),
    ("body", "Ruang lingkup proyek adalah simulasi operasional Keuangan pada PT Panata Jaya Mandiri. "
             "Modul menerima BudgetReservation dan PayrollAccrual dari HRM. "
             "Modul menerima purchase order, goods receipt, vendor bill, material consumption, biaya produksi per order, "
             "dan MaterialBudgetReservation dari SCM. "
             "Modul menerima sales order, customer, credit_limit_minor, termin, DP, credit note, dan komplain dari CRM."),
    ("body", "Kontrak yang direncanakan mencakup REST /v1 dengan JSON, bearer token demo, dan propagasi X-Request-ID. "
             "Kontrak juga mencakup satu error envelope, kode status 400, 401, 403, 404, 409, dan 422, "
             "serta Idempotency-Key deterministik per peristiwa. "
             "Perluasan scope mencakup DP, credit note, vendor debit note, period close, maker-checker, "
             "laporan laba rugi dan neraca, serta konsinyasi. "
             "Antarmuka pengguna, deployment, dan integrasi bank nyata tidak masuk ruang lingkup."),
]

BAB_II = [
    ("subhead", "2.1", "Gambaran Umum Sistem"),
    ("body", "Satu modul Keuangan menjadi pusat pencatatan nilai uang. "
             "Modul menerima BudgetReservation dan PayrollAccrual dari HRM. "
             "Modul menerima purchase order, goods receipt, vendor bill, material consumption, biaya produksi per order, "
             "dan MaterialBudgetReservation dari SCM. "
             "Modul menerima sales order, customer, credit_limit_minor, termin, DP, credit note, dan komplain dari CRM."),
    ("body", "Modul menahan anggaran dan memposting jurnal dua tahap untuk gaji. "
             "Modul mencatat utang vendor dan piutang customer serta memproses pembayaran secara idempoten. "
             "Modul mengembalikan PaymentStatus, status invoice, sisa anggaran, dan ringkasan aging ke mitra. "
             "Setiap perubahan saldo atau status masuk audit log. "
             "Seluruh nilai uang disimpan sebagai amount_minor bulat dengan mata uang IDR, tanpa floating point."),
    ("subhead", "2.2", "Fitur dan Modul Aplikasi"),
    ("body", "Fitur dan modul aplikasi yang direncanakan ditunjukkan berikut."),
    ("table", "fitur"),
    ("subhead", "2.3", "Alur Proses Bisnis"),
    ("body", "Alur proses bisnis yang disimulasikan terdiri atas lima bagian."),
    ("subhead3", "A. Pengelolaan Anggaran"),
    ("body", "HRM mengirim BudgetReservation per cost center dan periode. "
             "SCM mengirim MaterialBudgetReservation saat purchase order dibuat, dengan batas otomatis Rp 250.000.000 per PO. "
             "Keuangan menolak reservasi yang melebihi sisa anggaran dengan kode 422 tanpa membuat reservasi sebagian. "
             "Reservasi gaji dilepas saat PayrollAccrual diposting; reservasi bahan dilepas saat vendor bill diposting. "
             "Setiap reservasi dilepas tepat satu kali agar anggaran tidak berkurang dua kali. "
             "Sisa anggaran dapat dibaca langsung oleh HRM dan SCM melalui GET /v1/budgets/{cost_center}/remaining."),
    ("subhead3", "B. Payroll dan Pembayaran"),
    ("body", "HRM mengirim PayrollAccrual per karyawan, cost center, dan komponen. "
             "Keuangan memeriksa total rekap terhadap jumlah barisnya; selisih ditolak 422 PAYROLL_TOTAL_MISMATCH. "
             "Saat rekap diterima, jurnal accrual diposting: Dr Beban Gaji per cost center / Cr Utang Gaji. "
             "Saat pembayaran diproses, jurnal settlement diposting terpisah: Dr Utang Gaji / Cr Kas. "
             "Status PayrollAccrual hanya POSTED dan PAID, sedangkan PaymentStatus boundary adalah UNPAID, PAID, dan FAILED. "
             "Semua pembayaran memakai maker-checker; nominal di atas Rp 100.000.000 memerlukan finance manager. "
             "Callback outbox dengan antrean retry mengirim status akhir, dan HRM dapat membaca status langsung."),
    ("subhead3", "C. Utang Vendor dan Konsinyasi"),
    ("body", "SCM mengirim purchase order, goods receipt beserta lot_no, vendor bill, material consumption, dan biaya produksi per order. "
             "Keuangan mencocokkan kuantitas dan harga secara eksak; kuantitas ditagih harus sama dengan kuantitas diterima dan tidak melebihi kuantitas pesanan. "
             "Selisih ditolak 422, tanpa toleransi dan tanpa penerimaan sebagian. "
             "Pembelian biasa: utang diakui saat vendor bill lolos match, dan MaterialBudgetReservation dilepas pada titik itu. "
             "HPP pembelian biasa dicatat saat invoice customer diterbitkan. "
             "Konsinyasi: goods receipt mencatat stok fisik dengan ownership SUPPLIER, tanpa utang dan tanpa pelepasan anggaran. "
             "Saat produksi menarik barang, SCM mengirim MaterialConsumption; di titik itu three-way match dijalankan, utang diakui, anggaran dilepas, dan HPP terbentuk. "
             "Lot cacat dari supplier memicu VendorDebitNote ke supplier."),
    ("subhead3", "D. Piutang, DP, dan Credit Note"),
    ("body", "Invoice customer diterbitkan saat sales order berstatus SHIPPED, bukan saat sales order dibuat. "
             "Keuangan memakai termin dari sales order atau 30 hari bila termin kosong, menghitung PPN 11%, dan memotong CustomerAdvance yang sudah diterima. "
             "Satu sales order hanya dapat memiliki satu invoice. "
             "Cek kredit diulang sebelum invoice; bila exposure melewati limit, invoice ditahan 422 CREDIT_LIMIT_EXCEEDED. "
             "Pembayaran sebagian dialokasikan ke invoice paling tua yang jatuh tempo. "
             "Status invoice hanya ISSUED, PARTIALLY_PAID, dan PAID; OVERDUE dihitung saat dibaca. "
             "Bucket aging 0-30, 31-60, 61-90, dan lebih dari 90 hari dihitung dari jatuh tempo. "
             "Keputusan komplain POTONGAN_HARGA memicu CreditNote yang memotong piutang; tidak ada refund tunai."),
    ("subhead3", "E. Integrasi, Period Close, dan Laporan"),
    ("body", "Pertukaran data memakai REST /v1 dengan JSON, bearer token demo, propagasi X-Request-ID, dan satu error envelope. "
             "Semua mutasi uang memakai Idempotency-Key; key sama dengan payload berbeda menghasilkan 409. "
             "Setiap perubahan saldo atau status masuk audit log append-only tanpa token. "
             "Buku periode ditutup pada tanggal 5 bulan berikutnya melalui POST /v1/periods/{period}/close; "
             "mutasi setelah close ditolak 422 PERIOD_CLOSED sampai dibuka dengan persetujuan tertulis. "
             "Laporan laba rugi, neraca, aging, dan sisa anggaran tersedia melalui GET /v1/reports/profit-loss, "
             "GET /v1/reports/balance-sheet, GET /v1/reports/aging, dan GET /v1/reports/budget."),
]

BAB_III = [
    ("subhead", "3.1", "Arsitektur dan Teknologi Sistem"),
    ("body", "Arsitektur memakai satu basis data per modul tanpa query atau join lintas basis data. "
             "Kontrak ditulis sebelum handler. "
             "Teknologi yang direncanakan dirangkum berikut."),
    ("table", "teknologi"),
    ("subhead", "3.2", "Rancangan Basis Data"),
    ("body", "Entitas konseptual yang direncanakan mencakup budget reservation, material budget reservation, payroll accrual, dan journal entry. "
             "Entitas lain mencakup vendor bill, material consumption, customer advance, credit note, vendor debit note, "
             "invoice, payment, period close, callback attempt, dan audit entry."),
    ("body", "Kelompok data dan tabelnya dirangkum berikut."),
    ("table", "basis_data"),
    ("subhead", "3.3", "Rancangan Integrasi Antarkelompok"),
    ("body", "Integrasi direncanakan dengan tiga sistem mitra berikut."),
    ("table", "integrasi"),
    ("body", "Delapan langkah pertukaran data yang disimulasikan adalah sebagai berikut."),
    ("list", [
        "CRM mengirim sales order, credit_limit_minor, dan termin; Keuangan menjalankan cek kredit.",
        "CRM mengirim DP bila customer baru atau nilai SO di atas Rp 50.000.000.",
        "SCM membuat PO dan mengirim MaterialBudgetReservation; SCM mengirim GR beserta lot.",
        "SCM mengirim vendor bill; Keuangan mencocokkan tiga arah dan melepas reservasi bahan.",
        "HRM mengirim BudgetReservation, lalu PayrollAccrual setelah gaji dihitung.",
        "CRM memicu invoice saat SHIPPED; Keuangan memotong DP dan menghitung PPN.",
        "Pembayaran customer dan payroll diproses dengan maker-checker; PaymentStatus dikirim ke mitra.",
        "Komplain kualitas memicu CreditNote dan VendorDebitNote; periode ditutup dan laporan tersedia.",
    ]),
    ("subhead", "3.4", "Rencana Implementasi dan Pengujian"),
    ("body", "Pelaksanaan proyek dibagi menjadi empat tahap."),
    ("list", [
        "Perancangan: Menyusun kontrak antarmodul dan kontrak API sebelum handler ditulis, serta memfinalisasi modul, basis data, dan asumsi simulasi.",
        "Pengembangan: Membangun seluruh permukaan HTTP Keuangan dengan Python, FastAPI, dan SQLite menggunakan amount_minor bulat serta idempotensi pembayaran.",
        "Integrasi dan Pengujian: Menguji perilaku eksternal pada batas HTTP /v1. Stub HRM, SCM, dan CRM dipakai untuk pertukaran data masuk dan keluar.",
        "Evaluasi dan Demonstrasi: Memeriksa kode status, body respons, perubahan saldo dan status melalui API, serta payload yang diterima mitra stub.",
    ]),
    ("body", "Pengujian hanya mengamati perilaku eksternal, tanpa asersi pada fungsi internal atau tata letak penyimpanan. "
             "Batas HTTP /v1 adalah satu-satunya seam pengujian; keputusan proposal ini perlu dikonfirmasi sebelum implementasi dimulai. "
             "Kasus uji wajib mencakup cek kredit yang gagal, invoice ganda dengan Idempotency-Key, selisih three-way match 422, "
             "konsinyasi yang baru mengakui utang saat konsumsi, callback PaymentStatus yang diulang, "
             "penolakan mutasi setelah period close, dan pembayaran di atas Rp 100.000.000 yang menunggu finance manager."),
]


def centered_line(document, text: str):
    """Cover and campus identity line: centered, 1.5 spacing, no indent."""
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt = paragraph.paragraph_format
    fmt.line_spacing = 1.5
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.first_line_indent = Pt(0)
    typography.add_formatted_run(paragraph, text, size_pt=12.0, color_rgb=(0, 0, 0))
    return paragraph


def body_paragraph(document, text: str):
    """Justified 12 pt body text with 720-twip first-line indent."""
    paragraph = document.add_paragraph()
    paragraphs.format_academic_paragraph(paragraph)
    typography.add_formatted_run(paragraph, text, size_pt=12.0, color_rgb=(0, 0, 0))
    return paragraph


def numbered_subhead(document, number: str, title: str):
    """Create a Heading 2 through the engine, then apply its chapter number.

    The engine's counter runs across chapters, while a new BAB restarts X.Y.
    """
    paragraph = headings.add_numbered_academic_heading(document, title, level=2)
    paragraph.runs[0].text = f"{number} {title}"
    return paragraph


def add_grid_table(document, key: str):
    """DXA grid table, 8500 DXA wide, no shading, single-spaced 10 pt cells."""
    widths = TABLE_WIDTHS[key]
    rows = TABLE_ROWS[key]
    table = tables.create_table(document, rows=len(rows), cols=len(widths))
    tables.set_table_col_widths_dxa(table, widths)
    for row_index, values in enumerate(rows):
        for col_index, value in enumerate(values):
            table.rows[row_index].cells[col_index].text = value
    tables.apply_grid_table_borders(table, sz=4)
    tables.format_table_cells(table, font_size_pt=10.0, line_spacing=1.0)
    return table


def render_blocks(document, blocks) -> None:
    for kind, *payload in blocks:
        if kind == "subhead":
            numbered_subhead(document, payload[0], payload[1])
        elif kind == "subhead3":
            headings.add_academic_heading(document, payload[0], level=3)
        elif kind == "body":
            body_paragraph(document, payload[0])
        elif kind == "list":
            lists.add_numbered_list(
                document,
                items=payload[0],
                num_fmt="decimal",
                restart=True,
                line_spacing=1.5,
            )
        elif kind == "table":
            add_grid_table(document, payload[0])
        else:
            raise ValueError(f"Unknown block kind: {kind}")


def build_document():
    document = docx.Document(TEMPLATE)
    first_section = document.sections[0]
    sections.set_a4_page_size(first_section)
    sections.set_academic_margins(first_section)

    for line in COVER_TITLE_LINES:
        headings.add_academic_heading(document, line, level=1)
    centered_line(document, COVER_GROUP_LINE)
    add_grid_table(document, "anggota")
    for line in CAMPUS_LINES:
        centered_line(document, line)

    headings.add_chapter_heading(document, "BAB I PENDAHULUAN")
    render_blocks(document, BAB_I)
    headings.add_chapter_heading(document, "BAB II RANCANGAN SISTEM KEUANGAN")
    render_blocks(document, BAB_II)
    headings.add_chapter_heading(document, "BAB III PERANCANGAN TEKNIS DAN IMPLEMENTASI")
    render_blocks(document, BAB_III)

    for section in document.sections:
        sections.set_a4_page_size(section)
        sections.set_academic_margins(section)
    return document


def main() -> None:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    build_document().save(output)


if __name__ == "__main__":
    main()
