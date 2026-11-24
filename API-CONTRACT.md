# Kontrak API Keuangan — Versi Proposal

PT Panata Jaya Mandiri · Integrasi Aplikasi Korporasi · 2026-11-20

Dokumen ini merangkum **apa yang bisa dilakukan modul Keuangan** dan **endpoint yang dipakai** sebelum kode ditulis. Sumber keputusan: `HASIL-DISKUSI-FINAL.md`. Semua alur adalah asumsi simulasi praktikum. Ini bukan klaim kesiapan produksi.

---

## 1. Keuangan bisa apa

| No | Kemampuan | Dipicu oleh | Hasil |
|---|---|---|---|
| F1 | Menilai anggaran rekrutmen dan bahan baku | HRM, SCM | Keputusan disetujui/ditolak, nomor referensi, sisa anggaran |
| F2 | Mengecek limit kredit | CRM | `APPROVED`/`REJECTED`, sisa limit; dicek ulang saat invoice |
| F3 | Menerima uang muka customer | CRM | `CustomerAdvance` sebagai liabilitas, dipotong saat invoice |
| F4 | Menerbitkan invoice penjualan | CRM saat SO `SHIPPED` | Invoice + PPN 11%, jatuh tempo, piutang, HPP |
| F5 | Menerima pembayaran customer | Staf Keuangan | Alokasi jatuh tempo terdekat; status internal `PARTIALLY_PAID`/`PAID` (boundary `PARTIAL`/`PAID`) |
| F6 | Menerbitkan credit note dan vendor debit note | CRM lewat tiket komplain | Piutang berkurang, klaim balik ke supplier |
| F7 | Mencatat utang vendor dan HPP | SCM lewat PO, GR, konsumsi | Three-way match, utang, HPP, status pembayaran |
| F8 | Memproses payroll | HRM lewat `PayrollAccrual` | Jurnal beban dan utang gaji, pembayaran, `PaymentStatus` |
| F9 | Mengunci periode dan menyetujui pembayaran | Staf dan manager Keuangan | `PERIOD_CLOSED`, maker–checker, approval bertingkat |
| F10 | Menyediakan laporan dan ringkasan | Staf, CRM, SCM | Laba rugi, neraca, `aging`, sisa anggaran |
| F11 | Mengamankan dan mencatat integrasi | Semua mitra | Token demo, `X-Request-ID`, *audit log* append-only tanpa token |

---

## 2. Endpoint yang di-serve Keuangan

Semua path di bawah berada di belakang `Authorization: Bearer <token>` kecuali `/oauth/token`.

| Method | Path | Pemanggil | Fungsi | Idempotency-Key |
|---|---|---|---|---|
| POST | `/oauth/token` | semua mitra | Tukar client ID/secret demo jadi token | — |
| POST | `/v1/budget-reservations` | HRM | Reservasi komitmen gaji per cost center dan periode | `budget-reservation:{manpower_request_id}` |
| POST | `/v1/material-budget-reservations` | SCM | Reservasi anggaran bahan saat PO dibuat | `material-budget:{po_code}` |
| POST | `/v1/credit-checks` | CRM | Hitung `exposure = invoice belum lunas + nilai SO baru` | `credit-check:{sales_order_id}` |
| POST | `/v1/customer-advances` | CRM | Catat DP sebagai liabilitas | `customer-advance:{sales_order_id}` |
| POST | `/v1/invoices` | CRM | Terbitkan invoice saat SO `SHIPPED` | `invoice:{sales_order_id}` |
| POST | `/v1/credit-notes` | CRM | Potong piutang dari komplain kualitas | `credit-note:{complaint_id}` |
| POST | `/v1/purchase-orders` | SCM | Kirim PO sebagai dasar three-way match | `purchase-order:{po_code}` |
| POST | `/v1/goods-receipts` | SCM | Kirim GR, harga, lot, dan kepemilikan stok | `goods-receipt:{gr_code}` |
| POST | `/v1/vendor-bills` | SCM | Ajukan tagihan supplier | `vendor-bill:{supplier_invoice_no}` |
| POST | `/v1/material-consumptions` | SCM | Titik utang dan HPP untuk konsinyasi | `material-consumption:{consumption_id}` |
| POST | `/v1/production-costs` | SCM | Biaya produksi per order | `production-cost:{order_code}` |
| POST | `/v1/payroll-accruals` | HRM | Posting beban gaji per cost center | `payroll-accrual:{payroll_run_id}:{period}` |
| GET | `/v1/payroll-accruals/{run_id}` | HRM | Cek status accrual | — |
| GET | `/v1/budgets/{cost_center}/remaining` | HRM, SCM | Sisa anggaran per cost center | — |
| POST | `/v1/payments` | internal (maker) | Buat pembayaran vendor/payroll/customer | `payment:{reference_type}:{reference_id}` |
| POST | `/v1/payments/{id}/approve` | internal (checker) | Setujui pembayaran | `payment-approve:{payment_id}` |
| POST | `/v1/periods/{period}/close` | internal | Tutup buku setelah tanggal 5 | `period-close:{period}` |
| GET | `/v1/reports/profit-loss` | internal | Laba rugi dari jurnal | — |
| GET | `/v1/reports/balance-sheet` | internal | Neraca dari jurnal | — |
| GET | `/v1/reports/aging` | CRM | Ringkasan per customer per bucket | — |
| GET | `/v1/reports/budget` | HRM, SCM | Sisa anggaran per cost center | — |

Catatan: `run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama untuk satu batch payroll.

---

## 3. Endpoint yang dipanggil Keuangan ke mitra

| Mitra | Method | Path | Fungsi |
|---|---|---|---|
| HRM | POST | `/api/v1/external/payroll/{batch_code}/payment-callback` | Kirim `PaymentStatus` payroll |
| CRM | PATCH | `/sales-orders/{id}/status` | Ubah status jadi `COMPLETED` saat invoice lunas |
| CRM | POST | `/api/v1/external/invoices/{invoice_no}/payment-callback` | Kirim `PaymentStatus` invoice |
| SCM | POST | `/api/v1/external/vendor-bills/{bill_no}/status` | Kirim status pelunasan tagihan |
| SCM | POST | `/api/v1/external/vendor-debit-notes/{debit_note_no}` | Kirim VendorDebitNote hasil komplain kualitas |

Catatan: callback vendor debit note memakai key idempotensi `vendor-debit-note:{complaint_id}` dengan payload `lot_no`, `supplier_code`, `amount_minor`, `currency`.

---

## 4. Aturan bersama

- **Transport**: REST `/v1`, JSON, `X-Request-ID` diteruskan, waktu ISO-8601 UTC.
- **Uang**: `amount_minor` integer dan `currency: "IDR"`. PPN 11%, termin default 30 hari.
- **Idempotensi**: key sama + payload sama → response lama; payload beda → `409`. Callback gagal diulang dengan key asli. Callback vendor debit note memakai key `vendor-debit-note:{complaint_id}`; semua key lain mengikuti kolom Idempotency-Key §2.
- **Error**: `{"error": {"code": "...", "message": "...", "request_id": "..."}}`. `400` payload, `401`/`403` auth, `404` tidak ada, `409` konflik, `422` aturan bisnis.
- **Status boundary**: `PaymentStatus = UNPAID | PARTIAL | PAID | FAILED`; `OrderStatus = DRAFT | CONFIRMED | IN_PRODUCTION | READY_TO_SHIP | SHIPPED | COMPLETED`. Status internal tiap modul tetap dan dipetakan sebagai berikut.

  | Objek | Status internal | Status boundary |
  |---|---|---|
  | Invoice (Keuangan) | `ISSUED`, `PARTIALLY_PAID`, `PAID` | `UNPAID`, `PARTIAL`, `PAID` |
  | Payroll batch (HRM/Keuangan) | HRM: `DRAFT`, `MENUNGGU_PEMBAYARAN`, `PAID`; Keuangan: `POSTED`, `PAID` | `UNPAID`, `PAID`, `FAILED` |
  | Vendor bill (SCM/Keuangan) | `MATCHED`, `UNPAID`, `PAID` | `UNPAID`, `PAID` |

  `PARTIALLY_PAID` adalah status internal, bukan nilai callback; invoice memakai `PARTIAL`. `FAILED` dibaca dari data pembayaran, bukan status entitas. Rincian pemetaan juga ada di `HASIL-DISKUSI-FINAL.md` bagian 4.
- **Audit**: semua perubahan saldo/status dicatat; token tidak pernah disimpan di log.
- **Batasan demo**: three-way match eksak tanpa toleransi; invoice satu per SO; pembayaran vendor penuh per invoice.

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
