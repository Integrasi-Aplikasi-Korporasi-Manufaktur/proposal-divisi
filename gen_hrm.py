#!/usr/bin/env python3
"""Generate the HRM final-project proposal from the academic DOCX template."""

from __future__ import annotations

import sys
from pathlib import Path

SKILL_ROOT = Path("/home/primarizki/.omp/agent/skills/docx-engine")
sys.path.insert(0, "/home/primarizki/.omp/agent/skills/docx-engine")

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from scripts import sections, headings, paragraphs, tables, lists, typography

TEMPLATE = SKILL_ROOT / "templates" / "academic_standard_a4.docx"
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "proposal-hrm.docx"

COVER_TITLE_1 = "PROPOSAL FINAL PROJECT INTEGRASI APLIKASI KORPORASI"
COVER_TITLE_2 = (
    "RANCANG BANGUN SISTEM HUMAN RESOURCE MANAGEMENT (HRM) "
    "TERINTEGRASI PADA PT PANATA JAYA MANDIRI"
)
COVER_GROUP = "Kelompok ............ SD-A1"
COVER_CAMPUS = [
    "PROGRAM STUDI TEKNOLOGI SAINS DATA",
    "FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN",
    "UNIVERSITAS AIRLANGGA",
]

ITALIC_TERMS = [
    "Idempotency key",
    "Callback",
    "idempotency key",
    "bearer token",
    "deployment",
    "endpoint",
    "payload",
    "retry",
    "callback",
    "field",
    "draft",
]

TABLES = {
    "members": {
        "widths": [4250, 4250],
        "rows": [[], [], [], []],
    },
    "modules": {
        "widths": [2800, 5700],
        "rows": [
            ["Modul", "Fitur Utama"],
            [
                "Master Karyawan dan K3",
                "CRUD karyawan, departemen, jabatan, status kerja, sertifikasi K3",
            ],
            [
                "Absensi dan Cuti",
                "Kehadiran, shift, lembur, pengajuan dan persetujuan cuti",
            ],
            [
                "Rekrutmen dan Manpower",
                "Permintaan tenaga kerja, BudgetReservation, lowongan, "
                "seleksi, auto-onboarding",
            ],
            [
                "Payroll dan Slip Gaji",
                "PayrollAccrual, gaji, tunjangan, lembur, komisi, potongan, slip gaji",
            ],
            [
                "Integration Hub dan Audit Log",
                "Konfigurasi Application Programming Interface (API) mitra, "
                "autentikasi, pencatatan pertukaran data",
            ],
        ],
    },
    "architecture": {
        "widths": [3000, 5500],
        "rows": [
            ["Komponen", "Teknologi"],
            ["Backend & REST API", "Python, FastAPI"],
            ["Database", "SQLite"],
            ["Pertukaran Data", "REST API, JSON"],
            ["Autentikasi API", "Bearer Token"],
            ["Dokumentasi API", "Swagger UI / OpenAPI"],
            ["Deployment", "Belum ditentukan"],
            ["Pengujian", "Stub mitra dan pengujian API"],
        ],
    },
    "database": {
        "widths": [3000, 5500],
        "rows": [
            ["Kelompok Data", "Tabel"],
            ["Pengguna dan Organisasi", "users, departments, company_profile, cost_centers"],
            ["Karyawan dan K3", "employees, certifications"],
            ["Absensi dan Cuti", "attendance_logs, leave_requests"],
            ["Rekrutmen", "manpower_requests, budget_reservations, job_openings, applicants"],
            ["Payroll", "payroll_runs, payroll_items"],
            ["Integrasi", "integration_partners, api_clients, integration_logs"],
        ],
    },
    "partners": {
        "widths": [2000, 6500],
        "rows": [
            ["Sistem Mitra", "Data yang Dipertukarkan"],
            [
                "SCM",
                "Permintaan tenaga kerja, data operator aktif, sertifikasi K3, lembur",
            ],
            ["CRM", "Data sales aktif dan komisi penjualan"],
            ["Keuangan", "BudgetReservation, PayrollAccrual, PaymentStatus, sisa anggaran per cost center"],
        ],
    },
}

CONTENT = [
    ("chapter", "BAB I PENDAHULUAN"),
    ("heading", "1.1 Latar Belakang", 2),
    (
        "body",
        "Divisi HRM mengelola karyawan, absensi, cuti, sertifikasi K3, "
        "rekrutmen, payroll, dan slip gaji. Divisi HRM tidak memiliki gambaran "
        "makro tentang pertukaran data dengan Keuangan. Proposal kelompok HRM "
        "menyebut kebutuhan anggaran, perhitungan gaji, dan pembayaran. Proposal "
        "tidak merinci referensi BudgetReservation, PayrollAccrual, dan "
        "PaymentStatus. Proposal juga tidak merinci siapa yang menghasilkan "
        "referensi, kapan status berubah, dan bagaimana retry ditangani. "
        "PT Panata Jaya Mandiri adalah perusahaan manufaktur komponen otomotif, "
        "yaitu suku cadang. Perusahaan ini dipakai sebagai studi kasus simulasi "
        "praktikum.",
    ),
    (
        "body",
        "HRM tetap menjadi sumber kebenaran domain karyawan dan perhitungan gaji. "
        "HRM mengirim BudgetReservation sebelum rekrutmen, mengirim PayrollAccrual "
        "setelah gaji dihitung dan disetujui, menerima PaymentStatus dari "
        "Keuangan, dan membaca sisa anggaran. Seluruh alur dalam proposal ini "
        "adalah asumsi simulasi untuk praktikum, bukan klaim proses bisnis "
        "PT Panata Jaya Mandiri.",
    ),
    ("heading", "1.2 Tujuan Proyek", 2),
    (
        "list",
        [
            "Merancang alur pengajuan BudgetReservation ke `POST /v1/budget-reservations` "
            "sebelum rekrutmen dimulai, lengkap dengan cost center dan periode.",
            "Merancang alur pengiriman PayrollAccrual ke `POST /v1/payroll-accruals` dan "
            "penerimaan PaymentStatus agar status payroll dan slip gaji diperbarui "
            "setelah pembayaran.",
            "Merancang mekanisme idempotency key, callback, dan pencatatan pertukaran data "
            "pada Integration Hub agar proses dapat diaudit.",
        ],
    ),
    ("heading", "1.3 Ruang Lingkup Proyek", 2),
    (
        "body",
        "Ruang lingkup proposal ini mencakup pengelolaan data karyawan, "
        "departemen, jabatan, dan status kerja. Lingkup tersebut juga mencakup "
        "pencatatan sertifikasi K3; absensi, shift, dan lembur; pengajuan serta "
        "persetujuan cuti. Lingkup tersebut mencakup pula rekrutmen, perhitungan "
        "gaji, dan slip gaji. HRM pemilik kode cost center; Keuangan memakai kode itu "
        "sebagai dimensi jurnal. SCM dan CRM tetap mengirim lembur dan komisi ke HRM, "
        "sementara Keuangan mengelola BudgetReservation, PayrollAccrual, dan PaymentStatus.",
    ),
    (
        "body",
        "Path dan field mengikuti `API-CONTRACT.md` dan `SINKRONISASI-4-DIVISI.md`; "
        "format `payroll_run_id` dan `period` masih terbuka dan ditandai sebagai usulan. "
        "Konfirmasi nominal BudgetReservation dengan kelompok HRM dan implementasi HRM di "
        "repositori berada di luar lingkup. Antarmuka pengguna, deployment, dan klaim "
        "kesiapan produksi juga berada di luar lingkup.",
    ),
    ("chapter", "BAB II RANCANGAN SISTEM HRM"),
    ("heading", "2.1 Gambaran Umum Sistem", 2),
    (
        "body",
        "Sistem HRM dirancang sebagai sumber kebenaran domain karyawan dan "
        "perhitungan gaji. Modul yang direncanakan mencakup Master Karyawan dan "
        "K3, Absensi dan Cuti, serta Rekrutmen dan Manpower. Modul lain mencakup "
        "Payroll dan Slip Gaji serta Integration Hub dan Audit Log. Setiap "
        "modul menggunakan satu database dan tidak diakses langsung oleh "
        "divisi lain.",
    ),
    (
        "body",
        "Pertukaran data dengan divisi lain memakai REST /v1 JSON dengan "
        "autentikasi demo bearer token, X-Request-ID, dan satu error envelope. "
        "HRM mengirim BudgetReservation ke `POST /v1/budget-reservations` dan "
        "PayrollAccrual ke `POST /v1/payroll-accruals`, membaca sisa anggaran dari "
        "`GET /v1/budgets/{cost_center}/remaining`, serta menerima PaymentStatus "
        "melalui callback. Idempotency key dibentuk dari referensi bisnis.",
    ),
    ("heading", "2.2 Fitur dan Modul Aplikasi", 2),
    ("body", "Modul dan fitur utama sistem HRM dirangkum sebagai berikut."),
    ("table", "modules"),
    ("heading", "2.3 Alur Proses Bisnis", 2),
    ("heading", "A. Pengelolaan Karyawan", 3),
    (
        "body",
        "HRM memelihara data karyawan, departemen, jabatan, dan status kerja "
        "serta mencatat sertifikasi K3 untuk dibagikan ke SCM. Akses dibedakan "
        "untuk Admin HR, manajer, dan karyawan. Data karyawan aktif tersedia "
        "bagi SCM dan CRM tanpa mengakses database HRM.",
    ),
    ("heading", "B. Absensi dan Penggajian", 3),
    (
        "body",
        "HRM mencatat kehadiran, shift, dan lembur serta mengelola pengajuan dan "
        "persetujuan cuti. Data lembur diterima dari SCM dan komisi penjualan "
        "diterima dari CRM. Payroll dihitung dari gaji pokok, tunjangan, lembur, "
        "komisi, dan potongan. HRM mengirim PayrollAccrual per karyawan, cost "
        "center, dan komponen melalui `POST /v1/payroll-accruals`; total baris "
        "harus sama dengan total batch, dan selisih ditolak "
        "`422 PAYROLL_TOTAL_MISMATCH`. Keuangan mencatat status POSTED dan PAID, "
        "sedangkan HRM memiliki status draft payroll internal. PaymentStatus "
        "boundary adalah UNPAID, PAID, dan FAILED; pembayaran gagal tidak "
        "mengubah status POSTED. Setelah PaymentStatus diterima melalui callback, "
        "HRM memperbarui status payroll dan slip gaji. Semua pembayaran memakai "
        "maker-checker; nominal di atas Rp 100.000.000 memerlukan finance manager.",
    ),
    ("heading", "C. Rekrutmen Karyawan", 3),
    (
        "body",
        "Proses rekrutmen dimulai dari permintaan tenaga kerja yang dikirim SCM "
        "atau CRM. Sebelum rekrutmen, HRM mengajukan BudgetReservation ke "
        "`POST /v1/budget-reservations` dengan `manpower_request_id`, cost center, "
        "periode, jumlah orang, dan estimasi gaji. Keuangan menyetujui otomatis "
        "bila total tidak melebihi sisa anggaran dan batas auto-approval; di atas "
        "batas, status menjadi PENDING_APPROVAL dan finance manager memutus. "
        "Reservasi yang melebihi sisa anggaran ditolak `422 BUDGET_INSUFFICIENT` "
        "tanpa reservasi sebagian. Reservasi dilepas saat PayrollAccrual "
        "diposting. Kandidat dengan status HIRED diberi identifier EMP-xxx "
        "sehingga data master karyawan dibuat. Idempotency key dibentuk dari "
        "manpower_request_id sehingga pengajuan ulang tidak membuat reservasi ganda.",
    ),
    ("heading", "D. Integrasi Sistem", 3),
    (
        "body",
        "Integration Hub mencatat setiap pertukaran data melalui API mitra, "
        "autentikasi, dan pencatatan pertukaran data untuk keperluan audit; token "
        "tidak pernah disimpan di log. Untuk PayrollAccrual, idempotency key "
        "dibentuk dari payroll_run_id dan period; Keuangan menyimpan kunci "
        "tersebut dan menolak penggunaan ulang dengan payload berbeda (`409`). "
        "Callback dari Keuangan dikirim ke "
        "`POST /api/v1/external/payroll/{batch_code}/payment-callback` dan "
        "diulang dengan kunci yang sama. HRM dapat mengecek status melalui "
        "`GET /v1/payroll-accruals/{run_id}`. HRM menerima PaymentStatus akhir, lalu "
        "memperbarui status payroll dan slip gaji. Setiap modul memakai satu "
        "database dan tidak ada akses database langsung dari divisi lain.",
    ),
    ("chapter", "BAB III PERANCANGAN TEKNIS DAN IMPLEMENTASI"),
    ("heading", "3.1 Arsitektur dan Teknologi Sistem", 2),
    (
        "body",
        "Arsitektur sistem memakai REST /v1 JSON, database per modul, dan "
        "pertukaran data melalui API. Autentikasi memakai demo bearer token "
        "dengan X-Request-ID dan satu error envelope. Dokumentasi API "
        "disediakan melalui Swagger UI / OpenAPI; deployment belum ditentukan. "
        "Pengujian memakai stub mitra dan pengujian API.",
    ),
    ("table", "architecture"),
    ("heading", "3.2 Rancangan Basis Data", 2),
    (
        "body",
        "Setiap modul memiliki satu database dan tidak ada akses database "
        "langsung dari divisi lain. Entitas konseptual meliputi employee, "
        "cost center, manpower request, budget reservation, payroll run, "
        "payroll item, callback delivery, dan integration log entry.",
    ),
    ("table", "database"),
    ("heading", "3.3 Rancangan Integrasi Antarkelompok", 2),
    (
        "body",
        "Pertukaran data antardivisi memakai BudgetReservation, PayrollAccrual, "
        "dan PaymentStatus sebagai referensi bersama.",
    ),
    ("table", "partners"),
    ("body", "Alur pertukaran data berlangsung dalam tujuh langkah berikut."),
    (
        "list",
        [
            "SCM mengirim permintaan operator.",
            "HRM mengajukan BudgetReservation ke /v1/budget-reservations.",
            "Rekrutmen berjalan dan karyawan baru dibuat.",
            "SCM dan CRM mengirim lembur serta komisi.",
            "HRM menghitung payroll dan mengirim PayrollAccrual per cost center.",
            "Keuangan membayar dengan maker-checker dan mengirim PaymentStatus.",
            "HRM memperbarui status payroll dan slip gaji setelah PAID.",
        ],
    ),
    ("heading", "3.4 Rencana Implementasi dan Pengujian", 2),
    ("body", "Tahap implementasi dan pengujian dirancang dalam empat tahap berikut."),
    (
        "list",
        [
            "Perancangan: menetapkan modul, entitas konseptual, path, dan field "
            "sesuai API-CONTRACT.md dan SINKRONISASI-4-DIVISI.md.",
            "Pengembangan: membangun modul HRM, gateway mitra, dan Integration "
            "Hub sesuai rancangan.",
            "Integrasi dan Pengujian: menguji permintaan reservasi, pengiriman "
            "PayrollAccrual, penerimaan callback, dan pembacaan sisa anggaran "
            "terhadap stub Keuangan. Tahap ini juga memeriksa kode status yang "
            "dikembalikan HRM, penolakan 422 PAYROLL_TOTAL_MISMATCH, konflik 409, "
            "dan callback yang diulang dengan key asli.",
            "Evaluasi dan Demonstrasi: menilai hasil pengujian berdasarkan "
            "perilaku eksternal yang diamati dan mendemonstrasikan alur simulasi.",
        ],
    ),
]


def add_runs(paragraph, text: str, size_pt: float = 12.0) -> None:
    """Add text with the document's italic lexicon terms split into runs."""
    cursor = 0
    while cursor < len(text):
        next_pos = len(text)
        next_term = None
        for term in ITALIC_TERMS:
            found = text.find(term, cursor)
            if found != -1 and found < next_pos:
                next_pos, next_term = found, term
        if next_term is None:
            typography.add_formatted_run(paragraph, text[cursor:], size_pt=size_pt)
            return
        if next_pos > cursor:
            typography.add_formatted_run(
                paragraph, text[cursor:next_pos], size_pt=size_pt
            )
        typography.add_formatted_run(
            paragraph, next_term, size_pt=size_pt, italic=True
        )
        cursor = next_pos + len(next_term)


def add_blank(document) -> None:
    p = document.add_paragraph()
    paragraphs.set_paragraph_spacing(p, before_pt=0, after_pt=0, line_spacing=1.5)


def add_cover_line(document, text: str) -> None:
    p = document.add_paragraph()
    paragraphs.set_paragraph_spacing(p, before_pt=0, after_pt=0, line_spacing=1.5)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_runs(p, text)


def add_body(document, text: str) -> None:
    p = document.add_paragraph()
    paragraphs.format_academic_paragraph(p)
    add_runs(p, text)


def add_numbered_group(document, items: list[str]) -> None:
    for index, item in enumerate(items):
        lists.add_numbered_paragraph(
            document,
            item,
            num_fmt="decimal",
            restart=(index == 0),
            line_spacing=1.5,
            size_pt=12.0,
        )


def add_grid_table(document, name: str) -> None:
    spec = TABLES[name]
    widths = spec["widths"]
    source_rows = spec["rows"]
    row_count = len(source_rows)
    col_count = len(widths)
    table = tables.create_table(document, rows=row_count, cols=col_count)
    tables.set_table_col_widths_dxa(table, widths)
    for row_index, source_row in enumerate(source_rows):
        for col_index in range(col_count):
            value = source_row[col_index] if col_index < len(source_row) else ""
            if value:
                table.cell(row_index, col_index).text = value
    tables.format_table_cells(
        table,
        font_size_pt=10.0,
        line_spacing=1.0,
        ensure_no_color=True,
        vertical_center=False,
    )


def set_page_setup(document) -> None:
    for section in document.sections:
        sections.set_a4_page_size(section)
        sections.set_academic_margins(
            section,
            top_cm=4.0,
            bottom_cm=4.0,
            left_cm=3.0,
            right_cm=3.0,
        )


def build(output: Path) -> None:
    document = docx.Document(str(TEMPLATE))
    set_page_setup(document)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    headings.add_academic_heading(document, COVER_TITLE_1, level=1)
    headings.add_academic_heading(document, COVER_TITLE_2, level=1)
    add_blank(document)
    add_cover_line(document, COVER_GROUP)
    add_blank(document)
    add_grid_table(document, "members")
    add_blank(document)
    for line in COVER_CAMPUS:
        add_cover_line(document, line)

    for kind, *payload in CONTENT:
        if kind == "chapter":
            headings.add_chapter_heading(document, payload[0])
        elif kind == "heading":
            headings.add_academic_heading(document, payload[0], level=payload[1])
        elif kind == "body":
            add_body(document, payload[0])
        elif kind == "list":
            add_numbered_group(document, payload[0])
        elif kind == "table":
            add_grid_table(document, payload[0])

    set_page_setup(document)
    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(output))


def main() -> None:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUTPUT
    build(output)


if __name__ == "__main__":
    main()
