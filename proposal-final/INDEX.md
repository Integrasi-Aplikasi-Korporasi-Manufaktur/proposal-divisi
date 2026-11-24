# Indeks Transkrip Proposal Final — 4 Divisi

PT Panata Jaya Mandiri · Integrasi Aplikasi Korporasi · 2026

Folder ini memuat transkrip Markdown dari empat PDF proposal final. Transkrip dibuat 2026-11-24 dengan `pdftotext -layout` dari teks native PDF; tidak ada OCR dan tidak ada ringkasan. Tujuannya agar agent bisa membaca dan mencari isi proposal tanpa membuka biner PDF.

## Peta berkas

| Divisi | Kelompok | PDF sumber | Transkrip | Halaman | Isi utama Bab II |
|---|---|---|---|---:|---|
| SCM | 8 | `Proposal Kelompok 8_scm.pdf` | [`scm.md`](scm.md) | 16 | Integrasi korporasi, BOM, persediaan, purchase order, REST API, arsitektur dan endpoint SCM |
| CRM | 7 | `Proposal UAS IAK_Kelompok 7.pdf` | [`crm.md`](crm.md) | 16 | Posisi CRM, fitur, alur kerja, status sales order dan pemiliknya, rancangan database, integrasi API |
| HRM | 12 | `Rancangan_Sistem_HRM_Kelompok12.pdf` | [`hrm.md`](hrm.md) | 20 | Arsitektur, modul karyawan dan K3, absensi/lembur/cuti, rekrutmen, payroll, integration hub dan audit log |
| Keuangan | 2 | `UAS IAK GRUP 2 MANUFAKTUR.pdf` | [`keuangan.md`](keuangan.md) | 27 | Arsitektur dan basis data, anggaran rekrutmen, payroll, limit kredit dan invoice, audit log, pertukaran data dengan SCM |

## Batas sumber kebenaran

Transkrip ini **turunan**, bukan sumber klaim. Sebelum memakai path, field, status, atau angka dari transkrip untuk kode atau dokumen, cocokkan dengan:

| Dokumen | Yang dikunci |
|---|---|
| [`../HASIL-DISKUSI-FINAL.md`](../HASIL-DISKUSI-FINAL.md) | Keputusan `D01`–`D15`, alur bisnis, status boundary, glossary, skenario demo |
| [`../API-CONTRACT.md`](../API-CONTRACT.md) | Endpoint yang di-serve Keuangan, callback ke mitra, idempotency key, error, transport |
| [`../SINKRONISASI-4-DIVISI.md`](../SINKRONISASI-4-DIVISI.md) | Delta per divisi, teks pengganti, item terbuka |
| [`../API-ENDPOINT-MATRIX.md`](../API-ENDPOINT-MATRIX.md) | Ringkasan endpoint empat divisi: resource, path final, kondisi di tiap PDF, internal/callback, idempotency key, dan pemetaan status; turunan dari tiga dokumen di atas |

`../AGENTS.md` menjelaskan arah sinkronisasi: `proposal-divisi → Google Doc`. Dokumen lanjutan itu lebih baru daripada keempat proposal; `SINKRONISASI-4-DIVISI.md` merinci bagian proposal yang belum tersinkron, misalnya `credit_limit_minor`, DP, *credit note*, `MaterialConsumption`, `PaymentStatus`, dan path `/v1`. Karena itu, ketiadaan atau keberadaan sebuah field di transkrip tidak menentukan kontrak akhir.

Catatan khusus: `Proposal UAS IAK_Kelompok 7.pdf` berisi bagian CRM saja dan berstatus salinan keluaran, bukan sumber. Transkrip mempertahankan inkonsistensi sumber apa adanya, termasuk perbedaan judul subbab antara daftar isi dan isi.

## Bentuk transkrip

Setiap file diawali front matter berisi `source`, `source_path`, `pages`, `extracted_at`, `method`, `status`, dan penunjuk ke tiga dokumen kanonik di atas. Isi dibagi per halaman dengan penanda `## Halaman N` sesuai nomor halaman PDF. Tabel yang jelas ditulis sebagai tabel Markdown; blok yang tidak jelas dibiarkan sebagai teks monospace. Gambar dan diagram yang tidak terbaca sebagai teks diberi placeholder `> [Gambar: ...]` memakai caption yang ada di dokumen.

## Cara pakai

- Telusuri topik lintas divisi: `grep -n "keyword" proposal-final/*.md`.
- Baca satu bagian: cari nomor halaman pada daftar isi transkrip, lalu lompat ke `## Halaman N` yang bersangkutan.
- Untuk pertanyaan kontrak atau keputusan, buka dokumen kanonik pada tabel di atas, bukan transkrip. Ringkasan endpoint lintas divisi ada di [`../API-ENDPOINT-MATRIX.md`](../API-ENDPOINT-MATRIX.md); versi DOCX untuk pembaca non-agent ada di `../API-ENDPOINT-MATRIX.docx`.
