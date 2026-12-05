# Patch Google Docs — Sinkronisasi 4 Divisi

**Dokumen:** UAS IAK GRUP 2 MANUFAKTUR (`1XNfHdPGx2OlD9iPZig0VLUuSHLe4BNqeEQFPQL01Mpw`)

**Hasil tes Google Drive MCP:** berhasil. Autentikasi OAuth aktif sebagai `whyichoosethis@gmail.com`, dokumen terbaca, dan empat tab terdeteksi: CRM (`t.tw6rt6uefqmd`), HRM (`t.qc8rdbg7lduo`), Keuangan (`t.0`), SCM (`t.h7ouvevwyopp`). Tool `findAndReplaceInDoc` juga berhasil menghitung kecocokan dalam mode `dryRun`.

**Status penulisan:** untuk tab Keuangan, lima penggantian path otomatis sudah dijalankan pada 2026-11-22 dan detail sisanya ada di `PATCH-KEUANGAN.md`. Tab CRM, HRM, dan SCM belum ditulis. Perubahan struktural tetap perlu paste manual. Pembaruan teks 2026-11-24 menambahkan baris kelima callback, daftar 19 key idempotensi, tiga path final, kesetaraan `run_id`/`payroll_run_id`/`batch_code`, serta pemisahan `PARTIALLY_PAID` dari `PARTIAL`; pembaruan ini belum diterapkan ke Google Doc.

**Cara pakai:** jalankan bagian **OTOMATIS** lebih dulu, baru paste bagian **MANUAL**. Buka tab yang disebut, cari teks pada bagian **GANTI**, lalu paste teks pada bagian **MENJADI**. Untuk tabel, hapus tabel lama lalu paste tabel baru dari `PATCH-GOOGLE-DOCS.docx` agar tetap berbentuk tabel. Bagian **OTOMATIS** bisa dijalankan lewat `findAndReplaceInDoc` bila diminta.

Legenda:

- **OTOMATIS** — find-and-replace teks, sudah dihitung dengan `dryRun`.
- **MANUAL** — paragraf, tabel, atau sisipan yang harus dipaste.
- **GAMBAR** — gambar yang perlu diganti atau disesuaikan.

---

## Tab CRM

### CRM-A · Tabel 2.2 Layanan API — MANUAL

Ganti seluruh Tabel 2.2 dengan:

| Pihak | Fungsi | Method | Endpoint |
|---|---|---|---|
| CRM | Data pelanggan | GET | `/customers/{id}` |
| CRM | Daftar dan detail pesanan | GET | `/sales-orders`, `/sales-orders/{id}` |
| CRM | Ubah status pesanan | PATCH | `/sales-orders/{id}/status` |
| CRM | Ubah status komplain kualitas | PATCH | `/v1/crm/complaints/{id}/status` |
| CRM | Data komisi sales | GET | `/v1/sales/komisi?periode=YYYY-MM` |
| SCM | Produk, harga, dan stok | GET | `/v1/scm/products`, `/v1/scm/products/{id}` |
| SCM | Permintaan produksi | POST | `/v1/scm/production-requests` |
| SCM | Status produksi | GET | `/v1/scm/production-requests/{id}` |
| SCM | Komplain kualitas produk | POST | `/v1/scm/quality-complaints` |
| SCM | Status komplain kualitas | GET | `/v1/scm/quality-complaints/{id}` |
| Keuangan | Cek limit kredit | POST | `/v1/credit-checks` |
| Keuangan | DP customer | POST | `/v1/customer-advances` |
| Keuangan | Pembuatan invoice | POST | `/v1/invoices` |
| Keuangan | Credit note | POST | `/v1/credit-notes` |
| Keuangan | Aging per customer | GET | `/v1/reports/aging` |
| HRM | Daftar karyawan sales; query `role=sales` | GET | `/api/v1/external/employees` |
| HRM | Ajukan permintaan tenaga kerja | POST | `/api/v1/external/manpower-requests` |
| HRM | Baca status permintaan tenaga kerja | GET | `/api/v1/external/manpower-requests` |

Catatan: path Keuangan sudah final. Path eksternal HRM (`/api/v1/external/...`), `/v1/sales/komisi`, path SCM `/v1/scm/products`, `POST /v1/scm/production-requests`, `GET /v1/scm/production-requests/{id}`, `POST /v1/scm/quality-complaints`, `GET /v1/scm/quality-complaints/{id}`, `GET /v1/operasional/lembur`, dan `PATCH /v1/crm/complaints/{id}/status` sudah final. Path CRM lainnya tetap usulan pemilik masing-masing.

**GANTI** (C13) kalimat “Nama endpoint pada Tabel 2.2 masih bersifat usulan awal” dengan:

> Nama endpoint pada Tabel 2.2 terdiri atas path final dan path usulan. Path Keuangan (`/v1/credit-checks`, `/v1/customer-advances`, `/v1/invoices`, `/v1/credit-notes`, `/v1/reports/aging`) sudah final. Path eksternal HRM (`/api/v1/external/employees`, `/api/v1/external/manpower-requests`), `/v1/sales/komisi`, path SCM (`/v1/scm/products`, `POST /v1/scm/production-requests`, `GET /v1/scm/production-requests/{id}`, `POST /v1/scm/quality-complaints`, `GET /v1/scm/quality-complaints/{id}`, `GET /v1/operasional/lembur`), dan `PATCH /v1/crm/complaints/{id}/status` juga sudah final. Path CRM lainnya tetap usulan pemilik masing-masing.

### CRM-B · Subbab 2.3 paragraf penagihan — MANUAL

**GANTI** paragraf yang dimulai dengan: “Pada tahap penagihan, pemicu pembuatan tagihan dilakukan secara otomatis…”

**MENJADI:**

> Pada tahap penagihan, pemicu pembuatan tagihan dilakukan secara otomatis melalui integrasi antarmodul. Saat modul SCM memperbarui status sales order menjadi `SHIPPED` melalui `PATCH /sales-orders/{id}/status`, CRM memanggil `POST /v1/invoices` ke Keuangan dengan data pesanan dan pelanggan. Keuangan menerbitkan invoice, menghitung PPN 11%, memakai termin sales order atau 30 hari bila kosong, dan mengembalikan `invoice_id` yang disimpan CRM. Sebelum invoice terbit, Keuangan mengulang cek kredit; bila exposure melewati limit, invoice ditahan `422 CREDIT_LIMIT_EXCEEDED`. Setelah pelanggan melunasi, Keuangan mengirim `PaymentStatus` ke `POST /api/v1/external/invoices/{invoice_no}/payment-callback` dan mengubah status pesanan menjadi `COMPLETED`. Komplain kualitas diteruskan ke SCM beserta `lot_no`.

### CRM-C · Subbab 2.6 poin 1–3 — MANUAL

**GANTI** tiga poin penjelasan mekanisme di bawah Tabel 2.2 dengan:

> 1) **Sinkronisasi status dan pemicu invoice:** SCM dan Keuangan memperbarui status pesanan melalui `PATCH /sales-orders/{id}/status` dengan validasi kepemilikan status. Cek kredit memakai key `credit-check:{sales_order_id}`. Saat status menjadi `SHIPPED`, CRM memanggil `POST /v1/invoices` dengan key `invoice:{sales_order_id}` dan menyimpan `invoice_id`. Keuangan mengirim `PaymentStatus` dan menetapkan `COMPLETED` hanya setelah invoice lunas.
>
> 2) **Cek kredit dan DP:** Saat konfirmasi sales order, CRM mengirim `credit_limit_minor`, nilai SO, dan termin ke `POST /v1/credit-checks`. Untuk customer baru atau nilai SO di atas Rp 50.000.000, CRM meminta DP melalui `POST /v1/customer-advances` dengan key `customer-advance:{sales_order_id}`. DP dipotong saat invoice.
>
> 3) **Komplain kualitas dan credit note:** CRM mengirim `POST /v1/scm/quality-complaints` beserta `lot_no` dan `order_id`. SCM mengembalikan keputusan `DITOLAK`, `PENGGANTIAN`, atau `POTONGAN_HARGA` serta status `RECEIVED → INVESTIGATING → RESOLVED` melalui `PATCH /v1/crm/complaints/{id}/status`. Keputusan `POTONGAN_HARGA` memicu `POST /v1/credit-notes` dengan key `credit-note:{complaint_id}`.

### CRM-D · Subbab 2.5 Rancangan Database — MANUAL

**GANTI** kalimat “Basis data modul CRM terdiri atas sembilan tabel utama…” dan kalimat berikutnya dengan:

> Basis data modul CRM terdiri atas sembilan tabel utama: `customers`, `contacts`, `leads`, `quotations`, `quotation_items`, `sales_orders`, `sales_order_items`, `sales_order_status_history`, dan `complaints`. Tiga tabel referensi ditambahkan untuk integrasi: `credit_checks`, `customer_advances`, dan `credit_notes`. Entitas milik modul lain tidak dibuatkan tabel master; CRM hanya menyimpan `sales_id` (HRM), `product_id` dan `production_request_id` (SCM), serta `invoice_id` (Keuangan).
>
> Tabel `sales_order_status_history` mencatat riwayat status beserta modul pelakunya, waktu, dan catatan. Kolom `sync_status` pada `sales_orders` menandai pesanan yang gagal dikirim agar dapat diulang. Mutasi yang menyentuh uang memakai `Idempotency-Key` deterministik; key sama dengan payload berbeda menghasilkan `409`.

### CRM-E · Subbab 2.4 Status Pesanan — MANUAL

**SISIPKAN** setelah paragraf aturan transisi:

> Status internal CRM dipetakan ke boundary `OrderStatus`: `DRAFT`, `CONFIRMED`, `IN_PRODUCTION`, `READY_TO_SHIP`, `SHIPPED`, dan `COMPLETED`. `COMPLETED` hanya ditetapkan Keuangan lewat callback pelunasan. `PaymentStatus` yang dipakai callback adalah `UNPAID`, `PARTIAL`, `PAID`, dan `FAILED`. `OVERDUE` tidak disimpan sebagai status; nilainya dihitung saat data dibaca.

### CRM-F · Subbab 3.1 Hal yang Perlu Disepakati — MANUAL

**GANTI** delapan poin dengan status berikut:

> 1) **Waktu pembuatan invoice — selesai:** invoice diterbitkan saat sales order `SHIPPED`.
>
> 2) **Pemilik harga produk — selesai:** SCM pemegang master harga; CRM menyimpan snapshot saat quotation dibuat.
>
> 3) **Cek kredit dan termin — selesai:** CRM mengirim `credit_limit_minor` dan termin; Keuangan menghitung exposure. Aging diterima lewat `GET /v1/reports/aging`.
>
> 4) **Bentuk permintaan produksi — selesai:** satu permintaan per sales order dengan daftar `items` (`{order_id, requested_date, items: [{product_id, quantity}]}`).
>
> 5) **Status pembatalan pesanan — terbuka:** perlu tidaknya status `CANCELLED` dan modul yang berwenang.
>
> 6) **Alur balik komplain kualitas — selesai:** keputusan `DITOLAK`/`PENGGANTIAN`/`POTONGAN_HARGA`; callback `PATCH /v1/crm/complaints/{id}/status`.
>
> 7) **Ruang lingkup HRM — selesai:** CRM mengambil daftar sales dan mengirim komisi; HRM memakai komisi pada payroll.
>
> 8) **Autentikasi dan kontrak — selesai:** Bearer token demo, `/v1`, `X-Request-ID`, satu error envelope, `amount_minor` integer + `currency: "IDR"`.

### CRM-G · Gambar

- **Gambar 2.1** (posisi CRM): tambahkan panah cek kredit, DP, dan credit note ke Keuangan. Tidak wajib untuk sinkronisasi teks.
- **Gambar 2.2** (alur kerja): tambahkan langkah cek kredit, DP, invoice saat `SHIPPED`, `PaymentStatus`, dan credit note. Tidak ada gambar pengganti siap pakai; buat manual bila perlu.
- **Gambar 2.3** (status pesanan): ganti label status menjadi boundary `DRAFT`–`COMPLETED`.
- **Gambar 2.4** (ERD): tambahkan `credit_checks`, `customer_advances`, dan `credit_notes`.

---

## Tab HRM

### HRM-A · Tabel 2.2 Rancangan Data — MANUAL

Ganti isi tabel dengan:

| Data | Arah | Mitra | Kegunaan |
|---|---|---|---|
| Data karyawan (`EMP-xxx`) | Masuk | Keuangan, CRM, SCM | ID karyawan bersama |
| Permintaan tenaga kerja | Masuk | SCM, CRM | Dasar pembukaan lowongan |
| `BudgetReservation` | Keluar | Keuangan | Reservasi anggaran rekrutmen |
| Cost center | Keluar | Keuangan | Dimensi jurnal |
| Data lembur shift | Keluar | SCM | Komponen lembur pada payroll |
| Komisi sales | Keluar | CRM | Komponen komisi pada payroll |
| `PayrollAccrual` | Keluar | Keuangan | Posting beban gaji dan utang gaji |
| `PaymentStatus` | Masuk | Keuangan | Mengubah status batch menjadi `PAID` |

### HRM-B · Subbab 2.4.1 Permintaan Tenaga Kerja — MANUAL

**GANTI** paragraf yang dimulai “Kebutuhan tenaga kerja berasal dari SCM atau CRM…” dengan:

> Kebutuhan tenaga kerja berasal dari SCM atau CRM. Kedua sistem mengirim permintaan tenaga kerja ke HRM melalui API, berisi posisi, departemen, jumlah orang, cost center, periode, dan estimasi gaji. HRM menyimpan permintaan, lalu mengajukan `BudgetReservation` ke `POST /v1/budget-reservations` dengan key `budget-reservation:{manpower_request_id}`. Keuangan menyetujui otomatis bila total tidak melebihi sisa anggaran dan batas auto-approval; di atas batas, status menjadi `PENDING_APPROVAL` dan finance manager memutus. Reservasi yang melebihi sisa anggaran ditolak `422 BUDGET_INSUFFICIENT` tanpa reservasi sebagian. Jika disetujui, lowongan dibuka dengan status `OPEN`.

### HRM-C · Subbab 2.5.2 Pembayaran Gaji — MANUAL

**GANTI** paragraf yang dimulai “Batch payroll berstatus DRAFT dikirim ke sistem Keuangan…” dengan:

> Batch payroll berstatus `DRAFT` dihitung dan dikirim ke Keuangan sebagai `PayrollAccrual` melalui `POST /v1/payroll-accruals` dengan key `payroll-accrual:{payroll_run_id}:{period}`. `run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama untuk satu batch payroll; `run_id` dipakai pada `GET /v1/payroll-accruals/{run_id}` dan `batch_code` pada callback. Total baris harus sama dengan total batch; selisih ditolak `422 PAYROLL_TOTAL_MISMATCH`. Keuangan memposting jurnal `Dr Beban Gaji / Cr Utang Gaji` dan mengembalikan nomor referensi. Setelah gaji dibayarkan dengan maker–checker, Keuangan memanggil `POST /api/v1/external/payroll/{batch_code}/payment-callback` dengan `PaymentStatus`. HRM memperbarui status batch menjadi `PAID` dan baru setelah itu slip gaji dapat dicetak. Pembayaran `FAILED` tidak mengubah status `POSTED` dan dapat dicoba ulang dengan key yang sama.

### HRM-D · Subbab 3.2 Rekomendasi — MANUAL

**TAMBAHKAN** dua butir:

> - Menyepakati format `payroll_run_id` dan `period`, kesetaraan `run_id`/`payroll_run_id`/`batch_code`, serta nominal `BudgetReservation` dengan Keuangan sebelum implementasi.
> - Menetapkan cost center sebagai kode milik HRM dan memakainya konsisten pada `PayrollAccrual`.

### HRM-E · Gambar

- **Gambar 2.4.1** (permintaan tenaga kerja): ganti label “Cek anggaran ke Keuangan” menjadi `POST /v1/budget-reservations`.
- **Gambar 2.5.2** (pembayaran gaji): ganti “rekap payroll” menjadi `PayrollAccrual` dan tambahkan callback `PaymentStatus`.
- Tidak ada gambar pengganti siap pakai; teks tetap sinkron tanpa mengubah gambar.

---

## Tab Keuangan

### K-A · Tabel 2.3 Endpoint yang Disediakan Keuangan — MANUAL

Ganti seluruh tabel dengan:

| Method | Path | Pemanggil | Fungsi |
|---|---|---|---|
| POST | `/oauth/token` | semua mitra | Tukar kredensial demo menjadi token |
| POST | `/v1/budget-reservations` | HRM | Reservasi komitmen gaji per cost center dan periode |
| POST | `/v1/material-budget-reservations` | SCM | Reservasi anggaran bahan saat PO |
| POST | `/v1/credit-checks` | CRM | Hitung exposure terhadap limit |
| POST | `/v1/customer-advances` | CRM | Catat DP sebagai liabilitas |
| POST | `/v1/invoices` | CRM | Terbitkan invoice saat `SHIPPED` |
| POST | `/v1/credit-notes` | CRM | Potong piutang dari komplain kualitas |
| POST | `/v1/purchase-orders` | SCM | Kirim PO untuk three-way match |
| POST | `/v1/goods-receipts` | SCM | Kirim GR, harga, lot, kepemilikan |
| POST | `/v1/vendor-bills` | SCM | Ajukan tagihan supplier |
| POST | `/v1/material-consumptions` | SCM | Titik utang dan HPP konsinyasi |
| POST | `/v1/production-costs` | SCM | Biaya produksi per order |
| POST | `/v1/payroll-accruals` | HRM | Posting beban gaji dan utang gaji |
| GET | `/v1/payroll-accruals/{run_id}` | HRM | Cek status accrual |
| GET | `/v1/budgets/{cost_center}/remaining` | HRM, SCM | Sisa anggaran |
| POST | `/v1/payments` | internal (maker) | Buat pembayaran |
| POST | `/v1/payments/{id}/approve` | internal (checker) | Setujui pembayaran |
| POST | `/v1/periods/{period}/close` | internal | Tutup buku periode |
| GET | `/v1/reports/profit-loss` | internal | Laba rugi |
| GET | `/v1/reports/balance-sheet` | internal | Neraca |
| GET | `/v1/reports/aging` | CRM | Aging per customer per bucket |
| GET | `/v1/reports/budget` | HRM, SCM | Sisa anggaran per cost center |

### K-B · Tabel 2.4 Endpoint Mitra yang Dipanggil Keuangan — MANUAL

Ganti seluruh tabel dengan:

| Mitra | Method | Path | Fungsi |
|---|---|---|---|
| HRM | POST | `/api/v1/external/payroll/{batch_code}/payment-callback` | Kirim `PaymentStatus` payroll |
| CRM | PATCH | `/sales-orders/{id}/status` | Ubah status menjadi `COMPLETED` saat invoice lunas |
| CRM | POST | `/api/v1/external/invoices/{invoice_no}/payment-callback` | Kirim `PaymentStatus` invoice |
| SCM | POST | `/api/v1/external/vendor-bills/{bill_no}/status` | Kirim status pelunasan tagihan |
| SCM | POST | `/api/v1/external/vendor-debit-notes/{debit_note_no}` | Kirim `VendorDebitNote` hasil komplain kualitas |

Catatan: callback VendorDebitNote memakai key `vendor-debit-note:{complaint_id}` dengan payload `lot_no`, `supplier_code`, `amount_minor`, dan `currency`. Callback gagal diulang dengan key asli.

### K-C · Tabel 2.1 Kelompok Tabel Basis Data — MANUAL

Ganti seluruh tabel dengan:

| Kelompok Data | Tabel |
|---|---|
| Anggaran | `budget_reservations`, `material_budget_reservations` |
| Payroll | `payroll_accruals`, `journal_entries`, `journal_lines` |
| Utang vendor | `purchase_orders`, `goods_receipts`, `vendor_bills`, `material_consumptions`, `vendor_debit_notes` |
| Piutang | `invoices`, `invoice_items`, `customer_advances`, `credit_notes`, `payments` |
| Pembayaran dan Close | `payment_approvals`, `period_closes` |
| Integrasi | `callback_attempts`, `audit_logs` |

### K-D · Subbab 2.1.3 Path Lama — SUDAH DIJALANKAN (Keuangan)

Ganti path berikut di seluruh tab Keuangan:

| Ganti | Menjadi | Jumlah |
|---|---|---|
| `/v1/anggaran/cek-rekrutmen` | `/v1/budget-reservations` | 2 |
| `/v1/payroll/disbursement` | `/v1/payroll-accruals` | 2 |
| `/v1/credit-check` | `/v1/credit-checks` | 2 |
| `/v1/payroll/status/{batch_code}` | `/v1/payroll-accruals/{run_id}` | 2 |
| `/v1/finance/vendor-bill-status` | `/api/v1/external/vendor-bills/{bill_no}/status` | 1 |

Setelah replace, periksa Tabel 2.3 dan 2.4 karena metode dan pemanggil berada di kolom terpisah.

### K-E · Subbab 2.2.1 Persetujuan Anggaran — MANUAL

**SISIPKAN** setelah paragraf permintaan tenaga kerja:

> Selain `BudgetReservation` dari HRM, Keuangan menerima `MaterialBudgetReservation` dari SCM saat purchase order dibuat. Reservasi bahan memakai key `material-budget:{po_code}`, dengan batas otomatis Rp 250.000.000 per PO. Reservasi gaji dilepas saat `PayrollAccrual` diposting; reservasi bahan dilepas saat vendor bill diposting. Setiap reservasi dilepas tepat satu kali.

### K-F · Subbab 2.3.1 dan 2.3.3 Pembayaran Payroll — MANUAL

**GANTI** “rekap payroll” dan “status pembayaran” dengan istilah kontrak:

> HRM mengirim `PayrollAccrual` ke `POST /v1/payroll-accruals` setelah gaji dihitung. `run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama untuk satu batch payroll; accrual memakai key `payroll-accrual:{payroll_run_id}:{period}`. Keuangan memposting jurnal accrual `Dr Beban Gaji / Cr Utang Gaji`, mencatat status `POSTED`, lalu membayar dengan maker–checker (persetujuan memakai key `payment-approve:{payment_id}`). Setelah pembayaran, Keuangan memanggil `POST /api/v1/external/payroll/{batch_code}/payment-callback` dengan `PaymentStatus`. Status `PAID` membuat slip gaji dapat dicetak; `FAILED` dibaca dari data pembayaran dan tidak mengubah status `POSTED`. Nominal di atas Rp 100.000.000 memerlukan finance manager.

### K-G · Subbab 2.4.1 Pengecekan Limit Kredit — MANUAL

**GANTI** paragraf pengecekan dengan:

> CRM menyimpan `credit_limit_minor` dan mengirim nilai sales order, termin, serta `customer_id` ke `POST /v1/credit-checks`. Keuangan menghitung `exposure = invoice belum lunas + nilai sales order baru` dan mengembalikan `APPROVED` atau `REJECTED` beserta `remaining_limit_minor`. Cek dilakukan saat konfirmasi sales order dan diulang sebelum invoice diterbitkan. Bila exposure berubah dan melewati limit, invoice ditahan `422 CREDIT_LIMIT_EXCEEDED`.

### K-H · Subbab 2.4.2 Penerbitan Invoice — MANUAL

**GANTI** paragraf penerbitan invoice dengan:

> Penagihan dimulai saat SCM mengubah status sales order menjadi `SHIPPED`. CRM memanggil `POST /v1/invoices` dengan data pesanan, pelanggan, dan termin. Keuangan menerbitkan invoice dengan PPN 11%, jatuh tempo tanggal invoice + termin (default 30 hari), dan memotong `CustomerAdvance` yang sudah diterima. Satu sales order hanya boleh memiliki satu invoice. Keuangan mengembalikan `invoice_id` yang disimpan CRM. Sebelum invoice terbit, cek kredit diulang.

### K-I · Subbab 2.4.3 Pencatatan Pembayaran — MANUAL

**GANTI** paragraf pembayaran dengan:

> Staf Keuangan mencatat pembayaran customer terhadap invoice dengan key `payment:{reference_type}:{reference_id}`; persetujuan maker–checker memakai key `payment-approve:{payment_id}`. Pembayaran sebagian dialokasikan ke invoice paling tua yang jatuh tempo dan mengubah status internal menjadi `PARTIALLY_PAID`. Status boundary untuk callback adalah `PARTIAL`, bukan `PARTIALLY_PAID`. Ketika sisa tagihan nol, status internal menjadi `PAID`, Keuangan mengirim `PaymentStatus` bernilai `PAID` ke CRM, dan mengubah status sales order menjadi `COMPLETED` melalui `PATCH /sales-orders/{id}/status`. Nilai `FAILED` dibaca dari data pembayaran, bukan status entitas. Setiap pembayaran membentuk jurnal penerimaan kas. Pembayaran memakai maker–checker; nominal di atas Rp 100.000.000 memerlukan finance manager.

### K-J · Subbab 2.6 Pertukaran Data dengan SCM — MANUAL

**GANTI** seluruh subbab dengan:

> Pertukaran data dengan SCM mencakup lima proses. Pertama, SCM mengirim purchase order melalui `POST /v1/purchase-orders` dan `MaterialBudgetReservation` melalui `POST /v1/material-budget-reservations`. Kedua, SCM mengirim goods receipt beserta `lot_no` dan `ownership` melalui `POST /v1/goods-receipts`. Ketiga, SCM mengirim vendor bill melalui `POST /v1/vendor-bills`; Keuangan melakukan three-way match eksak pada kuantitas dan harga, menolak selisih `422`, mengakui utang, dan melepas reservasi bahan. Keempat, untuk konsinyasi, goods receipt mencatat `ownership=SUPPLIER` tanpa utang; saat produksi menarik barang, SCM mengirim `POST /v1/material-consumptions` dan di titik itu utang, HPP, serta pelepasan anggaran terbentuk. Kelima, SCM mengirim biaya produksi per order melalui `POST /v1/production-costs`; HPP pembelian biasa dicatat saat invoice customer diterbitkan. Lot cacat dari supplier memicu `VendorDebitNote` yang dikirim ke SCM.

### K-K · Subbab Baru 2.7 DP, Credit Note, dan Period Close — MANUAL

**SISIPKAN** sebelum Bab III:

> **2.7 DP, Credit Note, dan Period Close**
>
> DP diterima melalui `POST /v1/customer-advances` dengan key `customer-advance:{sales_order_id}` dan dicatat sebagai liabilitas `CustomerAdvance`. Saat invoice, DP dipotong dari piutang. Komplain kualitas dengan keputusan `POTONGAN_HARGA` memicu `CreditNote` melalui `POST /v1/credit-notes` dengan key `credit-note:{complaint_id}`; tidak ada refund tunai. Bila lot cacat berasal dari supplier, Keuangan menerbitkan `VendorDebitNote` dan mengirimkannya ke SCM melalui `POST /api/v1/external/vendor-debit-notes/{debit_note_no}`. Payload callback memuat `lot_no`, `supplier_code`, `amount_minor`, dan `currency`, dengan `amount_minor` integer dan `currency: "IDR"`. Callback memakai idempotency key `vendor-debit-note:{complaint_id}`; pengiriman ulang memakai key asli. Buku periode ditutup tanggal 5 bulan berikutnya melalui `POST /v1/periods/{period}/close` tanpa Idempotency-Key; mutasi setelah close ditolak `422 PERIOD_CLOSED` sampai dibuka dengan persetujuan tertulis. Laporan laba rugi, neraca, aging, dan sisa anggaran tersedia melalui `/v1/reports/*`.

### K-L · Gambar

Ganti gambar berikut dengan file di `proposal-divisi/diagram/`:

| Gambar di Google Doc | File pengganti |
|---|---|
| Gambar 2.1.1 Arsitektur Sistem Keuangan | `gambar-2-1-1-arsitektur.png` |
| Gambar 2.1.2 Rancangan Relasi Tabel | `gambar-2-1-2-erd.png` |
| Gambar 2.2.1 Alur Persetujuan Anggaran | `gambar-2-2-1-persetujuan-anggaran.png` |
| Gambar 2.2.2 Riwayat Permintaan Anggaran | `gambar-2-2-2-riwayat-anggaran.png` |
| Gambar 2.3.1 Alur Pembayaran Payroll | `gambar-2-3-1-pembayaran-payroll.png` |
| Gambar 2.3.2 Daftar Tagihan Payroll | `gambar-2-3-2-daftar-tagihan-payroll.png` |
| Gambar 2.3.3 Status Pembayaran Batch | `gambar-2-3-3-status-pembayaran-payroll.png` |
| Gambar 2.4.1 Pengecekan Limit Kredit | `gambar-2-4-1-limit-kredit.png` |
| Gambar 2.4.2 Daftar Invoice Pelanggan | `gambar-2-4-2-invoice-pelunasan.png` |
| Gambar 2.4.3 Pencatatan Pembayaran Invoice | `gambar-2-4-3-pencatatan-pembayaran.png` |
| Gambar 2.5.1 Kredensial API Mitra | `gambar-2-5-1-kredensial-audit-log.png` |
| Gambar 2.5.2 Audit Log Pertukaran Data | `gambar-2-5-2-audit-log.png` |

Gambar tambahan opsional, sisipkan sebagai 2.6.x:

| File | Isi |
|---|---|
| `gambar-2-6-1-swimlane-end-to-end.png` | Swimlane lead sampai pembayaran |
| `gambar-2-6-2-peta-api.png` | Peta endpoint Keuangan |
| `gambar-2-6-3-dp-credit-note.png` | DP dan credit note |
| `gambar-2-6-4-anggaran-konsinyasi.png` | Anggaran bahan dan konsinyasi |
| `gambar-2-6-5-status-close.png` | Status boundary, maker–checker, period close |

### K-M · Daftar 19 Key Idempotensi — MANUAL (2026-11-24)

**SISIPKAN** di Subbab 2.5 sebagai daftar siap paste:

> 1. Reservasi gaji — `budget-reservation:{manpower_request_id}`
> 2. Reservasi bahan — `material-budget:{po_code}`
> 3. Credit check — `credit-check:{sales_order_id}`
> 4. Customer advance (DP) — `customer-advance:{sales_order_id}`
> 5. Invoice — `invoice:{sales_order_id}`
> 6. Credit note — `credit-note:{complaint_id}`
> 7. Vendor debit note — `vendor-debit-note:{complaint_id}`
> 8. Purchase order — `purchase-order:{po_code}`
> 9. Goods receipt — `goods-receipt:{gr_code}`
> 10. Vendor bill — `vendor-bill:{supplier_invoice_no}`
> 11. Material consumption — `material-consumption:{consumption_id}`
> 12. Production cost — `production-cost:{order_code}`
> 13. Payroll accrual — `payroll-accrual:{payroll_run_id}:{period}`
> 14. Pembayaran — `payment:{reference_type}:{reference_id}`
> 15. Persetujuan pembayaran — `payment-approve:{payment_id}`
> 16. Penutupan periode — (tanpa key)
> 17. Permintaan tenaga kerja — `manpower-request:{request_code}`
> 18. Production request — `production-request:{sales_order_id}`
> 19. Quality complaint — `quality-complaint:{complaint_id}`

> Callback Keuangan ke HRM, CRM, dan SCM memakai key asli peristiwa yang sama, bukan key baru. `PATCH /sales-orders/{id}/status` tidak menetapkan key tersendiri. Key sama dengan payload sama menghasilkan response lama; payload beda ditolak `409`.

---

## Tab SCM

### SCM-A · Subbab 1.3 Ruang Lingkup — OTOMATIS

| Ganti | Menjadi | Jumlah |
|---|---|---|
| `Dokumen proposal SCM belum tersedia` | `Dokumen proposal SCM sebelumnya belum memuat gambaran makro alur data` | 1 |
| `Proposal tidak mencakup path endpoint konkret` | `Path dan field mengikuti API-CONTRACT.md dan SINKRONISASI-4-DIVISI.md` | 1 |

### SCM-B · Tabel 2.2 Modul — MANUAL

Ganti seluruh tabel dengan:

| Modul | Fitur Utama |
|---|---|
| Purchase Order | Pencatatan pesanan pembelian dan `MaterialBudgetReservation` |
| Goods Receipt dan Stok | Penerimaan barang, lot, kepemilikan stok, harga bahan |
| Biaya Produksi | Biaya produksi per order untuk HPP |
| Konsinyasi | Stok milik supplier dan `MaterialConsumption` sebagai titik utang |
| Manpower dan Lembur | Permintaan tenaga kerja dan data lembur ke HRM |
| Integration Hub | Pertukaran data dengan Keuangan dan HRM, pencatatan transaksi |

### SCM-C · Subbab 2.3 Alur Proses Bisnis — MANUAL

Ganti bagian A–E dengan:

> **A. Purchase Order dan Anggaran Bahan**
>
> SCM membuat purchase order untuk mencatat kebutuhan bahan baku. Saat PO dibuat, SCM mengirim `POST /v1/purchase-orders` dengan key `purchase-order:{po_code}` dan `POST /v1/material-budget-reservations` dengan key `material-budget:{po_code}`. Batas otomatis reservasi Rp 250.000.000 per PO; reservasi yang melebihi sisa anggaran ditolak `422 BUDGET_INSUFFICIENT` tanpa reservasi sebagian.
>
> **B. Goods Receipt, Lot, dan Pencocokan**
>
> SCM mencatat goods receipt bersama harga bahan, `lot_no`, dan kepemilikan stok, lalu mengirim `POST /v1/goods-receipts` dengan key `goods-receipt:{gr_code}`. Keuangan melakukan three-way match eksak pada kuantitas dan harga; kuantitas ditagih harus sama dengan kuantitas diterima dan tidak melebihi kuantitas pesanan. Selisih ditolak `422`, tanpa penerimaan sebagian.
>
> **C. Vendor Bill, Utang, dan HPP**
>
> SCM mengirim vendor bill melalui `POST /v1/vendor-bills` dengan key `vendor-bill:{supplier_invoice_no}`. Utang diakui saat bill lolos match; `MaterialBudgetReservation` dilepas pada titik itu. Invoice vendor dibayar penuh dan status pelunasan dikirim balik. HPP pembelian biasa dicatat saat invoice customer diterbitkan.
>
> **D. Konsinyasi dan MaterialConsumption**
>
> Goods receipt konsinyasi mencatat `ownership=SUPPLIER`, tanpa utang dan tanpa pelepasan anggaran. Saat produksi menarik barang, SCM mengirim `POST /v1/material-consumptions` dengan key `material-consumption:{consumption_id}`. Di titik itu utang, HPP, dan pelepasan anggaran terbentuk. `lot_no` menghubungkan GR, produksi, invoice, dan klaim garansi. Lot cacat memicu `VendorDebitNote` dari Keuangan.
>
> **E. Permintaan Tenaga Kerja dan K3**
>
> SCM meminta operator tambahan ke HRM dan mengirim data lembur. Data operator aktif dan sertifikasi K3 dipakai untuk penugasan; operator dengan sertifikat kedaluwarsa diblokir.

### SCM-D · Tabel 3.2 Basis Data — MANUAL

Ganti seluruh tabel dengan:

| Kelompok Data | Tabel |
|---|---|
| Purchase Order | `purchase_orders`, `purchase_order_items` |
| Goods Receipt dan Stok | `goods_receipts`, `goods_receipt_items`, `stock_lots`, `material_prices` |
| Anggaran dan Konsumsi | `material_budget_reservations`, `material_consumptions` |
| Biaya dan Klaim | `production_costs`, `vendor_debit_notes` |
| Manpower | `manpower_requests`, `overtime_logs` |
| Integrasi | `integration_logs` |

### SCM-E · Subbab 3.3 Integrasi — MANUAL

Ganti tabel dan urutan dengan:

| Sistem Mitra | Data yang Dipertukarkan |
|---|---|
| Keuangan | PO, GR + lot, vendor bill, material consumption, production cost, material budget reservation |
| HRM | Permintaan tenaga kerja, data lembur, data operator aktif, sertifikasi K3 |
| Keuangan sebagai pengirim | Status vendor bill, `PaymentStatus`, sisa anggaran, `VendorDebitNote` |

Urutan pertukaran:

> 1. SCM membuat purchase order dan mengirim `MaterialBudgetReservation`.
> 2. SCM mencatat goods receipt beserta lot dan mengirimnya ke Keuangan.
> 3. SCM mengirim vendor bill; Keuangan mencocokkan dan melepas reservasi bahan.
> 4. Untuk konsinyasi, SCM mengirim material consumption sebagai titik utang dan HPP.
> 5. SCM mengirim biaya produksi per order melalui `POST /v1/production-costs` dengan key `production-cost:{order_code}`; HPP pembelian biasa dicatat saat invoice customer.
> 6. Keuangan mengirim status pelunasan, `PaymentStatus`, sisa anggaran, dan `VendorDebitNote` melalui `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` dengan key `vendor-debit-note:{complaint_id}`.
> 7. SCM meminta operator ke HRM dan mengirim data lembur; K3 memblokir operator kedaluwarsa.

### SCM-F · Gambar

Tidak ada gambar pengganti siap pakai. Bila ingin diperbarui, tambahkan kotak `MaterialBudgetReservation` pada alur PO, `lot_no` pada GR, dan `MaterialConsumption` pada alur konsinyasi.

---

## Ringkasan find-and-replace yang sudah diuji

Semua baris di bawah sudah dihitung dengan `findAndReplaceInDoc` mode `dryRun`. Untuk tab Keuangan, baris-baris itu **sudah dijalankan** dan dicatat di `PATCH-KEUANGAN.md`. Untuk tab lain, jalankan sebelum paste manual; setelah paste, jumlah kecocokan berubah karena teks baru sudah memakai path final. Item 2026-11-24 belum dihitung dengan `dryRun` dan tercantum terpisah di bawah.

| Tab | Ganti | Menjadi | Jumlah |
|---|---|---|---|
| CRM | `/credit-check` | `/v1/credit-checks` | 1 |
| CRM | `/invoices` | `/v1/invoices` | 3 |
| Keuangan | `/v1/anggaran/cek-rekrutmen` | `/v1/budget-reservations` | 2 |
| Keuangan | `/v1/payroll/disbursement` | `/v1/payroll-accruals` | 2 |
| Keuangan | `/v1/credit-check` | `/v1/credit-checks` | 2 |
| Keuangan | `/v1/payroll/status/{batch_code}` | `/v1/payroll-accruals/{run_id}` | 2 |
| Keuangan | `/v1/finance/vendor-bill-status` | `/api/v1/external/vendor-bills/{bill_no}/status` | 1 |
| SCM | `Dokumen proposal SCM belum tersedia` | `Dokumen proposal SCM sebelumnya belum memuat gambaran makro alur data` | 1 |
| SCM | `Proposal tidak mencakup path endpoint konkret` | `Path dan field mengikuti API-CONTRACT.md dan SINKRONISASI-4-DIVISI.md` | 1 |

Replace `/invoices` hanya di tab CRM. Tiga kemunculan di tab itu adalah satu sel tabel dan dua paragraf yang semuanya memang harus menjadi `/v1/invoices`. Jangan jalankan replace ini di tab Keuangan karena di sana ada `/api/v1/external/invoices/{invoice_no}/payment-callback` yang tidak boleh berubah.

### Item 2026-11-24 (belum dihitung dengan `dryRun`)

Jalankan `findAndReplaceInDoc` mode `dryRun` sebelum menerapkan baris-baris ini; jangan anggap sudah terhitung seperti tabel di atas.

| Tab | Bagian | Ganti | Menjadi |
|---|---|---|---|
| CRM | Kalimat usulan endpoint (C13) | `Nama endpoint pada Tabel 2.2 masih bersifat usulan awal` | Path Keuangan sudah final; `POST /v1/scm/production-requests`, `POST /v1/scm/quality-complaints`, `PATCH /v1/crm/complaints/{id}/status`, `/v1/scm/products`, dan `GET /v1/operasional/lembur` juga final; path CRM lain tetap usulan |
| Keuangan | Tabel 2.4 | empat baris callback | lima baris callback; baris kelima `SCM / POST / /api/v1/external/vendor-debit-notes/{debit_note_no} / Kirim VendorDebitNote hasil komplain kualitas` |
| Keuangan | Subbab 2.4.3 | `mengubah status menjadi PARTIALLY_PAID` | `mengubah status internal menjadi PARTIALLY_PAID`; callback memakai `PARTIAL`; `FAILED` dibaca dari data pembayaran |
| Keuangan | Subbab 2.7 | `VendorDebitNote` tanpa path callback | callback, payload `lot_no`/`supplier_code`/`amount_minor`/`currency`, dan key `vendor-debit-note:{complaint_id}` |
| HRM | Subbab 2.5.2 | paragraf payroll tanpa penjelas id | tambah kesetaraan `run_id`/`payroll_run_id`/`batch_code` |
| Keuangan | Subbab 2.5 | tidak ada daftar key | sisipkan daftar 19 key idempotensi (K-M) |

---

## Setelah patch

1. Periksa nomor halaman dan daftar isi: klik kanan daftar isi → Update Field → Update entire table.
2. Pastikan tidak ada `POST /credit-check`, `POST /invoices`, `/v1/payroll/disbursement`, `/v1/anggaran/cek-rekrutmen`, atau `vendor-bill-status` yang tersisa.
3. Cocokkan path di tab Keuangan dengan `API-CONTRACT.md`.
4. Cocokkan istilah `CustomerAdvance`, `CreditNote`, `VendorDebitNote`, `MaterialConsumption`, `PeriodClose`, `PaymentStatus`, dan `OrderStatus` dengan `HASIL-DISKUSI-FINAL.md` bagian 5.

### Checklist 2026-11-24 (belum diterapkan ke Google Doc)

- [ ] C13: kalimat "endpoint masih usulan" diganti dengan teks yang mengecualikan `POST /v1/scm/production-requests`, `POST /v1/scm/quality-complaints`, `PATCH /v1/crm/complaints/{id}/status`, `/v1/scm/products`, dan `GET /v1/operasional/lembur` (CRM).
- [ ] K-B: baris kelima callback VDN `SCM | POST | /api/v1/external/vendor-debit-notes/{debit_note_no} | Kirim VendorDebitNote hasil komplain kualitas` (Keuangan).
- [ ] K-I: status internal `PARTIALLY_PAID` dipisahkan dari nilai boundary `PARTIAL`; `FAILED` dibaca dari data pembayaran (Keuangan).
- [ ] Subbab 2.7: callback VDN memuat path, payload `lot_no`/`supplier_code`/`amount_minor`/`currency`, dan key `vendor-debit-note:{complaint_id}` (Keuangan).
- [ ] HRM-C dan K-F: kesetaraan `run_id`/`payroll_run_id`/`batch_code` tercantum pada paragraf payroll.
- [ ] K-M: daftar 19 key idempotensi disisipkan; key `payment:{reference_type}:{reference_id}`, `payment-approve:{payment_id}`, `manpower-request:{request_code}`, `production-request:{sales_order_id}`, dan `quality-complaint:{complaint_id}` ikut lengkap; penutupan periode tanpa key.
- [ ] Ringkasan find-and-replace 2026-11-24 dihitung dengan `dryRun` bila find-and-replace dijalankan.
