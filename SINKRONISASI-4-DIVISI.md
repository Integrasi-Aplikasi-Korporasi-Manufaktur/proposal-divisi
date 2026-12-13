# Sinkronisasi Proposal 4 Divisi

**PT Panata Jaya Mandiri — Integrasi Aplikasi Korporasi**

Status: hasil pemeriksaan 2026-11-22, diselaraskan 2026-12-09 (D16 pembatalan SO tahap lanjut, D17 komponen reservasi bahan, D18 gerbang approval manual 202 + key status SO per transisi). Sumber keputusan: `HASIL-DISKUSI-FINAL.md` dan `API-CONTRACT.md`. Sumber pembanding: Google Doc `1XNfHdPGx2OlD9iPZig0VLUuSHLe4BNqeEQFPQL01Mpw` dan `Proposal UAS IAK_Kelompok 7.pdf`.

Dokumen ini menjawab satu pertanyaan: **bagian mana dari empat proposal yang sudah ada yang belum sama dengan keputusan final, dan teks apa yang harus dipakai sebagai gantinya.** Semua alur adalah asumsi simulasi praktikum.

---

## 0. Hasil pemeriksaan

Google Doc tersebut memuat **empat proposal utuh**, bukan satu proposal:

| Urutan | Modul | Kelompok | Bukti |
|---|---|---|---|
| 1 | CRM | Kelompok 7 | Halaman judul "Modul Customer Relationship Management", anggota 164231010/026/044/057 |
| 2 | HRM | Kelompok 12 | Halaman judul "Modul Human Resource Management (HRM)", anggota 164231034/070/241077/241080 |
| 3 | Keuangan | Kelompok 2 | Halaman judul "Modul Keuangan", anggota 164231062/094/241079/241108 |
| 4 | SCM | Kelompok 8 | Halaman judul "RANCANG BANGUN SISTEM SUPPLY CHAIN MANAGEMENT (SCM)" |

`Proposal UAS IAK_Kelompok 7.pdf` adalah **bagian CRM saja** dari dokumen itu. Isinya sama dengan bagian CRM pada Google Doc, sampai ke tabel endpoint dan daftar pustaka. PDF tersebut tidak memuat HRM, Keuangan, atau SCM.

`proposal-divisi/` lebih baru daripada Google Doc: ia memuat keputusan 19–20 November yang belum ada di Google Doc (DP, credit note, period close, konsumsi konsinyasi, `PaymentStatus`, idempotency, laporan). Karena itu arah sinkronisasi adalah **proposal-divisi → Google Doc**, bukan sebaliknya.

Patch copy-paste siap tempel ada di `PATCH-GOOGLE-DOCS.md` (teks) dan `PATCH-GOOGLE-DOCS.docx` (tabel dan format). Untuk fokus Keuangan, gunakan `PATCH-KEUANGAN.md` / `.docx`; lima penggantian path otomatis sudah dijalankan ke tab Keuangan pada 2026-11-22. Google Drive MCP aktif di `.omp/mcp.json` project `Keuangan-Manufaktur`.

Temuan per divisi:

| Divisi | Status di Google Doc | Yang belum masuk |
|---|---|---|
| CRM | Enam fitur lengkap, pemicu invoice sudah `Dikirim` | `credit_limit_minor`, cek kredit dua kali, DP, credit note, lot komplain, `PaymentStatus`, idempotency, path `/v1` |
| HRM | Lima modul lengkap, alur rekrutmen–payroll jelas | `BudgetReservation`, `PayrollAccrual`, status `POSTED`/`PAID`, cost center sebagai milik HRM, idempotency |
| Keuangan | Enam modul, invoice saat `Dikirim` sudah benar | DP, credit note, vendor debit note, period close, maker–checker, laporan, konsinyasi, path final |
| SCM | Alur PO–GR–vendor bill sudah benar | `MaterialBudgetReservation`, `MaterialConsumption`, konsinyasi, lot, vendor debit note, batas anggaran |

---

## 1. Kontrak kanonik yang berlaku untuk empat divisi

### 1.1 Transport dan bentuk data

| Aturan | Nilai |
|---|---|
| Protokol | REST, JSON, UTF-8 |
| Prefix | `/v1` pada permukaan yang dilayani Keuangan. Path milik mitra mengikuti kontrak mitra dan dicantumkan eksplisit di bagian 2 |
| Auth | `POST /oauth/token` menukar client ID/secret demo menjadi `Authorization: Bearer <token>` |
| Header | `X-Request-ID` diteruskan ke modul tujuan dan dicatat di audit log |
| Waktu | ISO-8601 UTC |
| Uang | `amount_minor` integer rupiah + `currency: "IDR"`. Tidak ada float |
| PPN | 11% |
| Termin | default 30 hari bila sales order tidak mengirim termin |
| Error | `{"error": {"code": "...", "message": "...", "request_id": "..."}}` |
| Kode | `400` payload, `401`/`403` auth, `404` tidak ada, `409` konflik idempotensi, `422` aturan bisnis |

### 1.2 Status boundary

| Objek | Enum boundary | Pemilik transisi |
|---|---|---|
| Sales order | `DRAFT → CONFIRMED → IN_PRODUCTION → READY_TO_SHIP → SHIPPED → COMPLETED`; `CANCELLED` terminal | CRM (`DRAFT`, `CONFIRMED`, `CANCELLED`), SCM (`IN_PRODUCTION`, `READY_TO_SHIP`, `SHIPPED`), Keuangan (`COMPLETED`); `CANCELLED` tidak pernah dikirim sebagai callback |
| Invoice | `UNPAID → PARTIAL → PAID` | Keuangan |
| Payroll | `UNPAID → PAID` / `FAILED` | HRM di awal, Keuangan saat bayar |
| Vendor bill | `UNPAID → PAID` | Keuangan |
| Komplain | `BARU → DIPROSES → PENGGANTIAN_DIKIRIM → SELESAI` | CRM membuka, SCM menutup |

`OVERDUE` dan `FAILED` tidak disimpan sebagai status entitas. `OVERDUE` dihitung saat dibaca; `FAILED` dibaca dari data pembayaran.

`run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama untuk satu batch payroll; path tidak diubah (`GET /v1/payroll-accruals/{run_id}` dan callback `/api/v1/external/payroll/{batch_code}/payment-callback`).

Nilai `PaymentStatus` pada callback wajib memakai enum boundary: invoice `ISSUED`/`PARTIALLY_PAID`/`PAID` → `UNPAID`/`PARTIAL`/`PAID`; payroll `DRAFT`/`SENT_TO_FINANCE`/`POSTED`/`PAID` → `UNPAID`/`PAID`/`FAILED`; vendor bill `MATCHED`/`UNPAID`/`PAID` → `UNPAID`/`PAID`. `FAILED` dibaca dari data pembayaran, bukan status entitas; callback menulis `PARTIAL`, bukan `PARTIALLY_PAID`.

### 1.3 Idempotency key

| Peristiwa | Key |
|---|---|
| Reservasi gaji | `budget-reservation:{manpower_request_id}` |
| Reservasi bahan | `material-budget:{po_code}` |
| Credit check | `credit-check:{sales_order_id}` |
| DP | `customer-advance:{sales_order_id}` |
| Invoice | `invoice:{sales_order_id}` |
| Credit note | `credit-note:{complaint_id}` |
| Vendor debit note | `vendor-debit-note:{complaint_id}` |
| Purchase order | `purchase-order:{po_code}` |
| Goods receipt | `goods-receipt:{gr_code}` |
| Vendor bill | `vendor-bill:{supplier_invoice_no}` |
| Material consumption | `material-consumption:{consumption_id}` |
| Production cost | `production-cost:{order_code}` |
| Payroll accrual | `payroll-accrual:{payroll_run_id}:{period}` |
| Pembayaran | `payment:{reference_type}:{reference_id}:{seq}` |
| Persetujuan pembayaran | `payment-approve:{payment_id}` |
| Status sales order | `sales-order-status:{sales_order_id}:{STATUS}` (`STATUS` = status boundary yang dikirim: `MATERIAL_READY`/`PRODUCED`/`SHIPPED`/`COMPLETED`; key sama hanya untuk retry transisi yang sama) |
| Callback keputusan approval manual | `approval:{approval_id}:{status}` |
| Period close | — (tanpa key) |
| Permintaan tenaga kerja | `manpower-request:{request_code}` |
| Production request | `production-request:{sales_order_id}` |
| Quality complaint | `quality-complaint:{complaint_id}` |
| Callback | key asli peristiwa, bukan key baru |

Aturan: key sama + payload sama → response lama; key sama + payload beda → `409`. Callback gagal diulang dengan key asli.

---

## 2. Peta endpoint lintas divisi

### 2.1 Dilayani Keuangan (final)

| Method | Path | Pemanggil | Fungsi |
|---|---|---|---|
| POST | `/oauth/token` | semua mitra | Tukar kredensial demo menjadi token |
| POST | `/v1/budget-reservations` | HRM | Reservasi komitmen gaji per cost center dan periode |
| POST | `/v1/material-budget-reservations` | SCM | Reservasi anggaran bahan saat PO dibuat; SCM aktual tidak memanggil endpoint ini terpisah — reservasi terjadi lewat `POST /v1/purchase-orders` |
| POST | `/v1/credit-checks` | CRM | Hitung exposure terhadap limit |
| POST | `/v1/customer-advances` | CRM | Catat DP sebagai liabilitas |
| POST | `/v1/invoices` | CRM | Terbitkan invoice saat `SHIPPED` |
| POST | `/v1/credit-notes` | CRM | Potong piutang dari komplain kualitas |
| POST | `/v1/purchase-orders` | SCM | Kirim PO untuk three-way match |
| POST | `/v1/goods-receipts` | SCM | Kirim GR, harga, lot, kepemilikan |
| POST | `/v1/vendor-bills` | SCM | Ajukan tagihan supplier |
| POST | `/v1/material-consumptions` | SCM (konsinyasi) | Titik utang dan HPP konsinyasi; tidak dipakai SCM aktual (pembelian putus, `ownership: BUYER`) |
| POST | `/v1/production-costs` | SCM | Biaya produksi per order |
| POST | `/v1/payroll-accruals` | HRM | Posting beban gaji dan utang gaji |
| GET | `/v1/payroll-accruals/{run_id}` | HRM | Cek status accrual |
| GET | `/v1/budgets/{cost_center}/remaining` | HRM, SCM | Sisa anggaran; SCM memanggilnya sebelum `POST /v1/purchase-orders`, keputusan akhir tetap dari respons PO |
| POST | `/v1/payments` | internal (maker) | Buat pembayaran |
| POST | `/v1/payments/{id}/approve` | internal (checker) | Setujui pembayaran |
| POST | `/v1/periods/{period}/close` | internal | Tutup buku periode |
| GET | `/v1/reports/profit-loss` | internal | Laba rugi |
| GET | `/v1/reports/balance-sheet` | internal | Neraca |
| GET | `/v1/reports/aging` | CRM | Aging per customer per bucket |
| GET | `/v1/reports/budget` | SCM | Sisa anggaran per cost center; akses hanya client `fin-demo` dan `scm-kel8` |

### 2.2 Dipanggil Keuangan ke mitra (final)

| Mitra | Method | Path | Fungsi |
|---|---|---|---|
| HRM | POST | `/api/v1/external/payroll/{batch_code}/payment-callback` | Kirim `PaymentStatus` payroll |
| CRM | PATCH | `/sales-orders/{id}/status` | Ubah status menjadi `COMPLETED` saat invoice lunas |
| CRM | POST | `/api/v1/external/invoices/{invoice_no}/payment-callback` | Kirim `PaymentStatus` invoice |
| SCM | POST | `/api/v1/external/vendor-bills/{bill_no}/status` | Kirim status pelunasan tagihan |
| SCM | POST | `/api/v1/external/vendor-debit-notes/{debit_note_no}` | Kirim VendorDebitNote |

`PATCH /sales-orders/{id}/status` tanpa `/v1` adalah path kanonik milik CRM yang sudah dikunci di tiga dokumen (proposal CRM, `HASIL-DISKUSI-FINAL`, `API-CONTRACT`) dan di diagram. Alias `/v1/sales-orders/{id}/status`, `/v1/crm/orders/{id}/status`, dan `/v1/crm/complaints/{id}/status` didokumentasikan di §2.2a; SCM memakai alias `/v1/crm/...`. Path CRM→SCM memakai prefix `/v1/scm`.

### 2.2a Path mitra yang final

| Pemilik | Method | Path | Pemanggil | Fungsi |
|---|---|---|---|---|
| SCM | GET | `/v1/scm/products`, `/v1/scm/products/{id}` | CRM | Produk, harga, stok produk jadi |
| SCM | POST | `/v1/scm/production-requests` | CRM | Permintaan produksi per sales order; payload `{order_id, requested_date, items: [{product_id, quantity}]}` |
| SCM | GET | `/v1/scm/production-requests/{id}` | CRM | Baca status produksi (`MATERIAL_SHORTAGE`/`MATERIAL_READY`/`PRODUCED`/`SHIPPED`) |
| SCM | POST | `/v1/scm/quality-complaints` | CRM | Komplain kualitas beserta `lot_no`; payload `{complaint_id, order_id, lot_no, description, priority}` |
| SCM | GET | `/v1/scm/quality-complaints/{id}` | CRM | Baca status penanganan komplain (`RECEIVED`/`INVESTIGATING`/`RESOLVED`) |
| SCM | POST | `/oauth/token` | HRM | Token Bearer HRM (`hrm_kel12`) untuk membaca lembur |
| SCM | GET | `/v1/operasional/lembur?periode=YYYY-MM` | HRM | Rekap lembur per karyawan `{periode, items: [{periode, kode_karyawan, total_jam_lembur, catatan}]}`; hanya partner HRM |
| CRM | PATCH | `/v1/crm/complaints/{id}/status` | SCM | Callback status komplain kualitas dari SCM (`{status, note, decision}`) |
| CRM | PATCH | `/sales-orders/{id}/status` | SCM, Keuangan | Ubah status pesanan; alias `/v1/sales-orders/{id}/status` dan `/v1/crm/orders/{id}/status` (SCM memakai alias `/v1/crm/orders/{id}/status`) |
| CRM | GET | `/v1/sales/komisi?periode=YYYY-MM` | HRM | Komisi sales untuk payroll |
| HRM | GET | `/api/v1/external/employees` | CRM, SCM | Daftar karyawan; query `role`, `status`, `k3_valid` |
| HRM | GET | `/api/v1/external/employees/{employee_code}` | belum ada pemanggil | Profil karyawan dan status K3 |
| HRM | POST | `/api/v1/external/manpower-requests` | CRM, SCM | Ajukan permintaan tenaga kerja |
| HRM | GET | `/api/v1/external/manpower-requests` | CRM, SCM | Baca status permintaan |
| Keuangan | GET | `/v1/dashboard` | HRM | Ringkasan dashboard Keuangan (scope `dashboard:read`); permukaan ekstra lintas divisi |
| CRM, SCM, HRM | POST | `/api/v1/external/approvals/{id}` | Keuangan | Callback keputusan gerbang approval manual 202 (D18, `API-CONTRACT.md` §2.20); key `approval:{id}:{status}` |

Path SCM untuk CRM memakai prefix `/v1/scm`. SCM mengirim status pesanan lewat `PATCH /v1/crm/orders/{id}/status` (`{order_id, status[, shipped_qty, shipped_at, shipment_no]}`) dan status komplain lewat `PATCH /v1/crm/complaints/{id}/status`. SCM tidak menegakkan header `Idempotency-Key` pada `production-requests`/`quality-complaints` — dedupe berdasarkan `order_id`/`complaint_id` di body.

### 2.3 Dilayani CRM untuk mitra

| Pemilik | Method | Path | Pemanggil | Fungsi |
|---|---|---|---|---|
| CRM | GET | `/customers/{customer_ref}` | belum ada pemanggil | Data customer dan `credit_limit_minor`; wajib kunci modul (`401` tanpa kunci) |
| CRM | GET | `/sales-orders/{order_id}` | belum ada pemanggil | Detail sales order dan termin; wajib kunci modul (`401` tanpa kunci) |

Keduanya sudah diimplementasikan dan dilindungi `get_calling_module`, jadi berstatus final sebagai permukaan CRM. Keuangan belum memanggilnya: `POST /v1/credit-checks` menerima `credit_limit_minor` dari CRM, sehingga Keuangan tidak perlu membaca master customer. Path tanpa `/v1` sengaja dipertahankan karena kontrak mitra menuliskannya begitu; CRM juga melayani versi ber-prefix `/v1`. `PATCH /v1/manpower-requests/{request_code}/status` sudah dipindahkan ke §2.2a sebagai final karena sudah diterapkan dan dipakai uji kontrak.

---

## 3. Delta per divisi

### 3.1 CRM — Kelompok 7

Bagian yang berubah: Subbab 1.1, 2.1, 2.3, 2.5, 2.6, dan 3.1.

| No | Topik | Teks Google Doc | Teks pengganti |
|---|---|---|---|
| C1 | Cek kredit | `POST /credit-check` | `POST /v1/credit-checks`; payload `sales_order_id`, `customer_id`, `credit_limit_minor`, `order_amount_minor`; respons `APPROVED`/`REJECTED` + `remaining_limit_minor` |
| C2 | Pemicu invoice | `POST /invoices` saat `Dikirim` | `POST /v1/invoices` saat `SHIPPED`; satu invoice per sales order; CRM menyimpan `invoice_id` |
| C3 | Cek kredit kedua | tidak ada | Cek ulang sebelum invoice; bila exposure berubah → `422 CREDIT_LIMIT_EXCEEDED`, invoice ditahan |
| C4 | DP | tidak ada | Customer baru atau SO > Rp 50.000.000 wajib DP; `POST /v1/customer-advances` dengan key `customer-advance:{sales_order_id}`; DP dipotong saat invoice |
| C5 | Credit note | tidak ada | Keputusan SCM `POTONGAN_HARGA` → `POST /v1/credit-notes` dengan key `credit-note:{complaint_id}`; tidak ada refund tunai |
| C6 | Status pesanan | Draft/Confirmed/Diproduksi/Siap Kirim/Dikirim/Selesai | Tambahkan pemetaan ke `OrderStatus`: `DRAFT`, `CONFIRMED`, `IN_PRODUCTION`, `READY_TO_SHIP`, `SHIPPED`, `COMPLETED`; `COMPLETED` hanya oleh Keuangan |
| C7 | Callback pembayaran | "Keuangan memperbarui status pesanan menjadi Selesai" | Keuangan mengirim `PaymentStatus` ke `POST /api/v1/external/invoices/{invoice_no}/payment-callback` **dan** `PATCH /sales-orders/{id}/status` untuk `COMPLETED` |
| C8 | Komplain kualitas | kirim `complaint_id` + `order_id` | kirim juga `lot_no`; keputusan SCM `DITOLAK`/`PENGGANTIAN`/`POTONGAN_HARGA`; callback `PATCH /v1/crm/complaints/{id}/status` |
| C9 | Aging | disebut tanpa endpoint | `GET /v1/reports/aging`; bucket `0–30`, `31–60`, `61–90`, `>90` dari jatuh tempo |
| C10 | Idempotency | hanya `sync_status` | tambahkan header `Idempotency-Key` pada semua mutasi uang dan antrean retry dengan key asli |
| C11 | Database | 9 tabel, `invoice_id` sebagai referensi | tambahkan tabel referensi `credit_checks`, `customer_advances`, `credit_notes`; jangan menyimpan invoice/payment sebagai tabel CRM |
| C12 | Pembatalan SO | masih pertanyaan terbuka | Final dua tahap: `POST /v1/sales-orders/{id}/cancel`. Tahap aman (DRAFT/CONFIRMED, tanpa DP, belum ke SCM, tanpa invoice) → `CANCELLED`. Tahap lanjut (sudah ada DP, belum invoice) memanggil `POST /v1/customer-advance-refunds` lalu `CANCELLED`; refund gagal → `409 REFUND_REQUIRED`. Ber-invoice → `409 INVOICE_EXISTS`, koreksi lewat `POST /v1/credit-notes`; sudah dikirim ke SCM → `409 PRODUCTION_STARTED` |
| C13 | Kalimat "endpoint masih usulan" | "Nama endpoint pada Tabel 2.2 masih bersifat usulan awal" | Path Keuangan (`/v1/credit-checks`, `/v1/customer-advances`, `/v1/invoices`, `/v1/credit-notes`, `/v1/reports/aging`) sudah final; `/v1/scm/production-requests`, `/v1/scm/quality-complaints`, `/v1/crm/complaints/{id}/status`, `/v1/scm/products`, dan `/v1/operasional/lembur` sudah final dan diimplementasikan di §2.2a; endpoint HRM (`/api/v1/external/employees`, `/api/v1/external/manpower-requests`) juga sudah final dan terimplementasi |

Teks sisipan untuk Subbab 2.6:

> Modul CRM memakai `amount_minor` integer dan `currency: "IDR"`. Semua mutasi uang memakai `Idempotency-Key` deterministik. Cek kredit dilakukan dua kali: saat konfirmasi sales order dan sebelum invoice diterbitkan. DP wajib untuk customer baru atau nilai sales order di atas Rp 50.000.000, dicatat sebagai `CustomerAdvance`, dan dipotong saat invoice. Komplain kualitas membawa `lot_no`; keputusan `POTONGAN_HARGA` memicu `CreditNote`, bukan refund tunai.

### 3.2 HRM — Kelompok 12

Bagian yang berubah: Subbab 2.1.3, 2.4.1, 2.5.2, dan 3.3.

| No | Topik | Teks Google Doc | Teks pengganti |
|---|---|---|---|
| H1 | Anggaran rekrutmen | "cek anggaran ke Keuangan" | `POST /v1/budget-reservations` dengan key `budget-reservation:{manpower_request_id}`; status `APPROVED`/`PENDING_APPROVAL`/`REJECTED` |
| H2 | Payroll | `POST /v1/payroll/disbursement` | `POST /v1/payroll-accruals` dengan key `payroll-accrual:{payroll_run_id}:{period}`; cek status `GET /v1/payroll-accruals/{run_id}` |
| H3 | Status batch | `DRAFT → SENT_TO_FINANCE → PAID` | internal tetap; boundary `UNPAID → PAID`/`FAILED`; Keuangan mencatat `POSTED`/`PAID` |
| H4 | PaymentStatus | hanya "status pembayaran gaji" | callback `POST /api/v1/external/payroll/{batch_code}/payment-callback` membawa `PaymentStatus`; `FAILED` tidak mengubah status `POSTED` |
| H5 | Cost center | tidak eksplisit | HRM pemilik kode cost center; Keuangan memakainya sebagai dimensi jurnal, bukan master |
| H6 | Total payroll | tidak ada aturan | total baris harus sama dengan total batch; selisih → `422 PAYROLL_TOTAL_MISMATCH` |
| H7 | Idempotency | hanya "retry" | key deterministik; key sama + payload beda → `409`; callback diulang dengan key asli |
| H8 | Sisa anggaran | "persetujuan anggaran" | `GET /v1/budgets/{cost_center}/remaining` sebelum pengajuan |
| H9 | Slip gaji | dicetak setelah `PAID` | tetap; tambahkan syarat `PaymentStatus = PAID` dari Keuangan |

Teks sisipan untuk Subbab 2.4.1:

> HRM mengirim `BudgetReservation` ke `POST /v1/budget-reservations`, bukan sekadar "cek anggaran". Payload memuat `manpower_request_id`, `cost_center`, `period`, `headcount`, dan `estimated_salary_minor`. Reservasi yang melebihi sisa anggaran ditolak `422 BUDGET_INSUFFICIENT`; tidak ada reservasi sebagian. Reservasi dilepas saat `PayrollAccrual` diposting, bukan dipotong dua kali.

### 3.3 Keuangan — Kelompok 2

Bagian yang berubah: Subbab 2.1.3, 2.2, 2.3, 2.4, dan 2.6.

| No | Topik | Teks Google Doc | Teks pengganti |
|---|---|---|---|
| K1 | Anggaran rekrutmen | `POST /v1/anggaran/cek-rekrutmen` | `POST /v1/budget-reservations` |
| K2 | Payroll | `POST /v1/payroll/disbursement`; `GET /v1/payroll/status/{batch_code}` | `POST /v1/payroll-accruals`; `GET /v1/payroll-accruals/{run_id}` |
| K3 | Cek kredit | `POST /v1/credit-check` | `POST /v1/credit-checks` (plural) |
| K4 | Status vendor bill | `POST /v1/finance/vendor-bill-status` | `POST /api/v1/external/vendor-bills/{bill_no}/status` |
| K5 | Invoice | sudah saat `Dikirim` | pertahankan; tambahkan satu invoice per SO, PPN 11%, termin default 30 hari, jatuh tempo dari tanggal invoice |
| K6 | DP | tidak ada | `POST /v1/customer-advances`; DP liabilitas; dipotong saat invoice |
| K7 | Credit note | tidak ada | `POST /v1/credit-notes`; potong piutang; tidak ada refund tunai |
| K8 | Vendor debit note | tidak ada | catat klaim balik ke supplier saat lot cacat; `Dr Utang Usaha / Cr Beban Perbaikan` |
| K9 | Anggaran bahan | tidak ada | `POST /v1/material-budget-reservations`; batas otomatis Rp 250.000.000 per PO; dilepas saat vendor bill diposting |
| K10 | Konsinyasi | tidak ada | GR dengan `ownership=SUPPLIER`; AP/HPP diakui saat `POST /v1/material-consumptions` |
| K11 | Period close | tidak ada | `POST /v1/periods/{period}/close`; baru boleh ditutup mulai tanggal 6 bulan berikutnya (tanggal 5 ditolak `422 PERIOD_CLOSE_TOO_EARLY`); mutasi setelah close `422 PERIOD_CLOSED` |
| K12 | Maker–checker | hanya "staf keuangan" | semua pembayaran maker–checker; > Rp 100.000.000 butuh finance manager |
| K13 | Laporan | "laporan keuangan" | `GET /v1/reports/profit-loss`, `/balance-sheet`, `/aging`, `/budget` |
| K14 | Endpoint invoice detail | `GET /v1/invoices/{invoice_id}` | tidak ada di kontrak final; CRM memakai callback `PaymentStatus`. Hapus dari tabel atau tandai internal |
| K15 | Database | 19 tabel, tanpa DP/CN/close | tambahkan `credit_checks`, `customer_advances`, `credit_notes`, `material_budget_reservations`, `material_consumptions`, `vendor_debit_notes`, `period_closes`, `payments` |
| K16 | Struktur Tabel 2.3 | Baris callback HRM dan CRM ikut di tabel "endpoint yang disediakan Keuangan" | Pindahkan baris callback ke Tabel 2.4 "endpoint mitra yang dipanggil Keuangan"; Tabel 2.3 hanya berisi endpoint yang dilayani Keuangan |

Teks sisipan untuk Subbab 2.4.2:

> Invoice diterbitkan saat CRM mengirim sales order berstatus `SHIPPED`, bukan saat sales order dibuat. Keuangan menghitung PPN 11%, memakai termin dari sales order atau 30 hari bila kosong, dan memotong `CustomerAdvance` yang sudah diterima. Satu sales order hanya boleh memiliki satu invoice. Sebelum invoice terbit, cek kredit diulang; bila exposure melewati limit, invoice ditahan `422 CREDIT_LIMIT_EXCEEDED`.

### 3.4 SCM — Kelompok 8

Bagian yang berubah: Subbab 1.3, 2.2, 2.3, 3.2, dan 3.3.

| No | Topik | Teks Google Doc | Teks pengganti |
|---|---|---|---|
| S1 | Reservasi anggaran bahan | tidak ada | Reservasi anggaran terjadi lewat `POST /v1/purchase-orders` (key `purchase-order:{po_code}`, reservasi `material-budget:{po_code}`); endpoint `POST /v1/material-budget-reservations` tetap tersedia di Keuangan tetapi SCM aktual tidak memanggilnya terpisah; batas otomatis Rp 250.000.000 per PO |
| S2 | Goods receipt | "harga bahan" | `POST /v1/goods-receipts` membawa `lot_no`, kuantitas, harga, dan `ownership`; tanpa penerimaan sebagian |
| S3 | Three-way match | eksak kuantitas dan harga | pertahankan; tambahkan aturan kuantitas ditagih = kuantitas diterima dan tidak melebihi kuantitas pesanan |
| S4 | Pelepasan anggaran | tidak ada | `MaterialBudgetReservation` dilepas saat vendor bill diposting, bukan saat GR |
| S5 | Konsinyasi | tidak ada | GR mencatat stok fisik `ownership=SUPPLIER`; tanpa AP dan tanpa pelepasan anggaran; AP/HPP saat `POST /v1/material-consumptions` (aturan umum konsinyasi; SCM aktual memakai pembelian putus `ownership=BUYER` sehingga tidak mengirim konsumsi) |
| S6 | HPP | "saat biaya produksi dipakai" | pembelian biasa: HPP saat invoice customer diterbitkan; konsinyasi: HPP saat konsumsi |
| S7 | Vendor debit note | tidak ada | terima `VendorDebitNote` dari Keuangan untuk lot cacat; klaim balik ke supplier |
| S8 | Lot | tidak ada | `lot_no` menghubungkan GR, produksi, invoice, dan klaim garansi |
| S9 | Database | `purchase_orders`, `goods_receipts`, `material_prices`, `production_costs`, `manpower_requests`, `overtime_logs` | tambahkan `stock_lots`, `material_consumptions`, `material_budget_reservations`, `vendor_debit_notes`, `purchase_order_items`, `goods_receipt_items` |
| S10 | Endpoint | "tidak menentukan path konkret" | cantumkan path final di atas; `/v1/scm/production-requests`, `/v1/scm/quality-complaints`, `/v1/scm/products`, dan `/v1/operasional/lembur` sudah final dan diimplementasikan di §2.2a |

Teks sisipan untuk Subbab 2.3 C:

> Untuk pembelian biasa, utang diakui saat vendor bill lolos three-way match dan `MaterialBudgetReservation` dilepas pada titik itu. Untuk konsinyasi, GR hanya mencatat stok fisik dengan `ownership=SUPPLIER`; utang, pelepasan anggaran, dan HPP baru terjadi saat SCM mengirim `MaterialConsumption`. Lot dicatat pada GR dan dipakai untuk menelusuri klaim garansi.

---

## 4. Alur end-to-end kanonik

Satu utas yang harus sama di keempat proposal:

```mermaid
flowchart TD
    A[CRM: lead → quotation → SO DRAFT] --> B[CRM: POST /v1/credit-checks]
    B --> C{exposure + SO ≤ limit?}
    C -->|tidak| D[422 CREDIT_LIMIT_EXCEEDED<br/>SO tetap DRAFT]
    C -->|ya| E[SO CONFIRMED]
    E --> F{SO &gt; Rp 50 jt<br/>atau customer baru?}
    F -->|ya| G[CRM: POST /v1/customer-advances]
    F -->|tidak| H[CRM: POST /v1/scm/production-requests ke SCM]
    G --> H
    H --> I[SCM: PO + POST /v1/purchase-orders (reservasi anggaran)]
    I --> J[SCM: GR + lot + POST /v1/goods-receipts]
    J --> K[SCM: POST /v1/vendor-bills<br/>match eksak, anggaran dilepas]
    K --> L[SCM produksi → SHIPPED]
    L --> M[CRM: POST /v1/invoices]
    M --> N[Keuangan: PPN 11%, DP dipotong, HPP]
    N --> O{Komplain kualitas?}
    O -->|ya| P[CRM: POST /v1/credit-notes<br/>Keuangan: VendorDebitNote]
    O -->|tidak| Q[Invoice final]
    P --> Q
    Q --> R[Pembayaran customer]
    R --> S[PaymentStatus PAID + SO COMPLETED]
```

Langkah yang tidak boleh dibalik:

1. Cek kredit sebelum `CONFIRMED`, ulang sebelum invoice.
2. DP sebelum produksi bila wajib.
3. `SHIPPED` sebelum invoice.
4. `PAID` sebelum `COMPLETED`.
5. `PayrollAccrual` sebelum pembayaran gaji.
6. Vendor bill match sebelum utang diakui; konsinyasi baru mengakui utang saat konsumsi.

---

## 5. Checklist penerapan ke Google Doc

### CRM

- [ ] Ganti `/credit-check` menjadi `/v1/credit-checks`.
- [ ] Ganti `/invoices` menjadi `/v1/invoices`; tegaskan pemicu `SHIPPED`.
- [ ] Tambah Subbab DP dan credit note.
- [ ] Tambah `lot_no` pada alur komplain.
- [ ] Tambah tabel pemetaan `OrderStatus` dan `PaymentStatus`.
- [ ] Tambah aturan idempotency dan error envelope.
- [ ] Perbaiki daftar tabel database.

### HRM

- [ ] Ganti path anggaran dan payroll.
- [ ] Tambah `BudgetReservation`, `PayrollAccrual`, `PaymentStatus`.
- [ ] Tambah cost center dan `PAYROLL_TOTAL_MISMATCH`.
- [ ] Tambah idempotency key dan callback path.

### Keuangan

- [ ] Ganti empat path lama ke path final.
- [ ] Tambah DP, credit note, vendor debit note, period close, maker–checker, laporan.
- [ ] Tambah material budget reservation, material consumption, konsinyasi.
- [ ] Perbaiki daftar tabel database.
- [ ] Hapus atau tandai internal `GET /v1/invoices/{invoice_id}`.

### SCM

- [ ] Tambah material budget reservation dan pelepasannya.
- [ ] Tambah `lot_no`, `ownership`, dan konsumsi konsinyasi.
- [ ] Tambah vendor debit note.
- [ ] Perbaiki daftar tabel database.
- [ ] Ganti kalimat "tidak menentukan path konkret" dengan tabel endpoint final.

---

## 6. Yang masih terbuka

Tidak ada. Dua item yang dulu terbuka sudah diputuskan final di `API-CONTRACT.md`:

| Item | Keputusan final |
|---|---|
| Pembatalan sales order tahap lanjut | Refund DP `POST /v1/customer-advance-refunds`, koreksi invoice `POST /v1/credit-notes`, `CANCELLED` terminal milik CRM (D16) |
| Gerbang approval manual (D18) | 12 kind mutasi uang lintas divisi membalas `202 PENDING` berisi `approval_id`; approve → posting asli + callback `POST /api/v1/external/approvals/{id}`, reject → tanpa posting. Budget preset (`422 BUDGET_INSUFFICIENT`) dan cap auto-approval tetap ada, tidak menggantikan approval manual |
| Nominal `MaterialBudgetReservation` | Subtotal PO sebelum PPN (`Σ qty × unit_price_minor`), dilepas satu kali penuh saat vendor bill `MATCHED` atau konsumsi konsinyasi; cermin PO/GR durabel di tabel Keuangan |
