# AGENTS.md — Proposal 4 Divisi

Workspace proposal untuk PT Panata Jaya Mandiri: CRM, HRM, Keuangan, SCM. Isinya dokumen dan generator, bukan kode aplikasi. Tujuan repo: keempat proposal memakai satu kontrak, satu kosakata, dan satu alur status.

## 1. Sumber kebenaran

Baca file ini sebelum mengubah klaim bisnis, path, field, atau status:

| File | Isi | Picu baca |
|---|---|---|
| `HASIL-DISKUSI-FINAL.md` | Keputusan `D01`–`D15`, alur bisnis, pemetaan status, glossary | Mengubah aturan bisnis atau status |
| `API-CONTRACT.md` | Permukaan endpoint Keuangan, idempotency, error, transport | Menyebut path atau field Keuangan |
| `SINKRONISASI-4-DIVISI.md` | Delta per divisi, teks pengganti, item terbuka | Menyunting proposal divisi mana pun |
| `DIAGRAM-INDEX.md` | Daftar diagram dan generator | Mengubah gambar Bab II |
| `PATCH-GOOGLE-DOCS.md` / `.docx` | Patch copy-paste empat tab Google Doc | Mengedit Google Doc |
| `PATCH-KEUANGAN.md` / `.docx` | Patch fokus tab Keuangan; path otomatis sudah dijalankan | Menyunting tab Keuangan |
| `WORKFLOW-GOOGLE-DOCS.md` | Prosedur eksekusi patch ke Google Doc lewat MCP: batas tab, indeks tabel, `dryRun`, verifikasi | Menyunting atau mengulang eksekusi patch Google Doc |
| `proposal-final/INDEX.md` dan `*.md` di folder itu | Transkrip Markdown dari empat PDF proposal final; turunan, bukan sumber kebenaran | Membaca dan mencari isi proposal final |
| `API-ENDPOINT-MATRIX.md` / `.docx` | Ringkasan sinkron endpoint empat divisi: resource, path final, kondisi di tiap PDF, endpoint internal, callback, idempotency key, dan pemetaan status; turunan dari tiga dokumen kanonik | Menjawab path/method/key/status lintas divisi sebelum menyunting proposal |
Google Doc dan `Proposal UAS IAK_Kelompok 7.pdf` adalah **salinan keluaran**, bukan sumber. Jangan menyalin klaim darinya tanpa mencocokkan ke tiga file di atas. Transkrip Markdown di `proposal-final/` juga salinan turunan; mulai dari `proposal-final/INDEX.md`.

`proposal-final/{crm,hrm,keuangan,scm}.md` memuat `source_path:` absolut hasil ekstraksi. Itu metadata, bukan acuan lokasi: PDF sumbernya ada di folder yang sama dan ikut ter-track. Jangan membuka file lewat path absolut tersebut. Saat menyentuh file itu atau memindahkan repo, normalisasi `source_path` menjadi path relatif repo (mis. `proposal-final/Proposal UAS IAK_Kelompok 7.pdf`); jangan menulis path absolut baru.

## 2. Aturan sinkron

- Perubahan keputusan menyentuh tiga dokumen kanonik dan turunannya dalam satu perubahan: `HASIL-DISKUSI-FINAL.md`, `API-CONTRACT.md`, `SINKRONISASI-4-DIVISI.md`, lalu regenerasi `API-ENDPOINT-MATRIX.md` dan `API-ENDPOINT-MATRIX.docx`. Jangan hanya mengubah salah satunya.
- Satu istilah, satu makna. Pakai nama dari glossary `HASIL-DISKUSI-FINAL.md`; jangan membuat sinonim baru.
- Path, field, kode status, dan idempotency key hanya boleh berasal dari `API-CONTRACT.md`. Item yang belum diputuskan dicantumkan di bagian 6 `SINKRONISASI-4-DIVISI.md` dan ditandai **usulan**.
- Uang selalu `amount_minor` integer + `currency: "IDR"`. PPN 11%. Termin default 30 hari.
- Status boundary: `OrderStatus` dan `PaymentStatus` seperti bagian 1.2 `SINKRONISASI-4-DIVISI.md`. Status internal tiap modul tetap, dipetakan di boundary.

## 3. Tata letak

| Artefak | Sumber | Keluaran |
|---|---|---|
| Proposal CRM/HRM/Keuangan/SCM | `gen_crm.py`, `gen_hrm.py`, `gen_keuangan.py`, `gen_scm.py` | `proposal-*.docx` |
| Diagram Bab II | `gen_diagram_graphviz.py` + `diagram/gambar-2-1-2-erd.drawio` | `.dot/.svg/.png`; ERD `.drawio/.svg/.png` |

Jangan menyunting `.docx`, `.dot`, `.svg`, `.png`, atau `.drawio` langsung. Ubah generator/sumber lalu regenerasi.

## 4. Workflow

1. Baca bagian divisi yang relevan di `SINKRONISASI-4-DIVISI.md` dan tabel kontrak di `API-CONTRACT.md`.
2. Sunting generator `gen_<divisi>.py`; pertahankan struktur blok yang sudah ada.
3. Regenerasi dengan `python3 gen_<divisi>.py`. `python3` sistem memiliki `python-docx`; venv `uv` belum.
4. Verifikasi: tidak ada path lama (`/credit-check`, `/invoices`, `/v1/payroll/disbursement`, `/v1/anggaran/cek-rekrutmen`), setiap path baru ada di `API-CONTRACT.md` atau ditandai usulan.
5. Bila keputusan berubah, perbarui `HASIL-DISKUSI-FINAL.md`, `API-CONTRACT.md`, dan `SINKRONISASI-4-DIVISI.md` pada perubahan yang sama.

Selesai berarti: docx target sudah diregenerasi, tidak ada path atau status yang bertentangan dengan kontrak, dan `SINKRONISASI-4-DIVISI.md` mencerminkan kondisi terbaru.

### Gaya dan keterbacaan diagram

Sebelum membuat atau mengubah diagram Bab II, baca `DIAGRAM-GRAPHVIZ-RULES.md`. File itu sumber kebenaran untuk bentuk, warna, font, tata letak, dan verifikasi. Generator Graphviz mencetak `font efektif … pt [OK/LOW]` untuk 16 diagram; ERD 2.1.2 memakai Draw.io dan dicek terpisah.

## 5. Batas dengan repo kode

`../Keuangan-Manufaktur/`, `../CRM-Manufaktur/`, `../HRM-Manufaktur/`, dan `../SCM-Manufaktur/` adalah repo implementasi. Kontrak di sini sumber kebenaran untuk keempatnya; alur sinkron lintas repo ada di `../AGENTS.md`. Jangan menulis kode aplikasi di workspace ini; jangan mengubah kode di sana saat tugasnya proposal.

## 6. Perintah

```bash
python3 gen_crm.py
python3 gen_hrm.py
python3 gen_keuangan.py
python3 gen_scm.py
python3 gen_patch.py   # PATCH-GOOGLE-DOCS.md -> .docx
python3 gen_endpoint_matrix.py   # API-ENDPOINT-MATRIX.md -> .docx

# diagram (butuh graphviz; generator memakai dot lokal bila perlu)
uv run --with graphviz python gen_diagram_graphviz.py
drawio -x -f png -s 2 -o diagram/gambar-2-1-2-erd.png diagram/gambar-2-1-2-erd.drawio
```
