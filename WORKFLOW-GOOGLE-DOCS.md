# Workflow — Menyunting Google Doc Proposal (tab Keuangan)

Dicatat 2026-11-25 setelah eksekusi patch Keuangan. Dokumen: `UAS IAK GRUP 2 MANUFAKTUR`, id `1XNfHdPGx2OlD9iPZig0VLUuSHLe4BNqeEQFPQL01Mpw`. Tab Keuangan: `t.0`. Tab lain tidak disentuh.

## 1. Sumber kebenaran

Sebelum menyunting, baca `AGENTS.md`, `HASIL-DISKUSI-FINAL.md`, `API-CONTRACT.md`, `SINKRONISASI-4-DIVISI.md`, dan `API-ENDPOINT-MATRIX.md`. Teks siap tempel ada di `PATCH-KEUANGAN.md` / `.docx`. PDF, DOCX lama, dan Google Doc adalah keluaran, bukan sumber klaim baru.

## 2. Kemampuan google-drive MCP v2.13.0

- Tidak ada tool `insertTableRow` / `addTableRow`. Permukaan tabel hanya `insertTable`, `editTableCell`, dan `styleDocTable`. Operasi `documents.batchUpdate.insertTableRow` tidak diekspos. Baris baru dibuat dengan hapus tabel lama lalu buat tabel baru.
- `findAndReplaceInDoc` mengompilasi `replaceText` yang mengandung `\n` menjadi delete+insert atomik. Selalu jalankan `dryRun` dengan `expectedCount` sebelum menulis.
- `deleterange` hanya menerima range struktural tabel yang persis (`[startIndex, endIndex]`). Rentang yang lebih pendek ditolak `Invalid deletion range`.
- Indeks tiap tab berdiri sendiri dan berubah setelah setiap tulis. `editTableCell`, `deleterange`, `insertTable`, `styleDocTable`, dan `findAndReplaceInDoc` wajib diberi `tabId`.
- Jangan pakai `getGoogleDocContent` untuk indeks tabel. Pakai `getGoogleDocStyleSummary --tabId t.0`, yang mencetak inventaris `tables:` dengan range struktural dan `revisionId` dari pembacaan yang sama.
- Setelah `insertTable`, indeks awal tabel bisa bergeser dari nilai yang dikirim. Cek ulang lewat `getGoogleDocStyleSummary` sebelum mengisi sel.
- Jangan pakai `updateGoogleDoc`: ia mengganti seluruh isi tab dan menghilangkan gambar serta format.

## 3. Urutan yang dipakai

1. Rekam baseline: `getDocumentInfo` (`revisionId`, Drive version) dan `listDocumentTabs --includeContent`. Baseline 2026-11-25: CRM 17352, HRM 13629, Keuangan 17457, SCM 5842 karakter; `revisionId` `AHj4eMSWq…`.
2. Ambil range tabel dari `getGoogleDocStyleSummary --tabId t.0`.
3. Untuk setiap tabel yang diubah: `deleterange` → `insertTable` → baca ulang indeks aktual → `editTableCell` per sel → `styleDocTable`.
4. Untuk paragraf: `findAndReplaceInDoc` satu per satu, `dryRun` + `expectedCount` dulu, lalu tulis dengan `ifRevisionId` yang baru.
5. Verifikasi: string baru muncul, string lama bertemu 0 kali, tab CRM/HRM/SCM punya jumlah karakter identik dengan baseline, `revisionId` berubah.

Nilai yang dipakai pada 2026-11-25 (nilai bersifat spesifik revisi; jangan disalin ke revisi lain tanpa dibaca ulang):

| Target | Range lama | Aksi | Indeks actual setelah insert |
|---|---|---|---|
| Tabel 2.3 | `[8936-9854]` 14×4 | hapus, `insertTable 23 4 8936`, isi 92 sel | `8937` |
| Tabel 2.4 | `[9912-10233]` 4×4 | hapus, `insertTable 6 4 9912`, isi 24 sel | `9913` |

Patch paragraf yang diterapkan: K-F1 (kesetaraan `run_id`/`payroll_run_id`/`batch_code`), K-I (`PARTIALLY_PAID` vs `PARTIAL`, `FAILED`), K-K1 (callback `VendorDebitNote`), K-M (daftar 16 *idempotency key*). Tiap anchor sudah diverifikasi `dryRun` = 1.

## 4. Contoh perintah

```bash
D=1XNfHdPGx2OlD9iPZig0VLUuSHLe4BNqeEQFPQL01Mpw
REV=$(mcp__google_drive_getdocumentinfo "$D" | awk '/Docs revisionId/{print $3}')

mcp__google_drive_getgoogledocstylesummary "$D" --tabId t.0 | grep '^tables:'
mcp__google_drive_deleterange "$D" --startIndex START --endIndex END \
  --tabId t.0 --ifRevisionId "$REV"
mcp__google_drive_inserttable "$D" ROWS 4 START --tabId t.0 --ifRevisionId "$REV"
mcp__google_drive_edittablecell "$D" AKTUAL_START R C \
  --textContent "..." --tabId t.0
mcp__google_drive_styledoctable "$D" AKTUAL_START --tabId t.0 --ifRevisionId "$REV" \
  --padding 4 --borderTop.color '#000000' --borderTop.width 1 \
  --borderBottom.color '#000000' --borderBottom.width 1 \
  --borderLeft.color '#000000' --borderLeft.width 1 \
  --borderRight.color '#000000' --borderRight.width 1

mcp__google_drive_findandreplaceindoc "$D" "teks lama" "teks baru" \
  --tabId t.0 --dryRun --expectedCount 1
mcp__google_drive_findandreplaceindoc "$D" "teks lama" "teks baru" \
  --tabId t.0 --expectedCount 1 --ifRevisionId "$REV"
```

Rollback: buka version history Google Docs dan pilih revisi sebelum eksekusi. Simpan `revisionId` baseline di checklist atas sebelum menulis.

## 5. Hasil eksekusi 2026-11-25

- `revisionId` akhir `AHj4eMT2GDDDqqBUrPjaB5d940pBmjRCs3cyGUSZ1PHcOcrc5E53dt33OuARt-4i0lgNaIhhYetUWRy45E8KegbriM_wLcdiWhlM-US8wE4`, Drive version 363.
- Tabel 2.3 menjadi 23×4 (header + 22 endpoint), Tabel 2.4 menjadi 6×4 (header + 5 callback).
- 22 path di Tabel 2.3 identik dengan `API-CONTRACT.md` §2 hasil `diff`; path lama bertemu 0 kali.
- Jumlah karakter tab tidak berubah di luar Keuangan: CRM 17352, HRM 13629, SCM 5842. Keuangan 19440.
- 13 gambar di tab Keuangan tetap ada; 16 baris *idempotency key* hadir.
