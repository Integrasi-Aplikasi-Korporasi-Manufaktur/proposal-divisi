# Hasil Diskusi Final — Perluasan Scope 4 Divisi

**PT Panata Jaya Mandiri — Integrasi Aplikasi Korporasi**

Status: final, hasil tiga putaran diskusi pada 2026-11-19.

Sumber: proposal CRM (Kel. 7), HRM (Kel. 12), Keuangan (Kel. 2), dan SCM (Kel. 8) dalam Google Doc serta folder `proposal-divisi`; ADR `0001`–`0005`, `GLOSSARY.md`, dan `AGENTS.md` di repo Keuangan.

Posisi dokumen: mengunci keputusan antardivisi. Di repo `Keuangan-Manufaktur`, `AGENTS.md`, `GLOSSARY.md`, dan ADR terkait telah disesuaikan pada 2026-11-24. ADR lama tidak dihapus, tetapi bagian yang bertentangan dinyatakan kalah oleh dokumen ini dan memuat catatan koreksi. Semua alur di bawah adalah asumsi simulasi praktikum, bukan klaim atas proses aktual PT Panata Jaya Mandiri.

---

## 0. Keputusan yang dikunci

| ID | Keputusan | Hasil final | Konsekuensi |
|---|---|---|---|
| D01 | Pemicu invoice | Saat sales order berubah menjadi `SHIPPED` (`Dikirim`) | ADR `0002` dan `0005` yang menyebut "saat sales order diterima" dikoreksi. Jatuh tempo dihitung dari tanggal invoice |
| D02 | Limit kredit | CRM pemilik atribut `credit_limit_minor`; Keuangan pemilik exposure | Cek saat konfirmasi SO **dan** ulang saat invoice akan diterbitkan |
| D03 | Laporan | Laba rugi + neraca + *aging* + sisa anggaran | Arus kas tidak masuk scope |
| D04 | DP | Wajib untuk customer baru atau nilai SO > Rp 50.000.000 | Dicatat sebagai liabilitas, dipotong saat invoice |
| D05 | Credit note | Potong piutang + *vendor debit note* ke supplier | Tidak ada refund tunai |
| D06 | Anggaran bahan | Reservasi saat PO dibuat, dilepas saat *vendor bill* diposting | Batas otomatis Rp 250.000.000 per PO |
| D07 | Period close | Tutup bulanan; periode baru boleh ditutup mulai tanggal 6 bulan berikutnya (tanggal 5 ditolak) | Post-close butuh persetujuan dan catatan audit |
| D08 | Otorisasi | Maker–checker untuk semua pembayaran; > Rp 100.000.000 butuh finance manager | Dua tingkat untuk nominal besar |
| D09 | Cost center | HRM pemilik kode, Keuangan pakai sebagai dimensi jurnal | Tidak ada master cost center di Keuangan |
| D10 | Three-way match | Eksak pada kuantitas **dan** harga; tanpa penerimaan sebagian | Selisih ditolak `422` |
| D11 | Konsinyasi | Utang diakui saat konsumsi, bukan saat *goods receipt* | GR mencatat `ownership=SUPPLIER` |
| D12 | Status | Satu enum di boundary, status internal tiap modul tetap | Callback membawa `PaymentStatus` kanonik |
| D13 | Konstanta | PPN 11%, termin default 30 hari, *idempotency key* `{event}:{business_ref}`; callback boleh `{event}:{business_ref}:{sub_event}:{id}` (3–4 segmen, mis. `payroll-accrual:{run}:{period}`, `payment:{type}:{id}`, `invoice:{so}:payment:{id}`) | Berlaku di seluruh modul |
| D14 | Otomotif | Lot/*batch*, klaim garansi dua arah, gerbang K3, stok konsinyasi | Kanban/*sequence delivery* tidak masuk |
| D15 | Output | Dokumen kanonik: file Markdown ini dan `API-CONTRACT.md`; `SINKRONISASI-4-DIVISI.md` dan `API-ENDPOINT-MATRIX.md` adalah turunannya | Docx lama jadi arsip proposal awal |
| D16 | Pembatalan SO tahap lanjut | `POST /v1/sales-orders/{id}/cancel` dua tahap; refund DP lewat `POST /v1/customer-advance-refunds` (hanya DP `OPEN`), koreksi invoice lewat `POST /v1/credit-notes`; `CANCELLED` masuk `OrderStatus` dan hanya milik CRM | Refund dan koreksi tidak mengubah status SO yang sudah berinvoice |
| D17 | Komponen `MaterialBudgetReservation` | `amount_minor` = subtotal PO sebelum PPN (`Σ qty × unit_price_minor`); PPN dan biaya lain tidak masuk reservasi | Pelepasan satu kali penuh saat vendor bill `MATCHED` atau konsumsi konsinyasi; cermin PO/GR durabel di tabel Keuangan, bukan memori proses |
| D18 | Gerbang approval manual mutasi uang lintas divisi | Semua mutasi uang lintas divisi dari CRM/SCM/HRM wajib approval manual Keuangan sebelum posting (12 kind; rincian `API-CONTRACT.md` §2.20): endpoint membalas `202` `PENDING` berisi `approval_id`, persetujuan mengeksekusi posting asli + callback `POST /api/v1/external/approvals/{id}` (key `approval:{id}:{status}`), penolakan tidak memposting apa pun | Keuangan sadar setiap penggunaan uang oleh divisi lain; mencegah request kecil berulang yang lolos auto-approval sampai kas/budget habis tanpa disadari. Budget preset per `(cost_center, period)` tetap gerbang nominal (`422 BUDGET_INSUFFICIENT`) dan cap auto-approval per transaksi tetap tercatat, tetapi tidak menggantikan approval manual. Di luar gerbang: `credit-checks`/`discounts/calculate` (stateless), `payments*` (maker–checker D08), GR (tidak memicu utang). Key status SO per transisi: `sales-order-status:{sales_order_id}:{STATUS}` |

---

## 1. Posisi dan batas empat divisi

Keuangan tetap satu-satunya sumber kebenaran nilai uang. Modul lain sumber kebenaran domainnya. Perluasan scope menambah kewajiban baru, bukan memindahkan kepemilikan.

| Divisi | Sumber kebenaran | Yang baru masuk scope | Yang tetap milik divisi lain |
|---|---|---|---|
| CRM | Customer, quotation, sales order, komplain | `credit_limit_minor` dikirim ke Keuangan; penerima `PaymentStatus`; DP diprakarsai sales | Harga produk (SCM), komisi (dikirim ke HRM) |
| SCM | PO, *goods receipt*, stok, harga bahan, biaya produksi per order | `MaterialBudgetReservation`, `MaterialConsumption`, lot, konsinyasi | Keputusan utang dan jurnal (Keuangan) |
| HRM | Karyawan, K3, shift, absensi, payroll | Cost center sebagai pemilik kode; gerbang K3 | Status `POSTED`/`PAID` (Keuangan) |
| Keuangan | Invoice, AP/AR, pembayaran, anggaran, jurnal | DP, credit note, *vendor debit note*, period close, maker–checker, laporan | Domain PO, SO, payroll (mitra) |

Alur uang dan status lengkap:

```mermaid
flowchart TD
    CRM["CRM<br/>lead → quotation → SO"]
    FIN["KEUANGAN<br/>limit, DP, invoice, AP/AR, jurnal, close"]
    SCM["SCM<br/>PO → GR → produksi → kirim"]
    HRM["HRM<br/>manpower → rekrutmen → payroll"]

    CRM -->|"1. SO + limit + termin"| FIN
    FIN -->|"2. APPROVED/REJECTED + sisa limit"| CRM
    CRM -->|"3. DP sebelum produksi"| FIN
    CRM -->|"4. production request"| SCM
    HRM -->|"5. BudgetReservation"| FIN
    FIN -->|"6. keputusan anggaran"| HRM
    SCM -->|"7. PO + GR + lot + konsumsi"| FIN
    SCM -->|"8. permintaan operator, lembur"| HRM
    HRM -->|"9. operator aktif + K3"| SCM
    SCM -->|"10. SHIPPED"| CRM
    CRM -->|"11. invoice saat SHIPPED"| FIN
    FIN -->|"12. PaymentStatus + aging"| CRM
    FIN -->|"13. status bill + sisa anggaran"| SCM
    HRM -->|"14. PayrollAccrual"| FIN
    FIN -->|"15. PaymentStatus"| HRM
    CRM -->|"16. komplain kualitas + lot"| SCM
    SCM -->|"17. hasil investigasi"| CRM
    CRM -->|"18. credit note"| FIN
    FIN -->|"19. vendor debit note"| SCM
```

---

## 2. Kontrak integrasi

### 2.1 Aturan transport

- Prefix `/v1`, JSON, `Authorization: Bearer <token>` demo, `X-Request-ID` diteruskan dan dicatat.
- Error envelope tunggal: `{"error": {"code": "...", "message": "...", "request_id": "..."}}`. `400` payload, `401`/`403` auth, `404` tidak ada, `409` konflik idempotensi, `422` aturan bisnis.
- Uang selalu `amount_minor` (integer rupiah) + `currency: "IDR"`. Waktu ISO-8601 UTC.
- Semua mutasi uang memakai `Idempotency-Key = {event}:{business_ref}`. Key boleh lebih rinci: callback memakai `{event}:{business_ref}:{sub_event}:{id}` (3–4 segmen), mis. `payroll-accrual:{run_id}:{period}`, `payment:{reference_type}:{reference_id}`, `invoice:{sales_order_id}:payment:{payment_id}`. Key sama + payload sama → response lama; payload beda → `409`. Callback gagal masuk antrean retry dengan key yang sama.
- Callback selalu membawa `PaymentStatus`: `UNPAID`, `PARTIAL`, `PAID`, `FAILED`.
- Untuk satu payroll run, `run_id`, `payroll_run_id`, dan `batch_code` adalah nilai bisnis yang sama; yang berbeda hanya nama parameter di masing-masing kontrak.

### 2.2 Endpoint yang disediakan Keuangan

| Method | Path | Pemanggil | Fungsi |
|---|---|---|---|
| POST | `/oauth/token` | semua mitra | Tukar kredensial demo jadi token |
| POST | `/v1/budget-reservations` | HRM | Reservasi komitmen gaji per cost center dan periode |
| POST | `/v1/payroll-accruals` | HRM | Posting beban gaji dan utang gaji |
| GET | `/v1/payroll-accruals/{run_id}` | HRM | Cek status accrual |
| POST | `/v1/credit-checks` | CRM | Cek exposure terhadap limit |
| POST | `/v1/customer-advances` | CRM | Catat DP sebagai liabilitas |
| POST | `/v1/invoices` | CRM | Terbitkan invoice saat `SHIPPED` |
| POST | `/v1/credit-notes` | CRM | Koreksi piutang akibat komplain kualitas |
| POST | `/v1/purchase-orders` | SCM | Kirim PO untuk three-way match |
| POST | `/v1/goods-receipts` | SCM | Kirim GR, harga, dan lot |
| POST | `/v1/vendor-bills` | SCM | Ajukan tagihan supplier |
| POST | `/v1/material-consumptions` | SCM | Titik pengakuan utang konsinyasi dan HPP |
| POST | `/v1/production-costs` | SCM | Biaya produksi per order |
| POST | `/v1/vendor-debit-notes` | SCM | Klaim balik ke supplier dari komplain kualitas; callback ke SCM tercatat di §2.3 |
| POST | `/v1/material-budget-reservations` | SCM | Reservasi anggaran bahan saat PO |
| GET | `/v1/budgets/{cost_center}/remaining` | SCM, HRM | Sisa anggaran untuk blokir pengiriman |
| POST | `/v1/payments` | internal | Buat pembayaran (maker) |
| POST | `/v1/payments/{id}/approve` | internal | Setujui pembayaran (checker) |
| POST | `/v1/periods/{period}/close` | internal | Tutup buku periode |
| POST | `/v1/periods/{period}/reopen` | internal | Buka buku dengan `approval_ref` |
| GET | `/v1/reports/profit-loss` | internal | Laba rugi dari jurnal |
| GET | `/v1/reports/balance-sheet` | internal | Neraca dari jurnal |
| GET | `/v1/reports/aging` | CRM | Ringkasan per customer per bucket |
| GET | `/v1/reports/budget` | SCM | Sisa anggaran per cost center; akses hanya client `fin-demo` dan `scm-kel8` |
| POST | `/v1/discounts/calculate` | CRM | Hitung persen diskon quotation per item; stateless |
| GET | `/v1/journal-entries` | internal | Daftar jurnal dengan filter periode/akun |
| GET | `/v1/journal-entries/{entry_id}` | internal | Detail satu jurnal |

### 2.3 Endpoint mitra yang dipanggil Keuangan

| Mitra | Method | Path | Fungsi |
|---|---|---|---|
| HRM | POST | `/api/v1/external/payroll/{batch_code}/payment-callback` | Kirim `PaymentStatus` payroll |
| CRM | PATCH | `/sales-orders/{id}/status` | Ubah status jadi `COMPLETED` saat invoice lunas |
| CRM | POST | `/api/v1/external/invoices/{invoice_no}/payment-callback` | Kirim `PaymentStatus` invoice |
| SCM | POST | `/api/v1/external/vendor-bills/{bill_no}/status` | Kirim status pelunasan tagihan |
| SCM | POST | `/api/v1/external/vendor-debit-notes/{debit_note_no}` | Kirim `VendorDebitNote` hasil komplain kualitas |

Endpoint mitra yang dipanggil modul lain (HRM, CRM, SCM) dan belum masuk tabel di atas didokumentasikan di `API-CONTRACT.md` §3.1.

### 2.4 Idempotency key per peristiwa

| Peristiwa | Key |
|---|---|
| Reservasi gaji | `budget-reservation:{manpower_request_id}` |
| Reservasi bahan | `material-budget:{po_code}` |
| Cek kredit | `credit-check:{sales_order_id}` |
| DP (*customer advance*) | `customer-advance:{sales_order_id}` |
| Invoice | `invoice:{sales_order_id}` |
| Credit note | `credit-note:{complaint_id}` |
| Vendor debit note | `vendor-debit-note:{complaint_id}` |
| Purchase order | `purchase-order:{po_code}` |
| Goods receipt | `goods-receipt:{gr_code}` |
| Vendor bill | `vendor-bill:{supplier_invoice_no}` |
| Material consumption | `material-consumption:{consumption_id}` |
| Biaya produksi | `production-cost:{order_code}` |
| Payroll accrual | `payroll-accrual:{payroll_run_id}:{period}` |
| Pembayaran | `payment:{reference_type}:{reference_id}` |
| Persetujuan pembayaran | `payment-approve:{payment_id}` |
| Penutupan periode | — (tanpa key) |
| Permintaan tenaga kerja | `manpower-request:{request_code}` |
| Production request | `production-request:{sales_order_id}` |
| Quality complaint | `quality-complaint:{complaint_id}` |
| Callback | Key asli peristiwa yang sama, bukan key baru |

---

## 3. Proses bisnis terdalam

### 3.1 Alur pesanan sampai pelunasan

```mermaid
flowchart TD
    A[CRM: lead → quotation → SO DRAFT] --> B[CRM kirim SO + credit_limit_minor + termin]
    B --> C{Keuangan: exposure + SO ≤ limit?}
    C -->|tidak| D[422 CREDIT_LIMIT_EXCEEDED<br/>SO tetap DRAFT]
    C -->|ya| E[SO CONFIRMED]
    E --> F{SO > Rp 50 jt atau customer baru?}
    F -->|ya| G[CRM minta DP → CustomerAdvance]
    F -->|tidak| H[SCM terima production request]
    G --> H
    H --> I[SCM: PO → MaterialBudgetReservation → GR + lot]
    I --> J[HRM: gerbang K3 → operator ditugaskan]
    J --> K[Produksi → READY_TO_SHIP → SHIPPED]
    K --> L[CRM kirim SO SHIPPED ke Keuangan]
    L --> M[Keuangan: invoice + PPN + jatuh tempo]
    M --> N[DP dipotong, HPP dicatat]
    N --> O{Ada komplain kualitas?}
    O -->|ya| P[CreditNote potong piutang<br/>VendorDebitNote ke supplier]
    O -->|tidak| Q[Tagihan final]
    P --> Q
    Q --> R[Pembayaran customer, alokasi jatuh tempo terdekat]
    R --> S[PaymentStatus PAID → SO COMPLETED]
```

Aturan:

1. Limit dicek dua kali. Pertama saat konfirmasi SO dengan `exposure = invoice belum lunas + nilai SO baru`. Kedua sebelum invoice diterbitkan; jika exposure berubah karena invoice lain, invoice ditahan `422 CREDIT_LIMIT_EXCEEDED`.
2. DP untuk customer baru atau SO > Rp 50.000.000 wajib sebelum produksi, sebesar 30% dari total pesanan sebelum PPN. DP diterima → `Dr Kas / Cr CustomerAdvance`. Saat invoice: `Dr Piutang / Cr Pendapatan + Cr PPN Keluar`, lalu `Dr CustomerAdvance / Cr Piutang` sejumlah DP yang dipakai.
3. Invoice hanya satu per sales order. Jatuh tempo = tanggal invoice + termin; default 30 hari. PPN 11%.
4. Pembayaran sebagian mengurangi invoice terutama berdasarkan jatuh tempo. Status invoice `ISSUED` → `PARTIALLY_PAID` → `PAID`; `OVERDUE` dihitung saat dibaca. Bucket `0–30`, `31–60`, `61–90`, `>90` dihitung dari jatuh tempo.
5. `SO COMPLETED` hanya ditetapkan Keuangan lewat callback `PAID`. Modul lain yang mengirim perubahan ini ditolak.

### 3.2 Alur anggaran dan payroll

1. SCM atau CRM mengirim permintaan tenaga kerja ke HRM. HRM mengirim `BudgetReservation` berisi `manpower_request_id`, cost center, periode, jumlah orang, estimasi gaji per bulan.
2. Keuangan menyetujui otomatis bila total tidak melebihi sisa anggaran cost center dan batas auto-approval. Di atas batas, status `PENDING_APPROVAL` dan finance manager memutus. Reservasi mengurangi sisa anggaran; tidak ada reservasi sebagian → `422 BUDGET_INSUFFICIENT`.
3. Rekrutmen jalan setelah disetujui. Kandidat `HIRED` mendapat `EMP-xxx` dari HRM.
4. HRM menghitung gaji: pokok, tunjangan, lembur dari SCM, komisi dari CRM, potongan PPh 21/BPJS/ALPHA. Baris payroll membawa cost center dan komponen; total harus sama dengan jumlah baris → selisih `422 PAYROLL_TOTAL_MISMATCH`.
5. `PayrollAccrual` diposting: `Dr Beban Gaji per cost center / Cr Utang Gaji`. Reservasi dilepas di titik ini, bukan dipotong dua kali.
6. Pembayaran lewat maker–checker: `Dr Utang Gaji / Cr Kas`. Callback `PaymentStatus` ke HRM; status Finance `POSTED` → `PAID`. `FAILED` tidak mengubah status `POSTED`.
7. HRM menerbitkan slip gaji hanya setelah `PAID`. Callback gagal diulang dengan key yang sama.

### 3.3 Alur utang vendor, HPP, dan konsinyasi

1. SCM mengirim PO, GR (harga, lot), dan tagihan supplier. Three-way match eksak pada kuantitas dan harga: kuantitas ditagih = kuantitas diterima dan tidak melebihi kuantitas pesanan. Selisih `422`, tanpa toleransi dan tanpa penerimaan sebagian.
2. Utang diakui saat tagihan lolos match: `Dr Persediaan + Dr PPN Masukan / Cr Utang Usaha`. `MaterialBudgetReservation` dilepas di titik ini.
3. Tagihan dibayar penuh per invoice: `Dr Utang Usaha / Cr Kas`; status dikirim balik ke SCM.
4. **Pembelian biasa**: biaya produksi per order dari SCM menjadi HPP saat invoice customer diterbitkan, bukan saat invoice vendor dicocokkan: `Dr HPP / Cr Persediaan`.
5. **Konsinyasi**: GR mencatat stok fisik dengan `ownership=SUPPLIER`, tanpa AP dan tanpa pelepasan anggaran. Saat produksi menarik barang, SCM mengirim `MaterialConsumption`; di titik itu three-way match dijalankan terhadap PO dan konsumsi, utang diakui, anggaran dilepas, dan HPP terbentuk. Ini yang membedakan konsinyasi dari pembelian biasa.
6. Sisa anggaran tersedia untuk SCM lewat `GET /v1/budgets/{cost_center}/remaining` dan `GET /v1/reports/budget`, berasal dari `BudgetReservation` dan `MaterialBudgetReservation`, bukan angka tetap. SCM aktual memanggil keduanya sebelum `POST /v1/purchase-orders` (sisa anggaran dicatat di catatan PO); keputusan akhir tetap dari respons `POST /v1/purchase-orders`.

### 3.4 Alur komplain kualitas dan klaim garansi

1. CRM membuka tiket komplain yang terikat pada satu sales order dan satu lot. Kategori kualitas diteruskan ke SCM lewat `POST /v1/scm/quality-complaints` beserta `lot_no`.
2. SCM menyelidiki dan mengembalikan salah satu keputusan: `DITOLAK`, `PENGGANTIAN`, atau `POTONGAN_HARGA`. Status dikirim balik ke CRM lewat `PATCH /v1/crm/complaints/{id}/status` dengan nama status SCM `RECEIVED` → `INVESTIGATING` → `RESOLVED` (CRM memetakannya ke status internalnya).
3. Untuk `POTONGAN_HARGA` atau barang cacat yang tidak diganti, CRM mengirim `CreditNote`: `Dr Retur Penjualan / Cr Piutang`, PPN keluar disesuaikan. Piutang berkurang; tidak ada refund tunai.
4. Jika lot cacat berasal dari bahan supplier, Keuangan menerbitkan `VendorDebitNote`: `Dr Utang Usaha / Cr Beban Perbaikan`, dikirim ke SCM sebagai klaim balik.
5. Jika barang cacat kembali ke gudang, SCM mengirim GR retur dan Keuangan mengoreksi HPP: `Dr Persediaan / Cr HPP`.
6. Setiap credit note dan debit note memakai `Idempotency-Key` dari `complaint_id`, dan tercatat di *audit log* append-only.

### 3.5 Period close, otorisasi, dan laporan

1. Periode buku baru boleh ditutup mulai tanggal 6 bulan berikutnya; permintaan tanggal 5 ditolak `422 PERIOD_CLOSE_TOO_EARLY`. Setelah close, mutasi uang periode itu ditolak `422 PERIOD_CLOSED` sampai dibuka lewat persetujuan tertulis yang dicatat di *audit log*.
2. Semua pembayaran dibuat oleh maker dan disetujui checker. Nominal > Rp 100.000.000 memerlukan persetujuan finance manager sebagai tingkat kedua.
3. Laba rugi: pendapatan diakui saat invoice, HPP saat invoice, beban tenaga kerja saat `PayrollAccrual`. Neraca: kas, piutang, persediaan (termasuk konsinyasi sebagai catatan) melawan utang usaha, utang gaji, customer advance, dan ekuitas.
4. Laporan *aging* dan sisa anggaran diekspos ke CRM dan SCM sebagai ringkasan; rincian invoice tetap di Keuangan.

---

## 4. Pemetaan status

Status internal tidak diganti. Kontrak memakai enum boundary berikut.

| Objek | Status internal | Status boundary | Pemilik transisi |
|---|---|---|---|
| Payroll (HRM/Keuangan) | HRM: DRAFT → SENT_TO_FINANCE → PAID; Keuangan: POSTED → PAID | `UNPAID` → `PAID` / `FAILED` | HRM di awal, Keuangan saat bayar |
| Invoice (Keuangan) | ISSUED → PARTIALLY_PAID → PAID | `UNPAID` → `PARTIAL` → `PAID` | Keuangan |
| Vendor bill (SCM/Keuangan) | MATCHED → UNPAID → PAID | `UNPAID` → `PAID` | Keuangan |
| Sales order (CRM) | DRAFT → CONFIRMED → DIPRODUKSI → SIAP_KIRIM → DIKIRIM → SELESAI | `DRAFT` → `CONFIRMED` → `IN_PRODUCTION` → `READY_TO_SHIP` → `SHIPPED` → `COMPLETED` | CRM, SCM, Keuangan menurut tahap |
| Komplain (CRM/SCM) | BARU → DIPROSES → PENGGANTIAN_DIKIRIM → SELESAI | tidak ada enum uang | CRM membuka, SCM menutup |

`OVERDUE` dan `FAILED` tidak disimpan sebagai status entitas; keduanya dihitung atau dibaca dari data pembayaran. Nilai callback memakai enum boundary: `PARTIAL`, bukan `PARTIALLY_PAID`.

---

## 5. Glossary

**BudgetReservation**:
Komitmen anggaran gaji yang disetujui Keuangan sebelum rekrutmen dimulai dan dilepas saat `PayrollAccrual` diposting.
_Avoid_: persetujuan anggaran, approval anggaran

**MaterialBudgetReservation**:
Komitmen anggaran bahan baku yang dibentuk saat PO dibuat dan dilepas saat utang vendor diakui.
_Avoid_: anggaran pembelian, budget PO

**PayrollAccrual**:
Beban gaji yang dicatat pada periode payroll sebelum pembayaran dilakukan.
_Avoid_: rekap payroll, gaji dibayar

**CustomerAdvance**:
Uang muka customer yang diterima sebelum barang dikirim dan diperlakukan sebagai liabilitas sampai dipotong dari invoice.
_Avoid_: DP sebagai pendapatan, uang muka dibayar

**CreditNote**:
Dokumen yang mengurangi piutang customer karena komplain kualitas yang disetujui.
_Avoid_: refund, pengembalian dana

**VendorDebitNote**:
Klaim Keuangan kepada supplier atas bahan cacat yang terdeteksi melalui lot produksi.
_Avoid_: komplain supplier, tagihan balik

**MaterialConsumption**:
Peristiwa penarikan bahan oleh produksi yang menjadi titik pengakuan utang dan HPP untuk stok konsinyasi.
_Avoid_: pemakaian gudang, GR konsinyasi

**ConsignmentStock**:
Stok yang berada di gudang SCM tetapi kepemilikan dan utangnya baru berpindah saat dikonsumsi.
_Avoid_: stok titipan dibayar, stok gratis

**Lot**:
Penanda batch bahan dan barang jadi yang menghubungkan `goods receipt`, produksi, invoice, dan klaim garansi.
_Avoid_: batch number, nomor seri

**PaymentStatus**:
Status pembayaran kanonik yang dibawa callback Keuangan ke HRM, CRM, dan SCM.
_Avoid_: status gaji, status transfer

**OrderStatus**:
Status boundary sales order yang dipakai kontrak integrasi, berbeda dengan status internal CRM.
_Avoid_: status internal sales order

**PeriodClose**:
Penutupan buku bulanan yang mengunci mutasi uang pada periode tersebut; baru boleh ditutup mulai tanggal 6 bulan berikutnya.
_Avoid_: tutup bulan, finalize bulan

**ThreeWayMatch**:
Pencocokan eksak kuantitas dan harga antara purchase order, *goods receipt*, dan tagihan supplier.
_Avoid_: rekonsiliasi supplier, pencocokan invoice

---

## 6. Skenario demo kanonik

Satu utas yang menyinggung semua perluasan scope. Angka dalam rupiah, disimpan sebagai `amount_minor`.

| Langkah | Entitas | Angka / kunci | Hasil |
|---|---|---|---|
| 1 | Customer baru `CUST-BM-001`, SO `SO-2026-0042` | 200 × 450000 = 90000000 | SO DRAFT |
| 2 | `credit_limit_minor` 150000000, exposure lama 20000000 | 90000000 + 20000000 = 110000000 | APPROVED, sisa 40000000 |
| 3 | DP wajib karena customer baru | 27000000 (30%) | `ADV-2026-0042`, `CustomerAdvance` |
| 4 | PO `PO-2026-0088`, GR `GR-2026-0091`, lot `LOT-2026-11-014` | 250 × 72000 = 18000000 | Reservasi bahan dilepas saat AP |
| 5 | `MR-2026-001`, 2 operator gudang | 2 × 6500000 = 13000000/bulan | `FIN-BGT-001`, cost center `WH-01` |
| 6 | Operator `EMP-104` K3 aktif, `EMP-105` kedaluwarsa | — | `EMP-105` diblokir dari penugasan |
| 7 | SO `SHIPPED` pada 2026-11-19 | — | CRM memicu invoice |
| 8 | Invoice `INV-2026-0042`, termin 30 hari | Subtotal 90000000, PPN 9900000, total 99900000 | Jatuh tempo 2026-12-19; DP dipotong → 72900000; HPP 62000000 |
| 9 | Komplain `CMP-2026-006`, lot `LOT-2026-11-014`, 5 unit cacat | 5 × 450000 = 2250000 + PPN 247500 | `CN-2026-003` potong piutang → 70402500; retur HPP 1550000 |
| 10 | `VendorDebitNote` ke `SUP-001` | 2250000 + PPN 247500 | Klaim balik tercatat |
| 11 | Pembayaran customer | 70402500 | Invoice PAID → SO `COMPLETED` |
| 12 | Vendor bill `VB-2026-0077` | 18000000 + PPN 1980000 = 19980000 | Match lolos, dibayar penuh, status ke SCM |
| 13 | Stok konsinyasi `CLUTCH-KIT` dari `SUP-002` | 50 unit diterima, 20 unit dikonsumsi × 85000 = 1700000 + PPN 187000 | Utang dan HPP baru diakui saat konsumsi |
| 14 | Payroll `PAY-2026-11`, 8 karyawan | 80218841 | accrual diposting, dibayar, callback PAID |
| 15 | Close November 2026 | ditutup paling cepat 2026-12-06 | Laporan laba rugi, neraca, aging, sisa anggaran tersedia |

Jika ada langkah yang gagal di demo, tunjukkan status code dan *request id* dari *audit log*, bukan hanya pesan di antarmuka.

---

## 7. Yang sengaja tidak masuk scope

| Item | Alasan |
|---|---|
| Kanban / *sequence delivery* | Tidak ada sumber data di keempat proposal |
| Rekonsiliasi bank | Tidak ada feed mutasi bank; pembayaran dicatat manual oleh staf |
| Remittance PPh 21 dan BPJS | PPh 21 dihitung HRM, liabilitasnya dicatat Keuangan, tapi tidak ada alur pembayaran ke otoritas |
| Penerimaan sebagian dan toleransi match | Demo memakai pencocokan eksak agar hasil dapat diverifikasi |
| Multi-mata uang | Kontrak menetapkan IDR saja |
| Biaya produksi di luar per-order | SCM hanya mengirim biaya per order |

---

## 8. Tindak lanjut di repo Keuangan

- `AGENTS.md` diperbarui untuk merujuk dokumen ini sebagai sumber kebenaran kontrak, termasuk koreksi pemicu invoice.
- Delta proposal empat divisi, teks pengganti, dan item terbuka: `SINKRONISASI-4-DIVISI.md`.
- ADR `0002` dan `0005` memuat catatan koreksi pada 2026-11-24; dokumen ini tetap sumber kebenaran pemicu invoice.
- `GLOSSARY.md` sudah disinkron dengan bagian 5 dokumen ini pada 2026-11-24 (13 istilah).
- Implementasi endpoint tersebar di empat repo (`CRM-Manufaktur`, `SCM-Manufaktur`, `HRM-Manufaktur`, `Keuangan-Manufaktur`). Endpoint yang di-serve Keuangan ada di `Keuangan-Manufaktur/src/features/*`. `API-ENDPOINT-MATRIX.md` memetakan path aktual tiap divisi terhadap kontrak.
