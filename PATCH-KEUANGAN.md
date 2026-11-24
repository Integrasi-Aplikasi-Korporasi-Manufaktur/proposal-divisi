# Patch Keuangan — Google Docs

**Dokumen:** UAS IAK GRUP 2 MANUFAKTUR (`1XNfHdPGx2OlD9iPZig0VLUuSHLe4BNqeEQFPQL01Mpw`)

**Tab:** Keuangan (`t.0`)

**MCP:** `google-drive` sudah diaktifkan di `.omp/mcp.json` project. Server berjalan dengan OAuth `whyichoosethis@gmail.com`.

**Status:** lima penggantian path otomatis sudah dijalankan pada 2026-11-22. Revisi sebelum: 957 (18 Nov 2026 16:55 UTC). Revisi sesudah path: 962 (22 Nov 2026 06:44 UTC). Dua belas gambar Bab II diganti in-place pada 2026-11-23: 8 gambar alur/arsitektur/ERD memakai graph/flowchart, 4 mockup UI tetap tabel. Revisi sesudah pass graph: `AHj4eMSW…` (2026-11-23 02:38 UTC). Tabel dan paragraf manual yang tercantum sebelum revisi 2026-11-24 dikonfirmasi pemilik repo pada 2026-11-23; konfirmasi itu tidak mencakup item baru 2026-11-24. Untuk rollback, buka version history Google Docs dan pilih revisi 957.

**Sisa:** daftar isi di-update (klik daftar isi → ikon refresh, atau klik kanan → Update table of contents). Lima gambar opsional 2.6.x belum disisipkan. Belum diterapkan ke tab Keuangan per 2026-11-24: baris kelima tabel K-B (callback VDN), kesetaraan `run_id`/`payroll_run_id`/`batch_code` dan key `payroll-accrual:{payroll_run_id}:{period}` dekat Subbab 2.3.1, pemisahan `PARTIALLY_PAID` dari `PARTIAL` serta catatan `FAILED` di K-I, callback VDN di Subbab 2.7, dan daftar 16 key idempotensi.

**Cara pakai:** buka tab Keuangan, cari teks pada bagian **GANTI**, paste teks **MENJADI**. Untuk tabel, hapus tabel lama lalu paste tabel baru dari `PATCH-KEUANGAN.docx`. Untuk gambar, ganti dengan file di `diagram/`.

**Fokus:** hanya modul Keuangan. CRM, HRM, dan SCM tidak disentuh.

---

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
| SCM | POST | `/api/v1/external/vendor-debit-notes/{debit_note_no}` | Kirim VendorDebitNote hasil komplain kualitas |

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

### K-D · Path Lama — SUDAH DIJALANKAN

Lima penggantian path sudah dijalankan ke tab Keuangan pada 2026-11-22. Jangan jalankan ulang.

| Ganti | Menjadi | Jumlah |
|---|---|---|
| `/v1/anggaran/cek-rekrutmen` | `/v1/budget-reservations` | 2 |
| `/v1/payroll/disbursement` | `/v1/payroll-accruals` | 2 |
| `/v1/credit-check` | `/v1/credit-checks` | 2 |
| `/v1/payroll/status/{batch_code}` | `/v1/payroll-accruals/{run_id}` | 2 |
| `/v1/finance/vendor-bill-status` | `/api/v1/external/vendor-bills/{bill_no}/status` | 1 |

Sisa pekerjaan: tabel dan paragraf manual di bawah.

### K-E · Subbab 2.2.1 Persetujuan Anggaran — MANUAL

**SISIPKAN** setelah paragraf permintaan tenaga kerja:

> Selain `BudgetReservation` dari HRM, Keuangan menerima `MaterialBudgetReservation` dari SCM saat purchase order dibuat. Reservasi bahan memakai key `material-budget:{po_code}`, dengan batas otomatis Rp 250.000.000 per PO. Reservasi gaji dilepas saat `PayrollAccrual` diposting; reservasi bahan dilepas saat vendor bill diposting. Setiap reservasi dilepas tepat satu kali.

### K-F · Subbab 2.3.1 dan 2.3.3 Pembayaran Payroll — MANUAL

**GANTI** “rekap payroll” dan “status pembayaran” dengan istilah kontrak:

> HRM mengirim `PayrollAccrual` ke `POST /v1/payroll-accruals` setelah gaji dihitung. Keuangan memposting jurnal accrual `Dr Beban Gaji / Cr Utang Gaji`, mencatat status `POSTED`, lalu membayar dengan maker–checker. Setelah pembayaran, Keuangan memanggil `POST /api/v1/external/payroll/{batch_code}/payment-callback` dengan `PaymentStatus`. Status `PAID` membuat slip gaji dapat dicetak; `FAILED` tidak mengubah status `POSTED`. Nominal di atas Rp 100.000.000 memerlukan finance manager.

### K-F1 · Subbab 2.3.1 Penamaan Batch Payroll — MANUAL (2026-11-24)

**SISIPKAN** setelah paragraf `PayrollAccrual` di Subbab 2.3.1:

> `run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama untuk satu batch payroll. `payroll_run_id` dipakai dalam idempotency key `POST /v1/payroll-accruals`, `run_id` dipakai pada `GET /v1/payroll-accruals/{run_id}`, dan `batch_code` dipakai pada `POST /api/v1/external/payroll/{batch_code}/payment-callback`. Key idempotensi accrual adalah `payroll-accrual:{payroll_run_id}:{period}`.

### K-G · Subbab 2.4.1 Pengecekan Limit Kredit — MANUAL

**GANTI** paragraf pengecekan dengan:

> CRM menyimpan `credit_limit_minor` dan mengirim nilai sales order, termin, serta `customer_id` ke `POST /v1/credit-checks`. Keuangan menghitung `exposure = invoice belum lunas + nilai sales order baru` dan mengembalikan `APPROVED` atau `REJECTED` beserta `remaining_limit_minor`. Cek dilakukan saat konfirmasi sales order dan diulang sebelum invoice diterbitkan. Bila exposure berubah dan melewati limit, invoice ditahan `422 CREDIT_LIMIT_EXCEEDED`.

### K-H · Subbab 2.4.2 Penerbitan Invoice — MANUAL

**GANTI** paragraf penerbitan invoice dengan:

> Penagihan dimulai saat SCM mengubah status sales order menjadi `SHIPPED`. CRM memanggil `POST /v1/invoices` dengan data pesanan, pelanggan, dan termin. Keuangan menerbitkan invoice dengan PPN 11%, jatuh tempo tanggal invoice + termin (default 30 hari), dan memotong `CustomerAdvance` yang sudah diterima. Satu sales order hanya boleh memiliki satu invoice. Keuangan mengembalikan `invoice_id` yang disimpan CRM. Sebelum invoice terbit, cek kredit diulang.

### K-I · Subbab 2.4.3 Pencatatan Pembayaran — MANUAL (diperbarui 2026-11-24)

**GANTI** paragraf pembayaran dengan:

> Staf Keuangan mencatat pembayaran customer terhadap invoice. Pembayaran sebagian dialokasikan ke invoice paling tua yang jatuh tempo dan mengubah status internal menjadi `PARTIALLY_PAID`. Status boundary untuk callback adalah `PARTIAL`, bukan `PARTIALLY_PAID`. Ketika sisa tagihan nol, status internal menjadi `PAID`, Keuangan mengirim `PaymentStatus` bernilai `PAID` ke CRM, dan mengubah status sales order menjadi `COMPLETED` melalui `PATCH /sales-orders/{id}/status`. Nilai `FAILED` dibaca dari data pembayaran, bukan status entitas; nilainya tidak mengubah status `POSTED` pada `PayrollAccrual`. Setiap pembayaran membentuk jurnal penerimaan kas. Pembayaran memakai maker–checker; nominal di atas Rp 100.000.000 memerlukan finance manager.

Perubahan 2026-11-24 pada paragraf ini belum diterapkan ke tab Keuangan.

### K-J · Subbab 2.6 Pertukaran Data dengan SCM — MANUAL

**GANTI** seluruh subbab dengan:

> Pertukaran data dengan SCM mencakup lima proses. Pertama, SCM mengirim purchase order melalui `POST /v1/purchase-orders` dan `MaterialBudgetReservation` melalui `POST /v1/material-budget-reservations`. Kedua, SCM mengirim goods receipt beserta `lot_no` dan `ownership` melalui `POST /v1/goods-receipts`. Ketiga, SCM mengirim vendor bill melalui `POST /v1/vendor-bills`; Keuangan melakukan three-way match eksak pada kuantitas dan harga, menolak selisih `422`, mengakui utang, dan melepas reservasi bahan. Keempat, untuk konsinyasi, goods receipt mencatat `ownership=SUPPLIER` tanpa utang; saat produksi menarik barang, SCM mengirim `POST /v1/material-consumptions` dan di titik itu utang, HPP, serta pelepasan anggaran terbentuk. Kelima, SCM mengirim biaya produksi per order melalui `POST /v1/production-costs`; HPP pembelian biasa dicatat saat invoice customer diterbitkan. Lot cacat dari supplier memicu `VendorDebitNote` yang dikirim ke SCM.

### K-K · Subbab Baru 2.7 DP, Credit Note, dan Period Close — MANUAL

**SISIPKAN** sebelum Bab III:

> **2.7 DP, Credit Note, dan Period Close**
>
> DP diterima melalui `POST /v1/customer-advances` dengan key `customer-advance:{sales_order_id}` dan dicatat sebagai liabilitas `CustomerAdvance`. Saat invoice, DP dipotong dari piutang. Komplain kualitas dengan keputusan `POTONGAN_HARGA` memicu `CreditNote` melalui `POST /v1/credit-notes` dengan key `credit-note:{complaint_id}`; tidak ada refund tunai. Bila lot cacat berasal dari supplier, Keuangan menerbitkan `VendorDebitNote` dan mengirimkannya ke SCM. Buku periode ditutup tanggal 5 bulan berikutnya melalui `POST /v1/periods/{period}/close`; mutasi setelah close ditolak `422 PERIOD_CLOSED` sampai dibuka dengan persetujuan tertulis. Laporan laba rugi, neraca, aging, dan sisa anggaran tersedia melalui `/v1/reports/*`.

### K-K1 · Subbab 2.7 Callback Vendor Debit Note ke SCM — MANUAL (2026-11-24)

**GANTI** kalimat "Bila lot cacat berasal dari supplier, Keuangan menerbitkan `VendorDebitNote` dan mengirimkannya ke SCM." pada Subbab 2.7 dengan:

> Bila lot cacat berasal dari supplier, Keuangan menerbitkan `VendorDebitNote` dan mengirimkannya ke SCM melalui `POST /api/v1/external/vendor-debit-notes/{debit_note_no}`. Payload callback memuat `lot_no`, `supplier_code`, `amount_minor`, dan `currency`. Callback memakai idempotency key `vendor-debit-note:{complaint_id}`; pengiriman ulang memakai key asli.

### K-L · Gambar — SUDAH DIJALANKAN 2026-11-23

Ganti gambar berikut dengan file di `proposal-divisi/diagram/`. Seluruh 17 diagram Bab II sudah diregenerasi pada 2026-11-22; delapan gambar graph/flowchart/ERD diganti ulang pada 2026-11-23. Semua nama file tetap.

**Status gambar:** 12 gambar di tabel pertama sudah diganti pada 2026-11-23. Delapan gambar alur/arsitektur/ERD digambar ulang sebagai graph/flowchart: 2.1.1 arsitektur komponen, 2.1.2 ERD Draw.io, 2.2.1/2.3.1/2.4.1/2.4.2/2.4.3/2.5.1 flowchart. Empat mockup UI (2.2.2, 2.3.2, 2.3.3, 2.5.2) tetap tabel. Caption 2.4.2 diganti menjadi "Penerbitan Invoice dari Sales Order". Tinggi gambar dibatasi 520 pt agar caption tetap satu halaman. Lima gambar 2.6.x opsional belum disisipkan.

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
| Gambar 2.4.2 Penerbitan Invoice dari Sales Order | `gambar-2-4-2-invoice-pelunasan.png` |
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

### K-M · Daftar 16 Key Idempotensi — MANUAL (2026-11-24)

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
> 16. Penutupan periode — `period-close:{period}`

> Callback Keuangan ke HRM, CRM, dan SCM memakai key asli peristiwa yang sama, bukan key baru. `PATCH /sales-orders/{id}/status` tidak menetapkan key tersendiri. Key sama dengan payload sama menghasilkan response lama; payload beda ditolak `409`.

---

---

## Checklist akhir

- [x] Tabel 2.3 dan 2.4 sebelum revisi 2026-11-24 sudah memakai path final.
- [x] Tabel 2.1 sudah memuat `budget_reservations`, `material_budget_reservations`, `payroll_accruals`, `customer_advances`, `credit_notes`, `material_consumptions`, `vendor_debit_notes`, `period_closes`.
- [x] Subbab 2.4.2 menyebut `SHIPPED`, PPN 11%, termin 30 hari, dan DP.
- [x] Subbab 2.7 sebelum revisi 2026-11-24 memuat DP, credit note, vendor debit note, dan period close.
- [x] Gambar 2.1.1–2.5.2 (12 gambar) sudah diganti dari `diagram/`: 8 graph + 4 tabel UI.
- [x] Tidak ada `/v1/credit-check`, `/v1/payroll/disbursement`, `/v1/anggaran/cek-rekrutmen`, atau `vendor-bill-status` yang tersisa.
- [ ] Daftar isi di-update: klik daftar isi → ikon refresh, atau klik kanan → Update table of contents.
- [ ] K-B: baris kelima `SCM | POST | /api/v1/external/vendor-debit-notes/{debit_note_no} | Kirim VendorDebitNote hasil komplain kualitas` (2026-11-24, belum diterapkan).
- [ ] Subbab 2.3.1: kesetaraan `run_id`/`payroll_run_id`/`batch_code` dan key `payroll-accrual:{payroll_run_id}:{period}` (2026-11-24, belum diterapkan).
- [ ] Subbab 2.4.3: status internal `PARTIALLY_PAID` dipisahkan dari nilai boundary `PARTIAL`; `FAILED` dibaca dari data pembayaran (2026-11-24, belum diterapkan).
- [ ] Subbab 2.7: callback VDN `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` dengan payload `lot_no`, `supplier_code`, `amount_minor`, `currency` dan key `vendor-debit-note:{complaint_id}` (2026-11-24, belum diterapkan).
- [ ] Daftar 16 key idempotensi di K-M disisipkan (2026-11-24, belum diterapkan).

Verifikasi 2026-11-23: tabel, paragraf, dan path dicek dari export PDF tab Keuangan; 8 gambar graph/flowchart/ERD dan 4 tabel UI dicek ukuran serta caption satu halaman.
Item bertanda 2026-11-24 belum diverifikasi karena belum diterapkan ke tab Keuangan.
