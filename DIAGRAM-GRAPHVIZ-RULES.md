# Aturan Diagram Graphviz — Modul Keuangan

File ini sumber kebenaran **gaya** diagram Bab II Keuangan. Tujuannya: agent lain bisa membuat dan mereplikasi diagram dengan hasil yang sama tanpa menebak. Baca ini sebelum membuat atau mengubah diagram, lalu ikuti `DIAGRAM-INDEX.md` untuk daftar file dan status terkini.

Referensi lain yang wajib dicocokkan: `AGENTS.md` (sinkronisasi dan path), `API-CONTRACT.md` (endpoint/field), `HASIL-DISKUSI-FINAL.md` (status dan aturan bisnis).

## 1. Lima sifat yang harus terlihat

| Sifat | Terjemahan konkret di gambar |
|---|---|
| Sederhana | Satu node = satu ide. Maksimal empat kata per node. Tanpa dekorasi, shadow, gradient, atau legenda yang tidak dipakai. |
| Langsung ke poin | Alur utama dibaca dari atas ke bawah. Mulai → proses → keputusan → hasil → Selesai. Nomor urut hanya dipakai bila urutan tidak bisa dibaca dari panah. |
| Tulisan jelas | Noto Sans, satu keluarga font. Teks tidak bertumpuk, tidak terpotong, dan tidak menempel pada garis. |
| Bentuk benar | Bentuk mengikuti makna: terminator, proses, keputusan, basis data, catatan — bukan kotak semua. |
| Karakteristik benar | Warna peran konsisten, panah berarah, label cabang `Ya`/`Tidak`, garis putus-putus hanya untuk retry/posting/release/callback. |

## 2. Sumber kebenaran bentuk

- Jangan menyunting `.dot`, `.svg`, `.png`, atau `.drawio` langsung. Ubah generator atau sumber Draw.io, lalu ekspor ulang.
- Nama file tetap: `gambar-2-<bab>-<subbab>-<slug>.<ekstensi>`. Slug memakai hyphen, bukan spasi atau huruf kapital di nama file.
- Path, field, kode status, dan idempotency key hanya boleh berasal dari `API-CONTRACT.md`. Kalau belum diputuskan, tandai **usulan**.
- Gambar di Google Docs adalah salinan keluaran. Sumbernya `diagram/`, bukan sebaliknya.

## 3. Bentuk dan makna

| Makna | Bentuk Graphviz | Catatan |
|---|---|---|
| Mulai / Selesai | `shape="box", style="rounded,filled"`, `kind="dark"` | Teks putih; lebar `0.9`. |
| Proses | `shape="box", style="filled"` | Kotak sudut tajam. `kind` mengikuti pemilik aksi. |
| Keputusan | `shape="diamond"` | Wajib dua cabang berlabel `Ya` dan `Tidak`. |
| Basis data | `shape="cylinder", style="filled"` | Hanya untuk penyimpanan, misalnya SQLite. |
| Log / dokumen | `shape="note", style="filled"` | Untuk audit log atau catatan hasil. |
| Input/output | `shape="parallelogram"` | Dipakai bila node benar-benar menerima data dari luar. |
| Kelompok peran | `cluster(...)` | Nama harus diawali `cluster_`. Cluster hanya untuk pengelompokan, bukan hiasan. |

## 4. Warna

`C` di `gen_diagram_graphviz.py` adalah satu-satunya sumber warna node. Jangan membuat hex baru.

| `kind` | Isi | Garis tepi | Teks |
|---|---|---|---|
| `fin` | `#E6F0FA` | `#1D4ED8` | `#153A63` |
| `hrm` | `#EDE9FE` | `#6D28D9` | `#3B1A75` |
| `crm` | `#FEF3C7` | `#B45309` | `#6B3A05` |
| `scm` | `#DCFCE7` | `#15803D` | `#134E2A` |
| `dec` | `#FFF1D6` | `#C27914` | `#7A4A05` |
| `ok` | `#D1FAE5` | `#047857` | `#065F46` |
| `bad` | `#FEE2E2` | `#B91C1C` | `#7F1D1D` |
| `neutral` | `#F1F5F9` | `#475569` | `#1E293B` |
| `dark` | `#1E293B` | `#1E293B` | `#FFFFFF` |

Warna cluster memakai `CLUSTER_TINT`: `fin` `#EFF6FF/#1D4ED8/#1E3A8A`, `hrm` `#FAF8FF/#7C3AED/#5B21B6`, `crm` `#FFFBEB/#D97706/#92400E`, `scm` `#F0FDF4/#16A34A/#166534`, `neutral` `#F8FAFC/#94A3B8/#475569`.

Aturan garis:

- Garis panah utama memakai abu `#64748B`.
- Cabang `Ya` memakai `C["ok"][1]`; cabang `Tidak` memakai `C["bad"][1]`.
- Retry, posting, release, dan callback memakai `dashed=True` dengan warna netral. Jangan memakai putus-putus untuk alur normal.
- Label garis memakai `labelBackgroundColor=#FFFFFF` agar garis tidak memotong teks.

## 5. Teks

- `FONT = "Noto Sans"` untuk semua diagram.
- `wrap_label(teks, width=26, max_lines=3)` untuk label panjang. Potong kata, bukan huruf; tanda `…` hanya bila terpaksa.
- Font sumber: arsitektur 13 pt, flowchart 11 pt, tabel UI 13 pt, tabel alur opsional 14 pt, swimlane opsional 20 pt.
- Target font efektif 9 pt; batas minimum 7 pt.
- Font efektif = `font_sumber × lebar_tampil ÷ (lebar_png × 72/130)`. `lebar_tampil` = 425 pt, kecuali gambar dibatasi tinggi 520 pt (lihat §8).
- Jangan mengecilkan font untuk mengejar kerapian. Perpendek teks atau pecah menjadi dua baris.
- Label node maksimal tiga baris. Label garis maksimal dua kata kecuali endpoint API; endpoint boleh dipecah menjadi tiga baris.

Contoh label yang benar: `HRM kirim PayrollAccrual\nPOST /v1/payroll-accruals`. Contoh yang salah: `HRM menghitung payroll pokok, tunjangan, lembur, komisi, lalu mengirim rekap ke Keuangan`.

## 6. Layout Graphviz

### Aturan umum

- Pakai helper yang sudah ada: `theme`, `box`, `diamond`, `cluster`, `arrow`, `same_rank`, `wrap_label`. Jangan menulis atribut Graphviz mentah bila helper sudah mencakupnya.
- `same_rank` hanya untuk menyejajarkan cabang. Jangan memakainya untuk node di dalam cluster; deklarasikan di dalam blok cluster itu.
- Edge mundur (retry) memakai `constraint=False` agar tidak merusak urutan rank.
- Dua cabang keputusan ditempatkan searah dengan `same_rank(g, "ya", "tidak")`.
- Setiap fungsi diagram mengembalikan `graphviz.Digraph`; daftarkan di `DIAGRAMS` lalu regenerasi.

### Flowchart

Parameter tetap:

```python
theme(g, rankdir="TB")
g.attr(splines="polyline", nodesep="0.20", ranksep="0.26")
g.attr("node", fontsize="11", margin="0.07,0.04")
```

Pola node:

```python
box(g, "start", "Mulai", "dark", shape="box", style="rounded,filled", width="0.9")
box(g, "aksi", wrap_label("Aksi singkat\nBARIS kedua", 28), "fin", style="filled")
diamond(g, "d1", "Syarat\ncukup?", "dec")
arrow(g, "d1", "ya", label="Ya", color=C["ok"][1])
arrow(g, "d1", "tidak", label="Tidak", color=C["bad"][1])
```

Alur yang berlaku di semua flowchart: `Mulai` → satu node per aksi → keputusan dua cabang → gabung hasil → `Selesai`. Aksi oleh mitra memakai warna mitra; aksi Keuangan memakai `fin`.

### Arsitektur (2.1.1)

Parameter tetap:

```python
theme(g, rankdir="TB", compound=True)
g.attr(splines="ortho", nodesep="0.35", ranksep="0.42")
g.attr("node", fontsize="13", margin="0.12,0.06")
```

Susun tiga kelompok: node `staf` di luar cluster, `cluster_mitra` berisi HRM/CRM/SCM, `cluster_fin` berisi UI → REST API → layanan → integration hub → basis data. Panah partner ke API diberi label endpoint ringkas. Panah hub ke basis data memakai `dashed=True` dan label `audit log`. Callback ke mitra diwakili teks di dalam node hub; jangan menggambar tiga panah panjang yang memotong cluster.

### Tabel UI

Empat gambar tetap tabel karena memang layar: `2.2.2`, `2.3.2`, `2.3.3`, `2.5.2`. Pakai `ui_table` dengan font 13 pt dan satu baris contoh data. Lima gambar opsional `2.6.x` juga tetap `flow_table`/`legend_table` dan belum disisipkan ke dokumen.

## 7. ERD memakai Draw.io

Graphviz tidak dipakai untuk `2.1.2`. Sumbernya `diagram/gambar-2-1-2-erd.drawio`.

- Kanvas 620 × 580 px, grid 3 kolom × 4 baris.
- Kotak entitas 160 × 100 px; `x = {1: 10, 2: 220, 3: 430}`, `y = {1: 45, 2: 180, 3: 315, 4: 450}`.
- Header entitas 13 px, baris kunci 11 px, label relasi 10 px, subtitle 10 px.
- Warna header mengikuti `C`: anggaran/payroll `hrm`, utang `scm`, jurnal `fin`, piutang `crm`.
- Tampilkan 12 entitas inti: `budget_reservations`, `payroll_accruals`, `journal_entries`, `journal_lines`, `purchase_orders`, `goods_receipts`, `vendor_bills`, `invoices`, `invoice_items`, `customer_advances`, `credit_notes`, `payments`. Tabel lain tetap tercantum di Tabel 2.1, bukan di gambar.
- Subtitle wajib: `Entitas inti dan relasi kunci; daftar lengkap tabel ada di Tabel 2.1.`
- Relasi memakai label kardinalitas `1:N` atau `N:1`, tanpa arrowhead. Posting/release memakai `dashed=1` dan label `posting`/`release`.
- Port eksplisit wajib bila satu entitas memancarkan banyak garis, misalnya `invoices` ke `invoice_items`, `payments`, dan `credit_notes`. Port mencegah label menimpa teks.

Ekspor:

```bash
drawio -x -f png -s 2 -o diagram/gambar-2-1-2-erd.png diagram/gambar-2-1-2-erd.drawio
drawio -x -f svg -o diagram/gambar-2-1-2-erd.svg diagram/gambar-2-1-2-erd.drawio
```

## 8. Memasang gambar ke Google Docs

- Petakan gambar lewat **caption**, bukan indeks. Indeks berubah saat teks diedit.
- Delapan gambar graph menggantikan gambar lama: `2.1.1`, `2.1.2`, `2.2.1`, `2.3.1`, `2.4.1`, `2.4.2`, `2.4.3`, `2.5.1`. Empat tabel UI jangan disentuh.
- Logo dan caption tidak diubah, kecuali caption `2.4.2` yang kini `Gambar 2.4.2 Penerbitan Invoice dari Sales Order`.
- Lebar tampil 425,2 pt. Bila tinggi yang dihasilkan melebihi 520 pt, pakai tinggi 520 pt dan lebar proporsional.
- Jangan mengandalkan `keepWithNext` saja untuk gambar 600 pt: Docs memindahkan caption ke halaman berikutnya. Batasi tinggi 520 pt.
- Ganti gambar dengan satu `batchUpdate` atomik per gambar: `insertInlineImage` pada `startIndex` lama dengan `objectSize`, lalu `deleteContentRange` pada `[startIndex + 1, endIndex + 1]`. Pasangan ini netral panjang, sehingga indeks gambar lain tetap berlaku dalam satu batch.
- Sertakan `writeControl.requiredRevisionId` dari hasil `documents.get` terakhir.
- Terapkan `keepWithNext` pada paragraf gambar agar caption tetap menempel.
- Upload PNG ke folder Drive sementara, beri izin `anyone/reader`, pakai `webContentLink` sebagai URI, lalu hapus file/folder setelah batch. Docs menyimpan salinan gambar.
- Verifikasi dengan membaca ulang ukuran inline object dan mengekspor PDF. Caption harus berada di halaman yang sama dengan gambar.

## 9. Verifikasi sebelum selesai

1. Jalankan `uv run --with graphviz python gen_diagram_graphviz.py`. Tiap nama Graphviz harus tercetak dengan `font efektif … pt [OK/LOW]`.
2. Ekspor ERD memakai dua perintah Draw.io di §7.
3. Buka PNG yang dihasilkan. Cek: tidak ada teks bertumpuk, tidak ada kotak yang terpotong, setiap keputusan punya dua cabang berlabel, warna sesuai peran.
4. Hitung ulang font efektif memakai lebar tampil aktual (§5). Tolak bila di bawah 7 pt.
5. Pasang ke dokumen memakai §8. Ekspor PDF dan pastikan 12 caption berada di halaman yang sama dengan gambarnya.
6. Perbarui `DIAGRAM-INDEX.md` bila bentuk, sumber, atau status gambar berubah. Daftar isi Google Doc diperbarui manual oleh pemilik dokumen.

Selesai berarti: generator bersih, PNG/SVG/Draw.io sesuai, dokumen sudah diverifikasi, dan tidak ada file sementara tertinggal.
