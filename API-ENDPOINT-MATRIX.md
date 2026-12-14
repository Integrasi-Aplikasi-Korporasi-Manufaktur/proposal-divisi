# Matriks Endpoint API — Empat Divisi

PT Panata Jaya Mandiri · Integrasi Aplikasi Korporasi · 2026-11-30

Dokumen ini adalah ringkasan turunan dari `HASIL-DISKUSI-FINAL.md`, `API-CONTRACT.md`, `SINKRONISASI-4-DIVISI.md`, dan transkrip `proposal-final/*.md`. Dokumen ini **bukan sumber kebenaran**: untuk kontrak atau keputusan, rujuk ke `HASIL-DISKUSI-FINAL.md` dan `API-CONTRACT.md`. Semua alur adalah asumsi simulasi praktikum, bukan klaim atas proses aktual dan bukan klaim kesiapan produksi.

---

## Tabel A — Resource × 4 divisi

Kolom divisi memuat method + path yang dipakai pada PDF final divisi itu. Penanda `(stale)` berarti path di PDF berbeda dengan final kanonik; `—` berarti tidak ada path untuk resource itu di PDF bersangkutan.

| Resource | Final kanonik | CRM | SCM | HRM | Keuangan | Internal/callback | Status |
|---|---|---|---|---|---|---|---|
| Credit check | `POST /v1/credit-checks` | `POST /credit-check` (stale) | — | — | `POST /v1/credit-checks` | — | Final |
| Discount calculation | `POST /v1/discounts/calculate` | `POST /v1/discounts/calculate` | — | — | `POST /v1/discounts/calculate` | — | Final |
| Customer advance | `POST /v1/customer-advances` | — | — | — | `POST /v1/customer-advances` | — | Final |
| Customer advance refund | `POST /v1/customer-advance-refunds` | — | — | — | `POST /v1/customer-advance-refunds` | — | Final (hanya untuk DP `OPEN`; DP `APPLIED` → `422 ADVANCE_ALREADY_APPLIED`) |
| Invoice | `POST /v1/invoices` | `POST /invoices` (stale) | — | — | `POST /v1/invoices` | `POST /api/v1/external/invoices/{invoice_no}/payment-callback`; `PATCH /sales-orders/{id}/status` | Final |
| Credit note | `POST /v1/credit-notes` | — | — | — | `POST /v1/credit-notes` | — | Final |
| Vendor debit note | `POST /v1/vendor-debit-notes` | — | — | — | `POST /v1/vendor-debit-notes` | `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` | Final |
| Purchase order | `POST /v1/purchase-orders` | — | `POST /api/finance/purchase-requests` (stale) | — | `POST /v1/purchase-orders` | — | Final |
| Goods receipt | `POST /v1/goods-receipts` | — | — | — | `POST /v1/goods-receipts` | — | Final |
| Vendor bill | `POST /v1/vendor-bills` | — | `POST /api/finance/supplier-bills` (stale) | — | `POST /v1/vendor-bills` | `POST /api/v1/external/vendor-bills/{bill_no}/status` | Final |
| Material budget reservation | `POST /v1/material-budget-reservations` | — | — | — | `POST /v1/material-budget-reservations` | — | Final (SCM via `POST /v1/purchase-orders`) |
| Material consumption | `POST /v1/material-consumptions` | — | — | — | `POST /v1/material-consumptions` | — | Final |
| Production cost | `POST /v1/production-costs` | — | — | — | `POST /v1/production-costs` | — | Final |
| Budget reservation HRM | `POST /v1/budget-reservations` | — | — | — | `POST /v1/budget-reservations` | — | Final |
| Payroll accrual | `POST /v1/payroll-accruals` | — | — | — | `POST /v1/payroll-accruals` | `POST /api/v1/external/payroll/{batch_code}/payment-callback` | Final |
| Payroll status | `GET /v1/payroll-accruals/{run_id}` | — | — | — | — | `GET /v1/payroll-accruals/{run_id}` | Final |
| Sisa anggaran | `GET /v1/budgets/{cost_center}/remaining` | — | — | — | — | `GET /v1/reports/budget`; dipanggil SCM sebelum `POST /v1/purchase-orders` | Final |
| Laporan aging | `GET /v1/reports/aging` | — | — | — | — | `GET /v1/reports/aging` | Final |
| Quality complaint | `POST /v1/scm/quality-complaints`, `GET /v1/scm/quality-complaints/{id}` | `POST /quality-complaints` | — | — | — | callback `PATCH /v1/crm/complaints/{id}/status` | Final |
| Quality complaint callback | `PATCH /v1/crm/complaints/{id}/status` | — (CRM hanya melayani `/v1/crm/complaints/{id}/status` untuk SCM; `PATCH /complaints/{id}` tanpa prefix adalah ubah status/prioritas oleh staf CRM, bukan callback) | — | — | — | — | Final |
| Production request | `POST /v1/scm/production-requests`, `GET /v1/scm/production-requests/{id}` | `POST /production-requests`, `GET /production-requests/{id}` | `POST /api/scm/production-requests` (stale) | — | — | — | Final |
| Product catalog | `GET /v1/scm/products`, `GET /v1/scm/products/{id}` | — | — | — | — | dipanggil CRM | Final |
| Customer detail (compat) | `GET /customers/{customer_ref}` | `GET /customers/{customer_ref}` | — | — | — | belum ada pemanggil; wajib Bearer token modul pemanggil | Final |
| Sales order detail (compat) | `GET /sales-orders/{order_id}` | `GET /sales-orders/{order_id}` | — | — | — | belum ada pemanggil; wajib Bearer token modul pemanggil | Final |
| Sales order status | `PATCH /sales-orders/{id}/status` | `PATCH /sales-orders/{id}/status`; alias `/v1/sales-orders/{id}/status`, `/v1/crm/orders/{id}/status` | — | — | — | dipanggil Keuangan; SCM memakai `/v1/crm/orders/{id}/status` | Final (key per transisi `sales-order-status:{sales_order_id}:{STATUS}`; key sama hanya untuk retry transisi yang sama) |
| Sales order cancellation | `POST /v1/sales-orders/{id}/cancel` | `POST /v1/sales-orders/{id}/cancel` | — | — | — | — | Final (tahap aman langsung `CANCELLED`; tahap lanjut ber-DP memanggil `POST /v1/customer-advance-refunds`; ber-invoice `409 INVOICE_EXISTS`, sudah dikirim ke SCM `409 PRODUCTION_STARTED`) |
| Manual approval (D18) | `POST /api/v1/external/approvals/{id}` | — | — | — | — | callback Keuangan → CRM/SCM/HRM pemilik `kind` | Final (12 kind mutasi uang lintas divisi digerbang: endpoint pemicu membalas `202 PENDING` berisi `approval_id`; approve → posting asli + callback, reject → tanpa posting; `credit-checks`/`discounts/calculate`/`payments*`/GR di luar gerbang) |
| Employee directory | `GET /api/v1/external/employees`, `GET /api/v1/external/employees/{employee_code}` | — | — | `GET /api/v1/external/employees` | — | daftar dipanggil CRM, SCM; `GET .../employees/{employee_code}` belum ada pemanggil (HRM mengimplementasikan; CRM/SCM memakai daftar) | Final |
| Manpower request | `POST`, `GET` `/api/v1/external/manpower-requests` | — | — | `POST`, `GET` `/api/v1/external/manpower-requests` | — | dipanggil CRM, SCM | Final |
| Manpower status | — | `PATCH /v1/manpower-requests/{request_code}/status` | — | — | — | belum ada pemanggil (HRM membaca status lewat GET miliknya) | Final |
| Sales commission | `GET /v1/sales/komisi` | `GET /v1/sales/komisi` | — | — | — | dipanggil HRM | Final |
| Overtime log | `GET /v1/operasional/lembur` | — | `GET /v1/operasional/lembur` | — | — | dipanggil HRM | Final |
| Dashboard Keuangan | `GET /v1/dashboard` | — | — | — | — | dipanggil HRM (scope `dashboard:read`); permukaan ekstra lintas divisi | Final |

Transkrip HRM tidak mencantumkan path konkret; path aktual HRM, CRM, dan SCM untuk integrasi non-Keuangan didokumentasikan di `API-CONTRACT.md` §3.1. Transkrip Keuangan sudah memakai path final untuk endpoint yang di-serve, tetapi tidak merinci `GET /v1/payroll-accruals/{run_id}`, `GET /v1/budgets/{cost_center}/remaining`, dan `GET /v1/reports/aging` pada tabel endpointnya.

---

## Tabel B — Endpoint Keuangan dan callback ke mitra

| Endpoint | Method | Pemanggil | Penerima | Key | Fungsi |
|---|---|---|---|---|---|
| `/oauth/token` | POST | semua mitra | Keuangan | — | Tukar kredensial demo menjadi token |
| `/v1/discounts/calculate` | POST | CRM (scope `ar:write`) | Keuangan | — | Hitung diskon quotation per item (stateless, di luar gerbang approval manual) |
| `/v1/journal-entries` | GET | internal | Keuangan | — | Daftar jurnal dengan filter periode/akun |
| `/v1/journal-entries/{entry_id}` | GET | internal | Keuangan | — | Detail satu jurnal |
| `/v1/vendor-debit-notes` | POST | SCM | Keuangan | `vendor-debit-note:{complaint_id}` | Terbitkan klaim balik `VendorDebitNote`; callback ke SCM lewat baris berikut |
| `/v1/payments` | POST | internal (maker) | Keuangan | `payment:{reference_type}:{reference_id}:{seq}` | Buat pembayaran |
| `/v1/payments/{payment_id}/approve` | POST | internal (checker) | Keuangan | `payment-approve:{payment_id}` | Setujui pembayaran |
| `/v1/periods/{period}/close` | POST | internal | Keuangan | — (tanpa key) | Tutup buku periode |
| `/v1/periods/{period}/reopen` | POST | internal | Keuangan | — | Buka buku dengan `approval_ref` |
| `/v1/reports/profit-loss` | GET | internal | Keuangan | — | Laba rugi dari jurnal |
| `/v1/reports/balance-sheet` | GET | internal | Keuangan | — | Neraca dari jurnal |
| `/v1/reports/aging` | GET | CRM (scope `ar:write`) | Keuangan | — | Ringkasan per customer per bucket |
| `/v1/reports/budget` | GET | SCM | Keuangan | — | Sisa anggaran per cost center |
| `/v1/payroll-accruals/{run_id}` | GET | HRM | Keuangan | — | Cek status accrual |
| `/v1/dashboard` | GET | HRM (scope `dashboard:read`) | Keuangan | — | Ringkasan dashboard Keuangan; permukaan ekstra lintas divisi |
| `/v1/budgets/{cost_center}/remaining` | GET | SCM, HRM | Keuangan | — | Sisa anggaran untuk blokir pengiriman |
| `/api/v1/external/payroll/{batch_code}/payment-callback` | POST | Keuangan | HRM | `payroll-payment:{payment_id}` | Kirim `PaymentStatus` payroll |
| `/sales-orders/{id}/status` | PATCH | Keuangan | CRM | `sales-order-status:{sales_order_id}:{status}` | Ubah status menjadi `COMPLETED` saat invoice lunas; key per transisi |
| `/api/v1/external/invoices/{invoice_no}/payment-callback` | POST | Keuangan | CRM | `invoice:{sales_order_id}:created` atau `invoice:{sales_order_id}:payment:{payment_id}` | Kirim `PaymentStatus` invoice |
| `/api/v1/external/vendor-bills/{bill_no}/status` | POST | Keuangan | SCM | `vendor-bill:{bill_no}:created` atau `vendor-bill:{bill_no}:payment:{payment_id}` | Kirim status pelunasan tagihan |
| `/api/v1/external/vendor-debit-notes/{debit_note_no}` | POST | Keuangan | SCM | `vendor-debit-note:{complaint_id}` | Kirim klaim balik `VendorDebitNote` |
| `/api/v1/external/approvals/{id}` | POST | Keuangan | CRM, SCM, HRM (mitra pemilik `kind`) | `approval:{id}:{status}` | Callback keputusan gerbang approval manual (D18) |

Untuk callback, key harus unik per peristiwa: `invoice:{sales_order_id}:created` atau `invoice:{sales_order_id}:payment:{payment_id}` untuk invoice, `payroll-payment:{payment_id}` untuk payroll, dan `vendor-bill:{bill_no}:created` atau `vendor-bill:{bill_no}:payment:{payment_id}` untuk vendor bill. Key yang sama tidak boleh dipakai untuk dua event dengan payload berbeda. `PATCH /sales-orders/{id}/status` memakai key per transisi `sales-order-status:{sales_order_id}:{status}` (`{status}` = status boundary yang dikirim: `MATERIAL_READY`/`PRODUCED`/`SHIPPED`/`COMPLETED`); key sama hanya untuk retry transisi yang sama. Path `/sales-orders/{id}/status` sengaja tanpa `/v1` karena itu path milik CRM. Catatan implementasi: PATCH diantrekan setiap invoice mencapai `PAID`, setelah payment-callback; CRM menolak `409` bila order belum `SHIPPED` atau `invoice_id` belum tercatat, dan antrean me-retry. Keuangan memakai Bearer token dari client OAuth-nya yang terdaftar di CRM agar dikenali sebagai modul `FINANCE`. Segmen `{batch_code}` pada callback HRM diisi nilai `run_id`/`payroll_run_id` yang sama. Callback keputusan approval manual (D18) memakai key `approval:{id}:{status}`.

---

## Tabel C — Idempotency key

| No | Peristiwa | Idempotency-Key | Endpoint terkait |
|---:|---|---|---|
| 1 | Reservasi gaji | `budget-reservation:{manpower_request_id}` | `POST /v1/budget-reservations` |
| 2 | Reservasi bahan | `material-budget:{po_code}` | `POST /v1/material-budget-reservations` |
| 3 | Credit check | `credit-check:{sales_order_id}` (opsional; endpoint stateless) | `POST /v1/credit-checks` |
| 4 | Customer advance (DP) | `customer-advance:{sales_order_id}` | `POST /v1/customer-advances` |
| 4a | Refund customer advance | `customer-advance-refund:{sales_order_id}` | `POST /v1/customer-advance-refunds` |
| 5 | Invoice | `invoice:{sales_order_id}` | `POST /v1/invoices` |
| 6 | Credit note | `credit-note:{complaint_id}` | `POST /v1/credit-notes` |
| 7 | Vendor debit note (served Keuangan) | `vendor-debit-note:{complaint_id}` | `POST /v1/vendor-debit-notes` |
| 7a | Callback vendor debit note (Keuangan → SCM) | `vendor-debit-note:{complaint_id}` | `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` |
| 8 | Purchase order | `purchase-order:{po_code}` | `POST /v1/purchase-orders` |
| 9 | Goods receipt | `goods-receipt:{gr_code}` | `POST /v1/goods-receipts` |
| 10 | Vendor bill | `vendor-bill:{supplier_invoice_no}` | `POST /v1/vendor-bills` |
| 11 | Material consumption | `material-consumption:{consumption_id}` | `POST /v1/material-consumptions` |
| 12 | Production cost | `production-cost:{order_code}` | `POST /v1/production-costs` |
| 13 | Payroll accrual | `payroll-accrual:{payroll_run_id}:{period}` | `POST /v1/payroll-accruals` |
| 14 | Pembayaran | `payment:{reference_type}:{reference_id}:{seq}` | `POST /v1/payments` |
| 15 | Persetujuan pembayaran | `payment-approve:{payment_id}` | `POST /v1/payments/{payment_id}/approve` |
| 16 | Period close | — (tanpa key) | `POST /v1/periods/{period}/close` |
| 17 | Status sales order | `sales-order-status:{sales_order_id}:{status}` | `PATCH /sales-orders/{id}/status` |
| 18 | Callback invoice — invoice terbit/DP dipakai | `invoice:{sales_order_id}:created` | `POST /api/v1/external/invoices/{invoice_no}/payment-callback` |
| 19 | Callback invoice — pembayaran | `invoice:{sales_order_id}:payment:{payment_id}` | `POST /api/v1/external/invoices/{invoice_no}/payment-callback` |
| 20 | Callback payroll — pembayaran | `payroll-payment:{payment_id}` | `POST /api/v1/external/payroll/{batch_code}/payment-callback` |
| 21 | Callback vendor bill — bill dibuat | `vendor-bill:{bill_no}:created` | `POST /api/v1/external/vendor-bills/{bill_no}/status` |
| 22 | Callback vendor bill — pelunasan | `vendor-bill:{bill_no}:payment:{payment_id}` | `POST /api/v1/external/vendor-bills/{bill_no}/status` |
| 23 | Permintaan tenaga kerja | `manpower-request:{request_code}` | `POST /api/v1/external/manpower-requests` |
| 24 | Production request | `production-request:{sales_order_id}` | `POST /v1/scm/production-requests` |
| 25 | Quality complaint | `quality-complaint:{complaint_id}` | `POST /v1/scm/quality-complaints` |
| 26 | Callback keputusan approval manual | `approval:{approval_id}:{status}` | `POST /api/v1/external/approvals/{id}` (CRM, SCM, HRM) |

Aturan: key sama + payload sama menghasilkan response lama; key sama + payload beda ditolak `409`. Callback yang gagal masuk antrean retry dengan key asli. Pengecualian aktual: SCM tidak menegakkan header `Idempotency-Key` pada `production-requests`/`quality-complaints` (dedupe berdasarkan `order_id`/`complaint_id` di body, tanpa `409`), dan key `manpower-request` memakai identifier pemanggil (CRM: `request_code` CRM; SCM: id internal SCM).

---

## Tabel D — Pemetaan status

| Objek | Status internal | Status boundary | Catatan |
|---|---|---|---|
| Invoice (Keuangan) | `ISSUED → PARTIALLY_PAID → PAID` | `UNPAID → PARTIAL → PAID` | Callback wajib memakai `PARTIAL`, bukan `PARTIALLY_PAID`; `OVERDUE` dihitung saat dibaca |
| Payroll batch (HRM) | `DRAFT → SENT_TO_FINANCE → PAID` | `UNPAID → PAID / FAILED` | Transisi awal oleh HRM, pelunasan oleh Keuangan; skema callback menerima `REJECTED` sebagai alias `FAILED` |
| Payroll (Keuangan) | `POSTED → PAID` | `UNPAID → PAID / FAILED` | `FAILED` dibaca dari data pembayaran, bukan status entitas; `FAILED` tidak mengubah `POSTED` |
| Vendor bill (SCM/Keuangan) | `MATCHED → UNPAID → PAID` | `UNPAID → PAID` | Transisi oleh Keuangan |
| Sales order (CRM) | `DRAFT → CONFIRMED → DIPRODUKSI → SIAP_KIRIM → DIKIRIM → SELESAI`; `DIBATALKAN` terminal | `DRAFT → CONFIRMED → IN_PRODUCTION → READY_TO_SHIP → SHIPPED → COMPLETED`; `CANCELLED` terminal | CRM (`DRAFT`, `CONFIRMED`, `CANCELLED`), SCM (`IN_PRODUCTION`, `READY_TO_SHIP`, `SHIPPED`), Keuangan (`COMPLETED`); `CANCELLED` tidak pernah dikirim sebagai callback |
| Komplain (CRM/SCM) | `BARU → DIPROSES → PENGGANTIAN_DIKIRIM → SELESAI` | tidak ada enum uang | CRM membuka, SCM menutup lewat `PATCH /v1/crm/complaints/{id}/status` |

Status internal tiap modul tidak diganti. Nilai yang dibawa callback selalu memakai enum boundary.

---

## Tabel E — Identifier payroll

`run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama; yang berbeda hanya tempat pemakaiannya.

| Identifier | Nilai contoh (demo) | Dipakai di | Keterangan |
|---|---|---|---|
| `run_id` | `PAY-2026-11` | `GET /v1/payroll-accruals/{run_id}` | Parameter path pada pengecekan status accrual |
| `payroll_run_id` | `PAY-2026-11` | `payroll-accrual:{payroll_run_id}:{period}` | Penanda peristiwa pada idempotency key saat `POST /v1/payroll-accruals` |
| `batch_code` | `PAY-2026-11` | `POST /api/v1/external/payroll/{batch_code}/payment-callback` | Penanda batch pada callback Keuangan ke HRM |
| Narasi HRM | `PAY-2026-11` | teks proposal HRM ("rekap payroll", "status pembayaran gaji") | Transkrip HRM belum menetapkan nama field; ketiga identifier di atas merujuk nilai bisnis yang sama |

---

## Item terbuka

Tidak ada item terbuka lagi. Dua item yang dulu terbuka sudah final di `API-CONTRACT.md`: pembatalan sales order tahap lanjut (refund DP lewat `POST /v1/customer-advance-refunds`, koreksi invoice lewat `POST /v1/credit-notes`) dan komponen nominal `MaterialBudgetReservation` (subtotal PO sebelum PPN, dilepas satu kali penuh saat vendor bill `MATCHED`). Cermin PO/GR kini durabel di tabel Keuangan.

Path SCM tetap final dan diimplementasikan — `POST /v1/scm/production-requests` (payload per sales order: `order_id` + `items`), `POST /v1/scm/quality-complaints`, `PATCH /v1/crm/complaints/{id}/status`, dan `GET /v1/operasional/lembur`.
