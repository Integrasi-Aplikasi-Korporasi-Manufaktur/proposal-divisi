# Indeks Diagram Bab II — Modul Keuangan

PT Panata Jaya Mandiri · 2026-11-20

Sebagian besar diagram di folder `diagram/` dibangkitkan dari `gen_diagram_graphviz.py`. ERD `gambar-2-1-2-erd` memakai sumber Draw.io `diagram/gambar-2-1-2-erd.drawio`; jangan menyunting `.dot`, `.svg`, `.png`, atau `.drawio` langsung — perubahan ditulis di generator/sumber lalu diekspor ulang.

```bash
uv run --with graphviz python gen_diagram_graphviz.py
drawio -x -f png -s 2 -o diagram/gambar-2-1-2-erd.png diagram/gambar-2-1-2-erd.drawio
```

Generator Graphviz memakai `dot` lokal di `tools/graphviz/root/usr/bin/dot` bila tidak ada `dot` di PATH.
Aturan gaya dan replikasi: `DIAGRAM-GRAPHVIZ-RULES.md`.

---

## Pass graph hibrida 2026-11-23

Delapan gambar di tab Keuangan yang judulnya menuntut bentuk graph tidak lagi memakai tabel single-node:

| Gambar | Bentuk | Sumber |
|---|---|---|
| 2.1.1 Arsitektur | diagram komponen: mitra, UI, REST API, layanan, integration hub, SQLite | `gen_diagram_graphviz.py` |
| 2.1.2 ERD | ERD 3×4: 12 entitas inti + relasi 1:N/N:1 | `diagram/gambar-2-1-2-erd.drawio` |
| 2.2.1 Persetujuan anggaran | flowchart: proses, dua decision, PENDING_APPROVAL, Selesai | `gen_diagram_graphviz.py` |
| 2.3.1 Pembayaran payroll | flowchart: accrual, jurnal, maker–checker, callback | `gen_diagram_graphviz.py` |
| 2.4.1 Limit kredit | flowchart: exposure, dua cek, APPROVED/REJECTED | `gen_diagram_graphviz.py` |
| 2.4.2 Penerbitan invoice | flowchart: SHIPPED, cek kredit, PPN 11%, DP, invoice_id | `gen_diagram_graphviz.py` |
| 2.4.3 Pencatatan pembayaran | flowchart: maker–checker, alokasi, PAID/PARTIALLY_PAID, callback | `gen_diagram_graphviz.py` |
| 2.5.1 Kredensial | flowchart: token, validasi, audit log | `gen_diagram_graphviz.py` |

Empat mockup UI tetap tabel karena memang layar/tabel: 2.2.2 riwayat anggaran, 2.3.2 daftar tagihan, 2.3.3 status pembayaran, 2.5.2 audit log. Lima gambar opsional 2.6.x juga tetap tabel dan belum disisipkan ke dokumen.

Di dokumen, tinggi gambar dibatasi 520 pt untuk flowchart tinggi; sisanya selebar 425,2 pt. Caption 2.4.2 diubah menjadi "Penerbitan Invoice dari Sales Order". Semua caption 12 gambar berada di halaman yang sama dengan gambarnya.

Bagian "Layout padat A–G" dan "Keterbacaan font" di bawah adalah riwayat pass tabel 2026-11-22; berlaku untuk 9 tabel yang tersisa, bukan untuk 8 graph di atas.

---

## Diagram existing yang diperbarui

| File | Isi setelah perbaikan | Keputusan terkait |
|---|---|---|
| `gambar-2-1-1-arsitektur` | Endpoint per mitra disebut eksplisit; lapisan layanan memuat DP, credit note, dan period close | D01, D03, D14 |
| `gambar-2-1-2-erd` | `customers.credit_limit` dihapus; ditambah `credit_checks`, `customer_advances`, `credit_notes`, `material_budget_reservations`, `material_consumptions`, `vendor_debit_notes`, `period_closes`, `payments` | D02, D05, D06, D07 |
| `gambar-2-2-1-persetujuan-anggaran` | `POST /v1/budget-reservations`, anggaran per cost center, jalur `PENDING_APPROVAL` untuk nominal besar | D06, D08 |
| `gambar-2-3-1-pembayaran-payroll` | `POST /v1/payroll-accruals`, `PaymentStatus` kanonik, maker–checker | D08, D12 |
| `gambar-2-4-1-limit-kredit` | `exposure = invoice belum lunas + nilai SO`; cek ulang saat invoice | D02 |
| `gambar-2-4-2-invoice-pelunasan` | Cek kredit kedua, PPN 11%, DP dipotong, HPP, credit note | D01, D04, D05, D13 |
| `gambar-2-4-3-pencatatan-pembayaran` | Status invoice dan aksi sistem, disesuaikan dengan kontrak | D01 |
| `gambar-2-5-1-kredensial-audit-log` | Alur token dan audit log tanpa perubahan makna | — |
| `gambar-2-5-2-audit-log` | Contoh log memakai `POST /v1/payroll-accruals` | D08 |
| `gambar-2-2-2-riwayat-anggaran`, `gambar-2-3-2-daftar-tagihan-payroll`, `gambar-2-3-3-status-pembayaran-payroll` | Tampilan tabel dirapikan: header, tipografi, dan label status | — |

## Diagram baru

| File | Pertanyaan yang dijawab | Keputusan terkait |
|---|---|---|
| `gambar-2-6-1-swimlane-end-to-end` | Siapa melakukan apa, dalam urutan apa, dari lead sampai pembayaran — satu swimlane lintas CRM, SCM, HRM, Keuangan, dan pihak eksternal | semua |
| `gambar-2-6-2-peta-api` | Endpoint mana yang di-*serve* Keuangan, mana yang dipanggil Keuangan ke mitra (termasuk callback VDN ke SCM), mana yang internal | D01–D15 |
| `gambar-2-6-3-dp-credit-note` | Bagaimana DP menjadi liabilitas dan credit note mengurangi piutang, lengkap dengan klaim balik ke supplier | D04, D05, D14 |
| `gambar-2-6-4-anggaran-konsinyasi` | Kapan anggaran bahan dilepas dan kapan utang konsinyasi diakui | D06, D11, D14 |
| `gambar-2-6-5-status-close` | Status boundary dipetakan ke status internal, serta alur maker–checker dan period close | D07, D08, D12 |

---

## Standar visual yang dipakai

- **Peran warna**: biru = Keuangan, hijau = SCM, kuning = CRM, ungu = HRM, abu = pihak eksternal/internal. Cluster dan node memakai peran yang sama, sehingga warna tidak lagi ambigu antara Keuangan dan SCM.
- **Dominan netral**: latar putih dan isi kotak cerah; warna jenuh hanya untuk garis tepi, keputusan, dan status.
- **Tipografi**: satu keluarga font (Noto Sans). Node 14 pt, cluster 13 pt, edge 11 pt, tabel 12 pt. Tiga tingkat hierarki, bukan satu ukuran untuk semua.
- **Ukuran**: dpi 130, margin dan jarak diperketat supaya SVG/PNG tetap terbaca saat disisipkan ke dokumen.
- **Kontras**: teks node 6,69:1 sampai 11,12:1; header tabel 5,42:1 di skema lama dan lebih tinggi di skema baru — semuanya di atas ambang 4,5:1 WCAG AA.
- **Arah panah**: panah padat untuk alur utama, putus-putus untuk retry atau ketergantungan tak langsung, dan tak tampak untuk merapikan tata letak swimlane.
- **Bahasa**: label kalimat kecil (*sentence case*), angka memakai titik sebagai pemisah ribuan sesuai format laporan, status memakai nama kontrak (`SHIPPED`, bukan campuran `Dikirim`).

### Layout padat A–C (2026-11-22)

Berasal dari permintaan "simetris, compact, tulisan tidak bertumpuk". Berlaku untuk `gambar-2-1-1-arsitektur`, `gambar-2-6-1-swimlane-end-to-end`, dan `gambar-2-6-2-peta-api`.

- Helper baru: `theme_compact()`, `wrap_label()`, `esc_lines()`, dan `legend_table()` di `gen_diagram_graphviz.py`.
- Dua kolom tetap: mitra kiri, Keuangan kanan; lebar cluster dan node distandardisasi.
- Daftar endpoint panjang dipindah ke tabel legenda; label edge maksimal dua baris.
- Swimlane memakai satu tabel HTML berlajur lima kolom; urutan mengikuti nomor, callback dicatat di kaki tabel.
- `splines=ortho`, `nodesep=0.22`, `ranksep=0.40`, font node 13 pt / edge 10 pt / sel tabel 9 pt.
- Hasil: arsitektur 2215×1352 px, swimlane 1625×1406 px, peta API 1279×1107 px; ketiganya terbaca tanpa tumpang tindih.

### Layout padat D–E (2026-11-22)

Berlaku untuk `gambar-2-4-1-limit-kredit`, `gambar-2-4-2-invoice-pelunasan`, `gambar-2-6-3-dp-credit-note`, `gambar-2-6-4-anggaran-konsinyasi`, `gambar-2-6-5-status-close`, dan `gambar-2-1-2-erd`.

- Helper baru: `flow_table()` — satu tabel HTML dengan lajur No, Pemicu/Mitra, panah, dan Aksi Keuangan/Hasil.
- Alur D tidak lagi memakai edge melengkung; urutan dibaca dari nomor baris dan panah antarlajur.
- ERD memakai font 8 pt pada sel, padding 2, relasi tanpa label 1:N, serta grid 2 kolom × 3 baris cluster.
- Hasil: 2.4.1 1145×392 px, 2.4.2 1145×741 px, 2.6.3 1145×695 px, 2.6.4 1145×536 px, 2.6.5 1145×718 px, ERD 2748×794 px.
- Pada pass 2026-11-22, semua 26 path di `API-CONTRACT.md` hadir di kumpulan file DOT.

### Layout padat F–G (2026-11-22)

Berlaku untuk `gambar-2-2-1-persetujuan-anggaran`, `gambar-2-3-1-pembayaran-payroll`, `gambar-2-5-1-kredensial-audit-log`, serta tabel UI `gambar-2-2-2-riwayat-anggaran`, `gambar-2-3-2-daftar-tagihan-payroll`, `gambar-2-3-3-status-pembayaran-payroll`, `gambar-2-4-3-pencatatan-pembayaran`, dan `gambar-2-5-2-audit-log`.

- Alur F memakai `flow_table()` yang sama dengan grup D: tiga diagram kini 1145 px lebar, tanpa edge melengkung.
- `ui_table()` dipadatkan: `CELLPADDING=4`, judul 13 pt, header 11 pt, isi 11 pt, catatan 10 pt.
- Hasil: 2.2.1 1145×657 px, 2.3.1 1145×718 px, 2.5.1 1145×522 px. Tabel G berkisar 817–1118 px lebar dan 253–393 px tinggi.
- Seluruh 17 diagram Bab II sekarang memakai layout padat yang konsisten.

### Keterbacaan font (2026-11-22)

- Font sumber dinaikkan: tabel alur 9 → 14 pt, tabel UI 11 → 13 pt, swimlane 9 → 20 pt.
- Arsitektur dan peta API diubah ke `flow_table()` agar lebar natural turun di bawah 700 pt.
- ERD disederhanakan menjadi daftar nama tabel per kelompok; kolom kunci tetap dijelaskan di teks proposal.
- `LEGIBILITY_MIN_PT = 7`; generator mencetak `font efektif … pt [OK/LOW]` untuk tiap diagram.
- Hasil: mayoritas 8–11 pt. ERD 6,2 pt dan swimlane 7,2 pt menjadi pengecualian yang tercatat.





---

## Cara memeriksa hasil

1. Jalankan generator Graphviz; 2.1.2 tidak termasuk karena memakai Draw.io.
2. Pastikan tiap nama Graphviz punya `.dot`, `.svg`, `.png`; ERD punya `.drawio`, `.svg`, `.png`.
3. Ekspor ERD dengan perintah Draw.io di atas.
4. Buka `gambar-2-6-1-swimlane-end-to-end.png` untuk memeriksa keterbacaan swimlane.
5. Cocokkan endpoint di `gambar-2-6-2-peta-api.svg` dengan tabel di `API-CONTRACT.md`; pastikan callback VDN `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` dan key `vendor-debit-note:{complaint_id}` tercantum.

Hasil pemeriksaan 2026-11-20: 17 nama diagram, masing-masing memiliki `.dot`, `.svg`, dan `.png`. 25 path unik di `API-CONTRACT.md` sama persis dengan 25 path di kumpulan file DOT — tidak ada yang kurang atau lebih.

Pemeriksaan 2026-11-22: grup A–G diregenerasi dengan layout padat dan font diperbesar. Semua 17 PNG diperiksa langsung: tidak ada teks yang bertumpuk. Font efektif mayoritas 8–11 pt; ERD tetap ~6 pt karena kepadatan tujuh kelompok tabel. Generator mencetak status `[OK]`/`[LOW]` dengan ambang 7 pt. Nama file tidak berubah.

Pemeriksaan 2026-11-23: 8 gambar graph/flowchart/ERD dicek di PDF tab Keuangan; caption 12 gambar berada di halaman yang sama. 2.1.2 tidak punya `.dot`; sumbernya `.drawio`. Empat mockup UI dan lima gambar 2.6.x tetap tabel.

Pemeriksaan 2026-11-24: peta API memuat callback VDN `POST /api/v1/external/vendor-debit-notes/{debit_note_no}` dengan key `vendor-debit-note:{complaint_id}`; 27 path unik di `API-CONTRACT.md` hadir di kumpulan file DOT (22 served + 5 callback).
