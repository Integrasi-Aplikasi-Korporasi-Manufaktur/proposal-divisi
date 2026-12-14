# Kontrak API Keuangan — Versi Proposal

PT Panata Jaya Mandiri · Integrasi Aplikasi Korporasi · 2026-11-30

Dokumen ini merangkum **apa yang bisa dilakukan modul Keuangan** dan **endpoint yang dipakai** sebelum kode ditulis. Sumber keputusan: `HASIL-DISKUSI-FINAL.md`. Semua alur adalah asumsi simulasi praktikum. Ini bukan klaim kesiapan produksi.

---

## 1. Keuangan bisa apa

| No | Kemampuan | Dipicu oleh | Hasil |
|---|---|---|---|
| F1 | Menilai anggaran rekrutmen dan bahan baku | HRM, SCM | Keputusan disetujui/ditolak, nomor referensi, sisa anggaran |
| F2 | Mengecek limit kredit | CRM | `APPROVED`/`REJECTED`, sisa limit; dicek ulang saat invoice |
| F3 | Menerima uang muka customer | CRM | `CustomerAdvance` sebagai liabilitas; dipotong otomatis saat invoice atau saat DP datang setelah invoice |
| F4 | Menerbitkan invoice penjualan | CRM saat SO `SHIPPED` | Invoice + PPN 11%, jatuh tempo, piutang, HPP |
| F5 | Menerima pembayaran customer | Staf Keuangan | Alokasi jatuh tempo terdekat; status internal `PARTIALLY_PAID`/`PAID` (boundary `PARTIAL`/`PAID`) |
| F6 | Menerbitkan credit note dan vendor debit note | CRM lewat tiket komplain | Piutang berkurang, klaim balik ke supplier |
| F7 | Mencatat utang vendor dan HPP | SCM lewat PO, GR, konsumsi | Three-way match, utang, HPP, status pembayaran |
| F8 | Memproses payroll | HRM lewat `PayrollAccrual` | Jurnal beban gaji bruto, utang gaji/PPh 21/BPJS, pembayaran net, remitansi, `PaymentStatus` |
| F9 | Mengunci periode dan menyetujui pembayaran | Staf dan manager Keuangan | `PERIOD_CLOSED`, maker–checker, approval bertingkat |
| F10 | Menyediakan laporan dan ringkasan | Staf, CRM, SCM | Laba rugi, neraca, `aging`, sisa anggaran |
| F11 | Mengamankan dan mencatat integrasi | Semua mitra | Token demo, `X-Request-ID`, *audit log* append-only tanpa token |
| F12 | Menghitung diskon quotation | CRM | Persen diskon per item, dihitung stateless |

---

## 2. Endpoint yang di-serve Keuangan

Semua path di bawah berada di belakang `Authorization: Bearer <token>` kecuali `/oauth/token`, kecuali pengecualian stream pada catatan di bawah. Token diterbitkan repo pemilik path lewat `POST /oauth/token` dengan body JSON `{client_id, client_secret, grant_type}`; `grant_type` wajib `client_credentials` (selain itu `400`). Respons: `{access_token, token_type: "Bearer", expires_in: 3600, scope}`. Kredensial client salah → `401`; body error mengikuti envelope §4. Token opaque, disimpan penerbit sebagai hash SHA-256 di DB dengan expiry 3600 detik, tanpa refresh token; client menukar `client_secret` lagi saat token kedaluwarsa atau ditolak `401`. Scope per client ditegakkan penerbit (`403` bila kurang). Pengecualian satu-satunya: `GET /v1/approvals/stream` menerima token lewat query `?token=` karena EventSource tidak dapat mengirim header (§2.20).

| Method | Path | Pemanggil | Fungsi | Idempotency-Key |
|---|---|---|---|---|
| POST | `/oauth/token` | semua mitra | Tukar `client_id`/`client_secret` + `grant_type: client_credentials` jadi Bearer token (TTL 3600 detik) | — |
| POST | `/v1/budget-reservations` | HRM | Reservasi komitmen gaji per cost center dan periode | `budget-reservation:{manpower_request_id}` |
| POST | `/v1/material-budget-reservations` | SCM | Reservasi anggaran bahan saat PO dibuat; SCM aktual tidak memanggil endpoint ini terpisah — reservasi terjadi lewat `POST /v1/purchase-orders` (§2.12) | `material-budget:{po_code}` |
| POST | `/v1/credit-checks` | CRM | Hitung `exposure = invoice belum lunas + nilai SO baru` | `credit-check:{sales_order_id}` |
| POST | `/v1/customer-advances` | CRM | Catat DP sebagai liabilitas | `customer-advance:{sales_order_id}` |
| POST | `/v1/customer-advance-refunds` | CRM | Kembalikan DP saat SO batal pada tahap lanjut | `customer-advance-refund:{sales_order_id}` |
| POST | `/v1/invoices` | CRM | Terbitkan invoice saat SO `SHIPPED` | `invoice:{sales_order_id}` |
| POST | `/v1/credit-notes` | CRM | Potong piutang dari komplain kualitas; juga dipakai koreksi invoice pada pembatalan tahap lanjut | `credit-note:{complaint_id}` |
| POST | `/v1/purchase-orders` | SCM | Kirim PO sebagai dasar three-way match | `purchase-order:{po_code}` |
| POST | `/v1/goods-receipts` | SCM | Kirim GR, harga, lot, dan kepemilikan stok | `goods-receipt:{gr_code}` |
| POST | `/v1/vendor-bills` | SCM | Ajukan tagihan supplier | `vendor-bill:{supplier_invoice_no}` |
| POST | `/v1/vendor-debit-notes` | SCM | Klaim balik ke supplier dari komplain kualitas | `vendor-debit-note:{complaint_id}` |
| POST | `/v1/material-consumptions` | SCM (konsinyasi) | Titik utang dan HPP untuk konsinyasi; tidak dipakai SCM aktual (pembelian putus, `ownership: BUYER`) | `material-consumption:{consumption_id}` |
| POST | `/v1/production-costs` | SCM | Biaya produksi per order | `production-cost:{order_code}` |
| POST | `/v1/payroll-accruals` | HRM | Posting beban gaji per cost center | `payroll-accrual:{payroll_run_id}:{period}` |
| GET | `/v1/payroll-accruals/{run_id}` | HRM | Cek status accrual | — |
| GET | `/v1/budgets/{cost_center}/remaining` | HRM, SCM | Sisa anggaran per cost center; SCM memanggilnya sebelum `POST /v1/purchase-orders` | — |
| POST | `/v1/payments` | internal (maker) | Buat pembayaran vendor/payroll/customer | `payment:{reference_type}:{reference_id}:{seq}` |
| POST | `/v1/payments/{payment_id}/approve` | internal (checker) | Setujui pembayaran | `payment-approve:{payment_id}` |
| POST | `/v1/periods/{period}/close` | internal | Tutup buku, paling cepat tanggal 6 bulan berikutnya | — (tanpa key) |
| POST | `/v1/periods/{period}/reopen` | internal | Buka buku dengan `approval_ref` | — |
| GET | `/v1/reports/profit-loss` | internal | Laba rugi dari jurnal | — |
| GET | `/v1/reports/balance-sheet` | internal | Neraca dari jurnal | — |
| GET | `/v1/reports/aging` | CRM | Ringkasan per customer per bucket | — |
| GET | `/v1/reports/budget` | SCM | Sisa anggaran per cost center untuk dashboard SCM; akses hanya client `fin-demo` dan `scm-kel8` | — |
| POST | `/v1/discounts/calculate` | CRM | Hitung persen diskon quotation per item | — |
| GET | `/v1/journal-entries` | internal | Daftar jurnal dengan filter periode/akun | — |
| GET | `/v1/journal-entries/{entry_id}` | internal | Detail satu jurnal | — |

Catatan: `run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama untuk satu batch payroll. `POST /v1/credit-checks` dan `POST /v1/discounts/calculate` adalah kalkulasi stateless; header `Idempotency-Key` boleh dikirim tetapi tidak diwajibkan kode Keuangan.

### 2.1 Payload `POST /v1/invoices`

```json
{
  "sales_order_id": "SO-1001",
  "customer_id": "CUST-01",
  "invoice_date": "2026-11-29",
  "term_days": 30,
  "items": [
    {"description": "Bracket", "quantity": 2, "unit_price_minor": 5000000}
  ]
}
```

Respons `201`: `invoice_id`, `invoice_no` (`INV-{sales_order_id}`), `status` (`ISSUED`/`PARTIALLY_PAID`/`PAID`), `due_date`, `currency` `IDR`, `subtotal_minor`, `tax_minor` (11% bulat ke bawah), `total_minor`, `advance_applied_minor`, `receivable_minor`, `journal_entry_id`, `items`. Jurnal `Dr Piutang (receivable) / Dr CustomerAdvance (jika ada) / Cr Pendapatan / Cr PPN Keluar`. `advance_applied_minor = min(sisa DP, total_minor)`; DP dipotong dari total bruto, bukan dari dasar PPN. Callback CRM `created` (`invoice:{sales_order_id}:created`) dikirim bila DP terpakai — saat invoice diterbitkan (`PARTIAL`, atau `PAID` bila DP menutup seluruh tagihan) atau saat DP datang sesudah invoice terbit dan langsung diterapkan. Invoice tanpa DP tidak memicu callback: CRM selaku pemanggil sudah menerima rincian invoice dari respons sinkron endpoint ini, dan dari `result` callback approval bila digerbang (§2.20). Syarat SO `SHIPPED` dan lolos credit-check ditegakkan CRM, bukan Keuangan: CRM menerima status produksi dari SCM, menjalankan credit-check ulang, baru memanggil endpoint ini; Keuangan tidak membaca status SO di CRM dan tidak menegakkan kedua syarat itu. Key `invoice:{sales_order_id}`; key sama payload beda → `409 IDEMPOTENCY_CONFLICT`; sales order sudah berinvoice → `409 INVOICE_EXISTS`; header hilang → `400 IDEMPOTENCY_KEY_REQUIRED`; DP milik customer lain → `422 ADVANCE_CUSTOMER_MISMATCH`.

### 2.2 Payload `POST /v1/credit-checks`

```json
{
  "sales_order_id": "SO-1002",
  "customer_id": "CUST-01",
  "credit_limit_minor": 50000000,
  "order_amount_minor": 20000000
}
```

Respons `200`: `decision` `APPROVED`/`REJECTED`, `reason`, `exposure_minor`, `remaining_limit_minor`, `unpaid_invoices_minor`, `advance_available_minor`. `unpaid_invoices_minor` adalah sisa piutang setelah DP terpakai; `exposure = max(0, piutang belum lunas + order_amount - advance tersedia)`; keputusan `REJECTED` bila `remaining_limit_minor < 0`. Endpoint stateless: `Idempotency-Key` tidak diwajibkan dan aman diulang.

### 2.3 Payload `POST /v1/customer-advances`

```json
{
  "sales_order_id": "SO-1002",
  "customer_id": "CUST-01",
  "received_on": "2026-11-29",
  "amount_minor": 5000000
}
```

Respons `201`: `advance_id`, `status` (`OPEN`/`APPLIED`), `currency` `IDR`, `amount_minor`, `remaining_minor`, `journal_entry_id`; bila DP langsung dipakai ke invoice yang sudah ada, respons juga memuat `advance_applied_minor`, `applied_invoice_no`, dan `application_journal_entry_id`. Jurnal penerimaan `Dr Kas / Cr CustomerAdvance`; jurnal pemakaian `Dr CustomerAdvance / Cr Piutang`. Jika invoice untuk `sales_order_id` sudah ada dan belum `PAID`, DP langsung diterapkan; invoice menjadi `PARTIALLY_PAID` atau `PAID`. Key `customer-advance:{sales_order_id}`; key sama payload beda → `409 IDEMPOTENCY_CONFLICT`; sales order sudah punya advance → `409 ADVANCE_EXISTS`.

### 2.3a Payload `POST /v1/customer-advance-refunds`

Dipakai CRM saat membatalkan SO yang sudah punya DP tetapi belum berinvoice (`Pembatalan SO` tahap lanjut).

```json
{
  "sales_order_id": "SO-1002",
  "refunded_on": "2026-12-05"
}
```

Nominal refund diambil dari Keuangan sendiri: `remaining_minor` DP berstatus `OPEN` untuk `sales_order_id` itu. Tidak ada nominal di body agar CRM tidak bisa meminta angka lain dari yang tercatat.

Respons `201`: `advance_id`, `sales_order_id`, `status` `REFUNDED`, `refunded_on`, `currency` `IDR`, `amount_minor`, `journal_entry_id`. Jurnal `Dr CustomerAdvance / Cr Kas`. Advance yang sudah `APPLIED` (dipakai invoice) tidak bisa direfund → `422 ADVANCE_ALREADY_APPLIED`; advance tidak ada → `404 ADVANCE_NOT_FOUND`; refund kedua → `409 ADVANCE_ALREADY_REFUNDED`. Key `customer-advance-refund:{sales_order_id}`; key sama payload beda → `409 IDEMPOTENCY_CONFLICT`.

Setelah refund, invoice tidak boleh lagi memakai DP itu. Karena itu `POST /v1/customer-advances` untuk `sales_order_id` yang sudah `REFUNDED` ditolak `409 ADVANCE_ALREADY_REFUNDED`: pembatalan bersifat final, SO baru memerlukan advance baru dengan `sales_order_id` baru.

### 2.4 Payload `POST /v1/credit-notes`

```json
{
  "complaint_id": "CMP-1",
  "invoice_no": "INV-SO-1001",
  "issued_on": "2026-11-25",
  "amount_minor": 2250000
}
```

Respons `201`: `credit_note_id`, `tax_minor` (11%), `total_minor`, `receivable_minor`, `journal_entry_id`. Jurnal `Dr Retur Penjualan / Dr PPN Keluar / Cr Piutang`. Key `credit-note:{complaint_id}`; total melebihi sisa piutang → `422 CREDIT_NOTE_EXCEEDS_RECEIVABLE`; invoice tidak ada → `404 INVOICE_NOT_FOUND`.

### 2.5 `GET /v1/reports/aging`

Query `as_of` (ISO date, default hari ini). Respons: `buckets_minor` dan `customers[]` dengan `buckets_minor`, `overdue_minor`, `outstanding_minor`. Bucket dihitung dari `due_date`: `0-30`, `31-60`, `61-90`, `>90`; `OVERDUE` dihitung saat dibaca, bukan status tersimpan. Bearer token CRM pemanggil wajib punya scope `ar:write`; scope kurang → `403`.

### 2.6 Payload `POST /v1/payments`

```json
{
  "reference_type": "INVOICE",
  "reference_id": "INV-SO-1001",
  "paid_on": "2026-12-01",
  "amount_minor": 11100000
}
```

Respons `201`: `payment_id`, `status` `PENDING`, `maker`, `amount_minor`, `currency`. Key `payment:{reference_type}:{reference_id}:{seq}` — `{seq}` nomor urut pembayaran ke referensi yang sama, mulai `1`. Pola bisnis B2B manufaktur: satu pembayaran penuh per invoice; DP 30% adalah tahap sebelum invoice, bukan cicilan pasca-invoice. `{seq}` hanya naik bila customer membayar kurang dari sisa tagihan sehingga perlu pembayaran kedua ke invoice yang sama (nominal sama dengan `{seq}` yang sama tetap replay). `reference_type` yang didukung: `INVOICE`, `VENDOR_BILL`, `PAYROLL`, `PAYROLL_PPH21`, `PAYROLL_BPJS`; tipe lain → `422 REFERENCE_TYPE_UNSUPPORTED`. Untuk `PAYROLL_PPH21`/`PAYROLL_BPJS`, `reference_id` adalah `run_id` payroll. Satu pasangan (`reference_type`, `reference_id`) hanya boleh memiliki satu payment berstatus `PENDING` aktif pada satu waktu, termasuk payment besar yang baru lolos approval tingkat pertama dan masih berstatus `PENDING` 1/2. Pembuatan payment lain untuk referensi yang sama dengan key berbeda → `409 PAYMENT_PENDING_EXISTS`, dengan `payment_id` aktif disebut pada pesan error. Pengulangan key dan payload yang sama tetap me-replay respons tersimpan dan bukan kegagalan. Melebihi sisa kewajiban → `422 PAYMENT_EXCEEDS_RECEIVABLE`.

### 2.7 `POST /v1/payments/{payment_id}/approve`

Tanpa body. Checker diambil dari token; `maker == checker` → `422 SELF_APPROVAL`; status bukan `PENDING` → `409 PAYMENT_NOT_PENDING`. Respons `200`: `status` `PAID`, `checker`, `reference_status`, `journal_entry_id`. Jurnal menyesuaikan tipe: invoice `Dr Kas / Cr Piutang`; vendor bill `Dr Utang Usaha / Cr Kas`; payroll net `Dr Utang Gaji / Cr Kas`; remitansi `Dr Utang PPh 21` atau `Dr Utang BPJS / Cr Kas`. Key `payment-approve:{payment_id}`. Callback CRM/HRM memakai key asli peristiwa; status boundary `UNPAID`/`PARTIAL`/`PAID`.

Pembayaran di atas Rp100.000.000 (`amount_minor > 10000000000`) butuh dua tingkat approval (D08): approve pertama oleh checker yang berbeda dari maker mencatat `first_checker`/`first_approved_at`, status tetap `PENDING`, dan respons `200` berisi `status` `PENDING`, `approval_level` 1, `requires_second_approval` `true`, dan `first_checker`; belum ada jurnal atau callback pada tingkat ini. Approve kedua harus dilakukan client yang berbeda dari maker **dan** dari checker pertama (checker kedua sama dengan checker pertama → `422 SELF_APPROVAL`), memakai key berbeda `payment-approve:{payment_id}:2`, lalu pembayaran lolos seperti approval biasa (`status` `PAID`, `approval_level` 2, `requires_second_approval` `false`).

### 2.8 `POST /v1/periods/{period}/close`

Periode format `YYYY-MM`; baru boleh ditutup mulai tanggal 6 bulan berikutnya (tanggal 5 masih ditolak), selain itu `422 PERIOD_CLOSE_TOO_EARLY`. Idempoten: periode yang sudah `CLOSED` mengembalikan response tersimpan tanpa audit baru. Respons `200`: `period`, `status` `CLOSED`, `closed_at`, `closed_by`. Audit `period.close`. Mutasi uang pada periode `CLOSED` → `422 PERIOD_CLOSED`.

### 2.9 `POST /v1/periods/{period}/reopen`

Body `{"approval_ref": "..."}`. Periode harus `CLOSED`, selain itu `409 PERIOD_NOT_CLOSED`. Respons `200`: `period`, `status` `OPEN`, `approval_ref`, `reopened_by`. Audit `period.reopen` memuat `before` `CLOSED` dan `after` berisi `approval_ref`.

### 2.10 `GET /v1/reports/profit-loss` dan `GET /v1/reports/balance-sheet`

`profit-loss?period=YYYY-MM` (default bulan berjalan) menghitung dari `journal_lines`: `revenue_minor`, `retur_minor`, `hpp_minor`, `salary_expense_minor`, `repair_expense_minor`, `profit_minor`. `balance-sheet?as_of=YYYY-MM-DD` (default hari ini) menghitung `assets`, `liabilities`, `equity_minor`, `total_assets_minor`, `total_liabilities_equity_minor`, `balanced`.

---

## 3. Endpoint yang dipanggil Keuangan ke mitra

| Mitra | Method | Path | Auth | Fungsi |
|---|---|---|---|---|
| HRM | POST | `/api/v1/external/payroll/{batch_code}/payment-callback` | Bearer OAuth client `kel2_keuangan` | Kirim `PaymentStatus` payroll |
| CRM | PATCH | `/sales-orders/{id}/status` | Bearer token OAuth client Keuangan di CRM | Ubah status jadi `COMPLETED` saat invoice lunas |
| CRM | POST | `/api/v1/external/invoices/{invoice_no}/payment-callback` | Bearer token OAuth client Keuangan di CRM | Kirim `PaymentStatus` invoice |
| SCM | POST | `/api/v1/external/vendor-bills/{bill_no}/status` | Bearer token OAuth client Keuangan di SCM | Kirim status pelunasan tagihan |
| SCM | POST | `/api/v1/external/vendor-debit-notes/{debit_note_no}` | Bearer token OAuth client Keuangan di SCM | Kirim VendorDebitNote hasil komplain kualitas |
| CRM, SCM, HRM | POST | `/api/v1/external/approvals/{id}` | Bearer token OAuth client Keuangan di mitra pemilik `kind` | Callback keputusan gerbang approval manual (§2.20) ke mitra pemilik `kind`, dengan key `approval:{id}:{status}` |

Key callback per peristiwa: `invoice:{sales_order_id}:created` saat invoice diterbitkan dengan DP terpakai atau saat DP sesudah invoice terbit langsung diterapkan (§2.1) atau `invoice:{sales_order_id}:payment:{payment_id}` saat approval pembayaran; `payroll-payment:{payment_id}`; `vendor-bill:{bill_no}:created` saat bill dibuat atau `vendor-bill:{bill_no}:payment:{payment_id}` saat pelunasan. Key yang sama dipakai ulang hanya untuk retry payload yang sama.

Catatan implementasi: `PATCH /sales-orders/{id}/status` dipanggil setiap invoice mencapai `PAID` (approval pembayaran atau DP yang menutup seluruh tagihan), setelah payment-callback, dengan body `{"status":"COMPLETED"}` dan key antrean `sales-order-status:{sales_order_id}:{status}` — `{status}` adalah status boundary yang dikirim pada transisi itu (`MATERIAL_READY`/`PRODUCED`/`SHIPPED` dari SCM, `COMPLETED` dari Keuangan). Key sama hanya untuk retry transisi yang sama; transisi berbeda pada SO yang sama memakai key berbeda sehingga tidak tertukar di antrean. CRM hanya menerima transisi `SHIPPED → COMPLETED` dan menolak `409` bila `invoice_id` belum tercatat; antrean me-retry semua respons non-2xx, termasuk `401`/`403`. Keuangan memakai Bearer token dari client OAuth-nya yang terdaftar di CRM supaya dikenali sebagai modul `FINANCE`. Segmen `{batch_code}` pada path HRM diisi nilai `run_id`/`payroll_run_id` yang sama.

Payload callback yang dibaca mitra:

```json
{"payment_status":"PAID","finance_ref":"FIN-PAY-2026-11","amount_minor":80218841,"currency":"IDR","note":"Transfer gaji batch November selesai"}
```

```json
{"invoice_no":"INV-SO-1001","sales_order_id":"SO-1001","status":"PARTIAL","paid_minor":5000000,"outstanding_minor":6100000,"currency":"IDR"}
```

```json
{"bill_no":"INV-SUP-001","status":"UNPAID","payable_minor":11100000,"currency":"IDR"}
```

Catatan: callback vendor debit note memakai key idempotensi `vendor-debit-note:{complaint_id}` dengan payload `lot_no`, `supplier_code`, `amount_minor`, `currency`. Callback gagal tetap diantrikan dan diulang dengan key asli. Callback wajib memakai Bearer token; tidak ada mode callback tanpa auth.

### 3.1 Endpoint mitra yang dipanggil modul lain

Path di bawah adalah path aktual lintas divisi. Yang sudah diimplementasikan tetapi belum dipanggil ditandai **belum ada pemanggil**; yang belum diimplementasikan ditandai **usulan/masa depan** dan jangan dianggap final.

| Pemilik | Method | Path | Pemanggil | Fungsi | Idempotency-Key |
|---|---|---|---|---|---|
| HRM | GET | `/api/v1/external/employees` | CRM, SCM | Daftar karyawan; query `role` (`CRM_SALES`/`sales`, `SCM_OPS`/`ops`), `status`, `k3_valid` | — |
| HRM | GET | `/api/v1/external/employees/{employee_code}` | belum ada pemanggil | Profil karyawan dan status K3. HRM mengimplementasikan endpoint ini; CRM/SCM memakai daftar `GET /api/v1/external/employees`, bukan endpoint per karyawan | — |
| HRM | POST | `/api/v1/external/manpower-requests` | CRM, SCM | Ajukan permintaan tenaga kerja | `manpower-request:{request_code}` |
| HRM | GET | `/api/v1/external/manpower-requests` | CRM, SCM | Baca status permintaan; CRM mencocokkan `request_code`. Tiap item memuat `request_code`, `finance_budget_status`, `hiring_status`, dan `finance_reference` (bukan `finance_ref`) | — |
| CRM | GET | `/v1/sales/komisi?periode=YYYY-MM` | HRM | Komisi sales untuk payroll; field `kode_karyawan`, `nama`, `total_komisi`, `jumlah_deal` | — |
| CRM | GET | `/customers/{customer_ref}` | belum ada pemanggil | Data customer dan `credit_limit_minor`; wajib Bearer token modul pemanggil (`401` tanpa token) | — |
| CRM | GET | `/sales-orders/{order_id}` | belum ada pemanggil | Detail sales order dan termin; wajib Bearer token modul pemanggil (`401` tanpa token) | — |
| CRM | PATCH | `/v1/manpower-requests/{request_code}/status` | belum ada pemanggil | Ubah status permintaan tenaga kerja; `status` ∈ `OPEN`/`CLOSED`/`FILLED`/`REJECTED`, `finance_reference` opsional. HRM belum memanggilnya; HRM hanya membaca status lewat `GET /v1/manpower-requests` miliknya sendiri | — |
| CRM | PATCH | `/v1/sales-orders/{id}/status`, `/v1/crm/orders/{id}/status` | SCM, Keuangan | Alias ber-prefix `/v1` dari `/sales-orders/{id}/status`; SCM memakai `/v1/crm/orders/{id}/status`. Key per transisi: `sales-order-status:{sales_order_id}:{status}` dengan `{status}` = status boundary yang dikirim (`MATERIAL_READY`/`PRODUCED`/`SHIPPED`/`COMPLETED`); key sama hanya untuk retry transisi yang sama | `sales-order-status:{sales_order_id}:{status}` |
| CRM | PATCH | `/v1/crm/complaints/{id}/status` | SCM | Callback status komplain kualitas dari SCM (status SCM `RECEIVED`/`INVESTIGATING`/`RESOLVED` beserta `decision`) | — |
| SCM | GET | `/v1/scm/products`, `/v1/scm/products/{id}` | CRM | Katalog produk, harga, dan stok produk jadi untuk quotation | — |
| SCM | POST | `/v1/scm/production-requests` | CRM | Permintaan produksi per sales order; payload `{order_id, requested_date, items: [{product_id, quantity}]}` (bentuk datar `product_id` + `quantity` bila satu produk) | `production-request:{sales_order_id}` |
| SCM | GET | `/v1/scm/production-requests/{id}` | CRM | Baca status produksi (`MATERIAL_SHORTAGE`/`MATERIAL_READY`/`PRODUCED`/`SHIPPED`) | — |
| SCM | POST | `/v1/scm/quality-complaints` | CRM | Komplain kualitas beserta `lot_no`; payload `{complaint_id, order_id, lot_no, description, priority}` | `quality-complaint:{complaint_id}` |
| SCM | GET | `/v1/scm/quality-complaints/{id}` | CRM | Baca status penanganan komplain (`RECEIVED`/`INVESTIGATING`/`RESOLVED`, `decision`, `note`) | — |
| SCM | POST | `/oauth/token` | HRM | Tukar `client_id`/`client_secret` HRM (`hrm_kel12`) menjadi Bearer untuk membaca lembur | — |
| SCM | GET | `/v1/operasional/lembur?periode=YYYY-MM` | HRM | Rekap lembur per karyawan; respons `{periode, items: [{periode, kode_karyawan, total_jam_lembur, catatan}]}`; hanya partner HRM | — |
| Keuangan | GET | `/v1/dashboard` | HRM | Ringkasan dashboard Keuangan; permukaan ekstra lintas divisi di luar daftar §2 (tidak dipakai CRM/SCM). Bearer token HRM pemanggil wajib punya scope `dashboard:read` | — |

Path SCM untuk CRM memakai prefix `/v1/scm` (bukan path telanjang); `SCM_BASE_URL` CRM sudah memuat prefix itu. SCM tidak menegakkan header `Idempotency-Key` pada `POST /v1/scm/production-requests` dan `POST /v1/scm/quality-complaints` — dedupe berdasarkan `order_id`/`complaint_id` di body (kiriman ulang → respons lama, tanpa cek payload beda/`409`). SCM mengirim status pesanan lewat `PATCH /v1/crm/orders/{id}/status` (payload `{order_id, status[, shipped_qty, shipped_at, shipment_no]}`) dan status komplain lewat `PATCH /v1/crm/complaints/{id}/status` (payload `{status, note, decision}`).

---

## 4. Aturan bersama

- **Transport**: REST `/v1`, JSON, `X-Request-ID` diteruskan, waktu ISO-8601 UTC. Stempel disimpan dan dikirim sebagai UTC berzona (`2026-12-06T08:46:18Z`); tidak ada payload lintas modul yang boleh membawa jam lokal tanpa offset. Batas hari pada filter `date_from`/`date_to` dan penomoran dokumen mengikuti hari WIB (Asia/Jakarta) milik pengguna, lalu dibandingkan sebagai UTC.
- **Uang**: `amount_minor` integer dan `currency: "IDR"`. PPN 11%, termin default 30 hari.
- **Keunikan ID bisnis**: `sales_order_id`, `complaint_id`, dan `request_code` dari CRM wajib unik lintas reset database CRM. Keuangan memakai nilai itu sebagai bagian `Idempotency-Key`, sehingga nomor yang dipakai ulang setelah reset dengan payload berbeda menghasilkan `409 IDEMPOTENCY_CONFLICT` permanen sampai data Keuangan dibersihkan. CRM mencantumkan token instance 6 karakter pada nomor dokumen: `SO-202612-ABCDEF-0001`, `CMP-202612-ABCDEF-0001`, `MR-CRM-202612-ABCDEF-0001`. Token dibuat ulang saat database CRM diinisialisasi ulang, jadi namespace berubah tanpa mengubah bentuk endpoint atau payload. Data demo/E2E lama di Keuangan dibersihkan dengan `scripts/reset_demo_data.py` sebelum demo.
- **Idempotensi**: key sama + payload sama → response lama; payload beda → `409`. Callback gagal diulang dengan key asli. Callback vendor debit note memakai key `vendor-debit-note:{complaint_id}`; key lintas divisi di luar Keuangan: `manpower-request:{request_code}`, `production-request:{sales_order_id}`, `quality-complaint:{complaint_id}`; semua key lain mengikuti kolom Idempotency-Key §2. Untuk `manpower-requests`, key memakai identifier pemanggil (CRM: `request_code` CRM; SCM: id internal SCM sebelum HRM menerbitkan `request_code`) — HRM dedupe berdasarkan key yang dikirim.
- **Diskon**: `POST /v1/discounts/calculate` adalah kalkulasi murni tanpa penyimpanan dan tanpa `Idempotency-Key`. Tier kuantitas: `>=500` → `10%`, `>=100` → `5%`, selain itu `0%`; persen bulat, tidak bertumpuk. CRM yang menerapkan diskon ke quotation dan mengirim harga bersih pada invoice.
- **Auth callback**: Keuangan mengirim `Authorization: Bearer <token>` ke semua mitra. Mitra menerbitkan token untuk client Keuangan lewat `POST /oauth/token` mitra (HRM: client `kel2_keuangan`); Keuangan meng-cache token sampai `expires_in` dan menukar ulang saat `401`. Credential client (`client_id`/`client_secret`) diisi lewat environment dan tidak disimpan di repo. Bila credential kosong, callback tetap diantrekan tetapi gagal dengan `last_error` dan masuk retry, bukan dikirim tanpa auth. Callback gagal tidak membatalkan transaksi; masuk antrean retry dengan key asli.
- **Token masuk**: mitra hanya memakai `Authorization: Bearer <token>` dari `POST /oauth/token` repo pemilik; header `X-API-Key` tidak diterima di repo mana pun. Token opaque disimpan penerbit sebagai hash SHA-256 di DB beserta `expires_at` dan scope client; token kedaluwarsa/tidak dikenal → `401`; scope kurang → `403`. Tidak ada refresh token dan tidak ada endpoint revokasi; client dinonaktifkan di DB penerbit untuk mencabut aksesnya. Masa transisi: selama PR pencabutan jalur lama di tiap repo belum merged, provider boleh dual-accept (token baru + jalur lama) dan konsumen yang sudah pindah tidak boleh kembali ke jalur lama; setelah PR pencabutan merged, jalur lama wajib `401`.
- **Jurnal**: endpoint jurnal bersifat read-only. Jurnal manual tidak ada pada kontrak ini; semua jurnal berasal dari transaksi.
- **Error**: `{"error": {"code": "...", "message": "...", "request_id": "..."}}`. `400` payload, `401`/`403` auth, `404` tidak ada, `409` konflik, `422` aturan bisnis.
- **Deklarasi OpenAPI**: di Keuangan, operasi mutasi menandai header `Idempotency-Key` sebagai wajib dan payload tidak valid dideklarasikan `400 PAYLOAD_INVALID`; `422` hanya muncul pada operasi yang memang punya kode aturan bisnis `422`. HRM mewajibkan header yang sama pada dua endpoint mitra (runtime `400 IDEMPOTENCY_KEY_REQUIRED`). CRM menegakkannya saat header dikirim (replay/`409`), dan SCM mendedupe berdasarkan `order_id`/`complaint_id` tanpa header. Endpoint stateless `credit-checks` dan `discounts/calculate` tidak mendeklarasikan header tersebut.
- **Status boundary**: `PaymentStatus = UNPAID | PARTIAL | PAID | FAILED`; `OrderStatus = DRAFT | CONFIRMED | IN_PRODUCTION | READY_TO_SHIP | SHIPPED | COMPLETED | CANCELLED`. `CANCELLED` bersifat terminal dan hanya dimiliki CRM; status ini tidak pernah dikirim sebagai callback ke modul lain. Status internal tiap modul tetap dan dipetakan sebagai berikut.

  | Objek | Status internal | Status boundary |
  |---|---|---|
  | Invoice (Keuangan) | `ISSUED`, `PARTIALLY_PAID`, `PAID` | `UNPAID`, `PARTIAL`, `PAID` |
  | Payroll batch (HRM/Keuangan) | HRM: `DRAFT`, `SENT_TO_FINANCE`, `PAID`; Keuangan: `POSTED`, `PAID` | `UNPAID`, `PAID`, `FAILED` |
  | Vendor bill (SCM/Keuangan) | `MATCHED`, `UNPAID`, `PAID` | `UNPAID`, `PAID` |

  `PARTIALLY_PAID` adalah status internal, bukan nilai callback; invoice memakai `PARTIAL`. `FAILED` dibaca dari data pembayaran, bukan status entitas. Callback payroll ke HRM menerima `REJECTED` sebagai alias `FAILED`; Keuangan hanya mengirim `UNPAID`/`PAID`. Rincian pemetaan juga ada di `HASIL-DISKUSI-FINAL.md` bagian 4.
- **Audit**: semua perubahan saldo/status dicatat; token tidak pernah disimpan di log.
- **Batasan demo**: three-way match eksak tanpa toleransi; invoice satu per SO; pembayaran vendor penuh per invoice; jurnal payroll memakai gross dengan utang PPh 21/BPJS, sedangkan pembayaran net dan remitansi dipisah.
- **DP**: wajib untuk customer baru atau SO > Rp 50.000.000, sebesar 30% dari total pesanan sebelum PPN; dihitung CRM dan dipotong Keuangan dari total invoice bruto apa adanya.
- **Pembatalan SO**: `POST /v1/sales-orders/{id}/cancel` menerima dua tahap dan hanya untuk status DRAFT/CONFIRMED; status lain → `409 INVALID_STATUS`. Tahap aman: belum ada DP, belum dikirim ke SCM, belum ada invoice → `CANCELLED` langsung. Tahap lanjut: sudah ada DP, belum dikirim ke SCM, belum ada invoice → CRM memanggil `POST /v1/customer-advance-refunds` lebih dulu, baru menandai `CANCELLED`; refund gagal → `409 REFUND_REQUIRED` dan status tidak berubah. Invoice yang sudah terbit → `409 INVOICE_EXISTS`; koreksi piutangnya memakai `POST /v1/credit-notes` dan tidak mengubah status SO. Sudah dikirim ke SCM → `409 PRODUCTION_STARTED` karena SCM tidak punya endpoint batal. Cancel pada SO yang sudah `CANCELLED` mengembalikan `200` tanpa memanggil refund lagi.
- **Approval anggaran**: budget tahunan per cost center disetujui manajemen. Reservasi otomatis `APPROVED` hanya bila nominal dalam sisa budget dan tidak melebihi cap per transaksi (material Rp250.000.000 per PO; gaji Rp100.000.000), selain itu `PENDING_APPROVAL` oleh manajer Keuangan. PO tidak boleh dipecah untuk menghindari cap. Pembayaran tetap maker-checker dan three-way match.

---

## 5. Peta cepat fitur ↔ diagram

| Fitur | Diagram |
|---|---|
| F1, F9 | `gambar-2-2-1-persetujuan-anggaran`, `gambar-2-6-4-anggaran-konsinyasi`, `gambar-2-6-5-status-close` |
| F2, F3, F6 | `gambar-2-4-1-limit-kredit`, `gambar-2-6-3-dp-credit-note` |
| F4, F5 | `gambar-2-4-2-invoice-pelunasan`, `gambar-2-4-3-pencatatan-pembayaran` |
| F7 | `gambar-2-1-2-erd`, `gambar-2-6-4-anggaran-konsinyasi` |
| F8 | `gambar-2-3-1-pembayaran-payroll` |
| F10, F11 | `gambar-2-5-1-kredensial-audit-log`, `gambar-2-5-2-audit-log` |
| Semua alur | `gambar-2-6-1-swimlane-end-to-end`, `gambar-2-6-2-peta-api` |

### 2.11 `POST /v1/budget-reservations` dan `POST /v1/material-budget-reservations`

```json
{"manpower_request_id":"MR-1","cost_center":"WH-01","period":"2026-11","headcount":10,"estimated_salary_minor":1000000,"currency":"IDR"}
```

```json
{"po_code":"PO-1","cost_center":"PRD-01","period":"2026-11","amount_minor":100000000,"currency":"IDR"}
```

Payload HRM juga boleh memuat `request_code`, `department_code`, `amount_minor`, `requester_system`, `position_title`, dan `reason`. `request_code`, jika ada, harus sama dengan `manpower_request_id`; `amount_minor`, jika ada, harus sama dengan `headcount * estimated_salary_minor`; selain itu `400 PAYLOAD_INVALID`. Nominal yang diposting tetap dihitung Keuangan dari `headcount * estimated_salary_minor`.

Respons `201`: `reservation_id`, `kind`, `status` (`APPROVED`/`PENDING_APPROVAL`), `amount_minor`, `remaining_minor`. Anggaran kurang → `422 BUDGET_INSUFFICIENT` tanpa reservasi. Key `budget-reservation:{manpower_request_id}` dan `material-budget:{po_code}`. Untuk `kind` `MATERIAL`, endpoint ini dan `POST /v1/purchase-orders` berbagi satu reservasi per `po_code`: pemanggilan kedua memakai reservasi yang ada bila nominalnya sama, dan menolak `409 RESERVATION_AMOUNT_MISMATCH` bila berbeda. Reservasi yang sudah dilepas (setelah vendor bill atau konsumsi) tidak bisa dipakai ulang.

Anggaran disimpan per `(cost_center, period)`. `GET /v1/budgets/{cost_center}/remaining?period=YYYY-MM` menghitung sisa untuk cost center dan periode itu; tanpa `period`, dijumlahkan seluruh periode. Periode tanpa baris anggaran → `404 BUDGET_NOT_FOUND`; cost center tidak ada → `404 COST_CENTER_NOT_FOUND`. Respons memuat `cost_center`, `period` bila dikirim, dan `remaining_minor`. `GET /v1/reports/budget` menerima `?period=YYYY-MM` dan mengembalikan map `budgets`; tanpa `period`, laporan mengagregasi seluruh periode.

### 2.12 `POST /v1/purchase-orders` dan `POST /v1/goods-receipts`

```json
{"po_code":"PO-1","supplier_code":"SUP-001","cost_center":"PRD-01","period":"2026-11","items":[{"item_code":"BRG-A","qty":1000,"unit_price_minor":100000}],"currency":"IDR"}
```

PO membentuk `MaterialBudgetReservation` dengan key `material-budget:{po_code}` dan key endpoint `purchase-order:{po_code}`. Bila reservasi untuk `po_code` itu sudah ada dengan nominal sama, PO memakainya; nominal berbeda → `409 RESERVATION_AMOUNT_MISMATCH`. GR memakai `gr_code`, `po_code`, `items`, `ownership` (`BUYER`/`SUPPLIER`), key `goods-receipt:{gr_code}`. PO tidak ada → `404 PO_NOT_FOUND`; data tidak cocok → `422 GOODS_RECEIPT_MISMATCH`.

**Komponen nominal `MaterialBudgetReservation`**: `amount_minor = Σ(qty × unit_price_minor)` seluruh baris PO, yaitu subtotal sebelum PPN; PPN 11% dan biaya lain tidak masuk reservasi. Karena itu `GET /v1/budgets/{cost_center}/remaining` dan `GET /v1/reports/budget` mengurangi sisa anggaran dengan angka yang sama. Reservasi dilepas **satu kali penuh** saat vendor bill `MATCHED` (atau saat konsumsi konsinyasi diakui); tidak ada pelepasan parsial per baris. Reservasi yang sudah dilepas tidak bisa dipakai ulang (`409 RESERVATION_EXISTS`).

Cermin PO/GR disimpan di database Keuangan (`scm_purchase_orders`, `scm_goods_receipts`), bukan lagi hanya di memori proses: vendor bill dan konsumsi untuk PO lama tetap bisa diproses setelah restart, dan kiriman ulang PO/GR dengan key asli memulihkan cermin yang hilang.

### 2.13 `POST /v1/vendor-bills`

Body: `supplier_invoice_no`, `po_code`, `gr_code`, `bill_date`, `items`, `currency`. *Three-way match* eksak kuantitas dan harga; selisih → `422 THREE_WAY_MATCH_FAILED`; GR konsinyasi → `422 CONSIGNMENT_REQUIRES_CONSUMPTION`; PO/GR tidak ada → `404 PO_OR_GR_NOT_FOUND`. Respons `201`: `bill_no`, `status` `MATCHED`, `subtotal_minor`, `ppn_minor`, `payable_minor`, `journal_entry_id`. Jurnal `Dr Persediaan / Dr PPN Masukan / Cr Utang Usaha`; reservasi bahan dilepas sekali; callback SCM `UNPAID` dengan key `vendor-bill:{bill_no}:created`.

### 2.14 `POST /v1/material-consumptions`

Body: `consumption_id`, `po_code`, `gr_code`, `item_code`, `qty`, `unit_price_minor`, `consumption_date`, `currency`. Hanya GR `ownership=SUPPLIER`, selain itu `422 NOT_CONSIGNMENT`. Respons `201`: `amount_minor`, `ppn_minor`, `payable_minor`, `hpp_minor`, `journal_entry_id`. Jurnal `Dr HPP / Dr PPN Masukan / Cr Utang Usaha`; key `material-consumption:{consumption_id}`.

### 2.15 `POST /v1/production-costs`

Body: `order_code`, `amount_minor`, `recorded_on`, `currency`. Respons `201`: `status` `RECORDED`. Key `production-cost:{order_code}`; duplikat → `409 PRODUCTION_COST_EXISTS`.

### 2.16 `POST /v1/vendor-debit-notes`

Body: `complaint_id`, `supplier_code`, `lot_no`, `issued_on`. Wajib ada CreditNote untuk `complaint_id`, selain itu `422 COMPLAINT_NOT_APPROVED`; nominal diambil dari `total_minor` CreditNote. Respons `201`: `debit_note_no`, `status` `ISSUED`, `amount_minor`. Callback SCM `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` dengan key `vendor-debit-note:{complaint_id}`.

### 2.17 `POST /v1/payroll-accruals` dan `GET /v1/payroll-accruals/{run_id}`

Payload kanonik dari HRM:

```json
{
  "payroll_run_id": "PAY-2026-11",
  "run_id": "PAY-2026-11",
  "batch_code": "PAY-2026-11",
  "period": "2026-11",
  "currency": "IDR",
  "total_net_minor": 80218841,
  "total_gross_minor": 85000000,
  "total_deductions_minor": 4781159,
  "lines": [
    {
      "employee_code": "EMP-001",
      "cost_center": "WH-01",
      "net_salary_minor": 80218841,
      "gross_salary_minor": 85000000,
      "tax_pph21_minor": 3000000,
      "bpjs_deduction_minor": 1781159
    }
  ]
}
```

Keuangan menerima dua bentuk:

- Bentuk lama: `payroll_run_id`, `total_minor`, dan baris `{cost_center, amount_minor}`.
- Bentuk HRM: `run_id`/`batch_code`/`payroll_run_id`, `total_net_minor`, dan baris karyawan dengan `cost_center` serta `net_salary_minor`.

`run_id`, `payroll_run_id`, dan `batch_code` harus merujuk nilai yang sama bila dikirim bersama. `total_minor` dan `total_net_minor` harus sama bila keduanya dikirim. Baris karyawan diagregasi per `cost_center`; jumlah seluruh baris setelah agregasi harus sama dengan total net, selain itu `422 PAYROLL_TOTAL_MISMATCH` tanpa jurnal.

Per baris, `net_salary_minor` atau `amount_minor` wajib (minimal satu; bila keduanya dikirim nilainya harus sama) dan nilainya harus lebih besar dari `0`. `tax_pph21_minor`, `bpjs_deduction_minor`, dan `absent_deduction_minor` opsional dan default `0`. `gross_salary_minor` opsional; bila kosong dihitung `net + PPh 21 + BPJS + potongan absen`. Bila gross tidak sama dengan jumlah itu → `400 PAYROLL_COMPONENT_MISMATCH`. Potongan absen (alpha/unpaid absence) mengurangi beban gaji: jurnal `Dr Beban Gaji` sebesar gross setelah potongan absen, bukan pendapatan denda. `total_gross_minor` adalah gross kontraktual termasuk absen, dan `total_deductions_minor` mencakup PPh 21 + BPJS + absen, bila dikirim harus sama dengan agregat baris; selisih → `400 PAYROLL_GROSS_MISMATCH` atau `400 PAYROLL_DEDUCTION_MISMATCH`.

Respons `201`: `run_id`, `status` `POSTED`, `period`, `total_minor` (net), `gross_minor`, `pph21_minor`, `bpjs_minor`, `paid_minor` (`0`), `payment_status` `UNPAID`, `finance_ref` (`FIN-{run_id}`), `journal_entry_id`. Jurnal `Dr Beban Gaji` sebesar gross per cost center, `Cr Utang Gaji` sebesar net, `Cr Utang PPh 21`, dan `Cr Utang BPJS`. `BudgetReservation` gaji untuk cost center+periode dilepas sekali. Key `payroll-accrual:{payroll_run_id}:{period}`.

`GET /v1/payroll-accruals/{run_id}` mengembalikan `run_id`, `status` (`POSTED`/`PAID`), `period`, `total_minor`, `gross_minor`, `pph21_minor`, `bpjs_minor`, `paid_minor`, `paid_pph21_minor`, `paid_bpjs_minor`, `pph21_remaining_minor`, `bpjs_remaining_minor`, `payment_status` (`UNPAID`/`PAID`), `finance_ref`, dan `journal_entry_id`; tidak ada → `404 PAYROLL_NOT_FOUND`. `payment_status` hanya untuk net dan bernilai `PAID` bila `paid_minor >= total_minor`. Pembayaran `PAYROLL` lalu approval mengirim callback ke HRM; remitansi PPh 21/BPJS memakai `POST /v1/payments` dengan `reference_type` `PAYROLL_PPH21`/`PAYROLL_BPJS`, `reference_id` `run_id`, lalu approval memposting `Dr Utang PPh 21`/`Dr Utang BPJS / Cr Kas`.

### 2.18 `POST /v1/discounts/calculate`

Dipakai CRM saat menyimpan atau mempratinjau quotation. Endpoint ini murni kalkulasi, tidak menyimpan data, dan tidak memerlukan `Idempotency-Key`.

```json
{
  "customer_id": "CUST-001",
  "customer_type": "B2B",
  "items": [
    {"product_id": "OIL-001", "quantity": 100, "unit_price_minor": 45000}
  ]
}
```

Respons `200`:

```json
{
  "items": [
    {"product_id": "OIL-001", "discount_percent": 5}
  ]
}
```

Aturan diskon:

- Kuantitas `>= 500` per baris: `10` persen.
- Kuantitas `>= 100` dan `< 500`: `5` persen.
- Kuantitas `< 100`: `0` persen.
- Persen berupa bilangan bulat `0..100`, tidak bertumpuk, dan berlaku untuk semua `customer_type` pada simulasi ini.
- Keuangan tidak menyimpan quotation, produk, atau hasil diskon. CRM yang menghitung `line_total` dan mengirim harga bersih pada `POST /v1/invoices`.
- `product_id` duplikat dalam satu request → `400 DUPLICATE_PRODUCT`. Payload tidak valid → `400 PAYLOAD_INVALID`; scope salah → `403`. Bearer token CRM pemanggil wajib punya scope `ar:write`.

### 2.19 `GET /v1/journal-entries` dan `GET /v1/journal-entries/{entry_id}`

Endpoint baca-only untuk jurnal. Tidak ada jurnal manual pada kontrak ini.

`GET /v1/journal-entries` menerima query:

| Query | Wajib | Keterangan |
|---|---|---|
| `period` | tidak | Format `YYYY-MM`; tanpa query berarti semua periode |
| `account` | tidak | Nama akun persis; entri yang memiliki baris akun itu ikut |
| `limit` | tidak | `1..200`, default `50` |
| `offset` | tidak | `>= 0`, default `0` |

Respons `200`:

```json
{
  "entries": [
    {
      "entry_id": 1,
      "period": "2026-11",
      "posted_on": "2026-11-15",
      "memo": "Invoice INV-SO-1001 untuk CUST-01",
      "lines": [
        {"account": "Piutang", "debit_minor": 11100000, "credit_minor": 0},
        {"account": "Pendapatan", "debit_minor": 0, "credit_minor": 10000000},
        {"account": "PPN Keluar", "debit_minor": 0, "credit_minor": 1100000}
      ],
      "debit_minor": 11100000,
      "credit_minor": 11100000
    }
  ],
  "total": 1,
  "limit": 50,
  "offset": 0
}
```

`GET /v1/journal-entries/{entry_id}` mengembalikan satu objek entri yang sama; tidak ada → `404 JOURNAL_ENTRY_NOT_FOUND`. Kedua endpoint memakai scope `internal:write`; periode tidak valid → `400 PERIOD_INVALID`.

### 2.20 Gerbang approval manual (202)

Semua mutasi uang lintas divisi dari CRM/SCM/HRM wajib persetujuan manual Keuangan sebelum posting. Bila jenisnya digerbang, endpoint tidak langsung memposting: endpoint membalas `202` dan permintaan masuk antrean; posting asli baru dieksekusi setelah disetujui. Jenis yang tidak digerbang tetap memposting langsung seperti sebelumnya.

| Kind | Endpoint pemicu | Mitra pemilik (penerima callback) |
|---|---|---|
| `INVOICE` | `POST /v1/invoices` | CRM |
| `CREDIT_NOTE` | `POST /v1/credit-notes` | CRM |
| `CUSTOMER_ADVANCE` | `POST /v1/customer-advances` | CRM |
| `CUSTOMER_ADVANCE_REFUND` | `POST /v1/customer-advance-refunds` | CRM |
| `VENDOR_BILL` | `POST /v1/vendor-bills` | SCM |
| `VENDOR_DEBIT_NOTE` | `POST /v1/vendor-debit-notes` | SCM |
| `PURCHASE_ORDER` | `POST /v1/purchase-orders` | SCM |
| `MATERIAL_BUDGET_RESERVATION` | `POST /v1/material-budget-reservations` (dan reservasi yang dibentuk `POST /v1/purchase-orders`) | SCM |
| `MATERIAL_CONSUMPTION` | `POST /v1/material-consumptions` | SCM |
| `PRODUCTION_COST` | `POST /v1/production-costs` | SCM |
| `PAYROLL_ACCRUAL` | `POST /v1/payroll-accruals` | HRM |
| `BUDGET_RESERVATION` | `POST /v1/budget-reservations` | HRM |

Di luar gerbang: `POST /v1/credit-checks` dan `POST /v1/discounts/calculate` (stateless, tanpa efek uang); `POST /v1/payments*` (maker–checker terpisah, D08); `POST /v1/goods-receipts` tidak digerbang karena GR tidak memicu utang — PO yang mengikat komitmen. Endpoint baca lain juga tidak digerbang.

Untuk demo, `MANUAL_APPROVAL_KINDS=ALL` di Keuangan direkomendasikan: setiap mutasi uang dari CRM/SCM/HRM masuk antrean yang terlihat di dashboard Keuangan (`GET /v1/approvals`, halaman Persetujuan), keputusan posting asli dikembalikan ke mitra pemilik `kind` lewat `POST /api/v1/external/approvals/{id}` — keberhasilan alur terlihat di web tanpa membaca log backend. Tanpa gerbang, endpoint mitra memposting langsung dan tidak ada jejak visual di Keuangan.

Respons `202` saat permintaan masuk antrean (body persis `_body(..., with_request=False)` di `Keuangan-Manufaktur/src/features/approval/repository.py`; perhatikan field `request` tidak ikut pada respons 202):

```json
{
  "approval_id": 1,
  "kind": "INVOICE",
  "kind_label": "Invoice penjualan",
  "target": "CRM",
  "status": "PENDING",
  "requester": "crm-kel7",
  "reference": "SO-1001",
  "amount_minor": 11100000,
  "currency": "IDR",
  "submitted_at": "2026-12-06T08:46:18Z",
  "decided_by": null,
  "decided_at": null,
  "reason": null,
  "result": null,
  "status_url": "/v1/approvals/1"
}
```

Kiriman ulang dengan `Idempotency-Key` dan payload yang sama mengembalikan status terakhir permintaan itu: masih `PENDING` → `202` dengan body yang sama; sudah `APPROVED` → respons posting asli. Key yang sama dengan payload berbeda → `409 IDEMPOTENCY_CONFLICT`, selama attempt terakhir belum `REJECTED`.

Pengajuan ulang sesudah `REJECTED` memakai `Idempotency-Key` yang sama: Keuangan membuat baris approval baru (attempt berikutnya) untuk key itu dan membalas `202` baru. Alasan penolakan attempt sebelumnya tetap tersimpan di barisnya dan di callback keputusan. Aturan `409` untuk payload berbeda tidak berlaku terhadap attempt yang sudah `REJECTED`, sehingga payload boleh diperbaiki pada pengajuan ulang. Pengajuan ulang adalah tindakan eksplisit pemanggil (petugas mengirim ulang), bukan retry otomatis dari antrean callback.

- **Disetujui**: posting asli dieksekusi dengan payload yang tersimpan, hasilnya disimpan sebagai `result`, lalu callback keputusan dikirim ke mitra pemilik `kind`.
- **Ditolak**: tidak ada posting sama sekali; callback keputusan tetap dikirim dengan `reason` penolakan.

Callback keputusan memakai `POST /api/v1/external/approvals/{id}` pada mitra pemilik `kind` dengan `Idempotency-Key: approval:{id}:{status}` dan payload persis `_enqueue_decision`:

```json
{
  "approval_id": 1,
  "kind": "INVOICE",
  "reference": "SO-1001",
  "status": "APPROVED",
  "reason": null,
  "decided_by": "finance-manager",
  "decided_at": "2026-12-06T09:00:00Z",
  "result": {}
}
```

`result` adalah respons posting asli bila disetujui, `null` bila ditolak. Gerbang nominal tidak berubah: budget preset per `(cost_center, period)` tetap menolak `422 BUDGET_INSUFFICIENT` di luar sisa anggaran, dan cap auto-approval per transaksi tetap tercatat (§4, `Approval anggaran`), tetapi keduanya tidak menggantikan approval manual ini.
