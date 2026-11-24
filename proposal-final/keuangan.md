---
source: "UAS IAK GRUP 2 MANUFAKTUR.pdf"
source_path: "/home/primarizki/project/proposal-divisi/proposal-final/UAS IAK GRUP 2 MANUFAKTUR.pdf"
pages: 27
extracted_at: 2026-11-24
method: "pdftotext -layout"
status: derived transcript
notes: "Sumber kebenaran: ../HASIL-DISKUSI-FINAL.md, ../API-CONTRACT.md, ../SINKRONISASI-4-DIVISI.md"
---

## Halaman 1

PROPOSAL FINAL PROJECT MK
INTEGRASI APLIKASI KORPORASI

Industri Manufaktur (PT Panata Jaya Mandiri)

Modul Keuangan

Disusun Oleh:
Kelompok 2 SD-A1 :

Primarizki Ahmad Hariyono               164231062

Ibrahim Ihram Hakim                   164231094

Lintang Gilardino Alfathoni             164241079

Azgan Rizal Sani                   164241108

PROGRAM STUDI S1 TEKNOLOGI SAINS DATA
FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN
UNIVERSITAS AIRLANGGA
SURABAYA
2026

## Halaman 2

DAFTAR ISI
BAB I
PENDAHULUAN............................................................................................................ 3
1.1 Keuangan pada Perusahaan Manufaktur............................................................... 3
1.2 Rumusan Masalah..................................................................................................4
1.3 Tujuan Penelitian................................................................................................... 4
BAB II
HASIL DAN PEMBAHASAN........................................................................................6
2.1 Perancangan Sistem............................................................................................... 6
2.1.1 Arsitektur Sistem.......................................................................................... 6
2.1.2 Rancangan Basis Data.................................................................................. 7
2.1.3 Teknologi dan Endpoint API........................................................................ 7
2.2 Persetujuan Anggaran Rekrutmen......................................................................... 9
2.2.1 Alur Persetujuan Anggaran.......................................................................... 9
2.2.2 Riwayat Permintaan Anggaran..................................................................... 9
2.3 Pembayaran Payroll............................................................................................. 10
2.3.1 Alur Pembayaran Payroll............................................................................10
2.3.2 Penerimaan Rekap Payroll..........................................................................10
2.3.3 Pembayaran dan Callback Status................................................................11
2.4 Penagihan dan Limit Kredit Pelanggan............................................................... 11
2.4.1 Pengecekan Limit Kredit............................................................................ 11
2.4.2 Penerbitan Invoice dari Sales Order........................................................... 11
2.4.3 Pencatatan Pembayaran dan Status Pelunasan........................................... 12
2.5 Integration Hub dan Audit Log........................................................................... 12
2.5.1 Kredensial Mitra......................................................................................... 12
2.5.2 Audit Log Pertukaran Data.........................................................................13
2.6 Pertukaran Data dengan SCM............................................................................. 13
BAB III
KESIMPULAN DAN REKOMENDASI.....................................................................13
3.1 Kesimpulan.......................................................................................................... 13
3.2 Rekomendasi....................................................................................................... 14

2

## Halaman 3

BAB I
PENDAHULUAN

1.1   Keuangan pada Perusahaan Manufaktur
Sistem keuangan dan akuntansi mencatat, mengendalikan, dan melaporkan arus
dana perusahaan, mulai dari penganggaran, penagihan piutang, dan pembayaran
kewajiban hingga pelaporan keuangan [1]. Pada perusahaan manufaktur, fungsi ini
menentukan kelancaran operasional: setiap pesanan pelanggan menghasilkan tagihan,
setiap tambahan tenaga kerja membutuhkan persetujuan anggaran, dan setiap gaji
karyawan harus dibayar tepat waktu sesuai hasil perhitungan. Studi kasus simulasi
praktikum yang digunakan adalah PT Panata Jaya Mandiri, perusahaan manufaktur
komponen otomotif berupa suku cadang. Seluruh alur bisnis pada laporan ini
merupakan asumsi simulasi praktikum dan bukan klaim atas proses bisnis aktual
perusahaan.

Data keuangan bergantung pada modul lain. Permintaan tambahan operator dari
HRM memerlukan persetujuan anggaran. Rekap payroll dari HRM harus dibayarkan,
lalu status pembayarannya harus kembali ke HRM. Sales order dari CRM menjadi dasar
penagihan, dan limit kredit pelanggan harus dicek sebelum pesanan diproses. Modul
SCM mengirim tagihan pembelian bahan baku dari supplier beserta data purchase order
dan penerimaan barang, serta biaya produksi per pesanan sebagai dasar harga pokok
penjualan. Tanpa integrasi, data ini dipindahkan manual melalui pesan, email, atau
spreadsheet sehingga rawan terlambat, tercatat dua kali, atau tidak sesuai.

Laporan ini membahas aplikasi Keuangan berbasis web yang dibangun
Kelompok 2 untuk PT Panata Jaya Mandiri. Aplikasi terdiri atas enam modul. Modul
Persetujuan Anggaran Rekrutmen menilai permintaan anggaran dari HRM dan
mengembalikan keputusan beserta nomor referensi. Modul Pembayaran Payroll
menerima rekap payroll dari HRM, mencatat pembayarannya, dan mengirim status
pembayaran kembali ke HRM. Modul Penagihan dan Limit Kredit Pelanggan mengecek
limit kredit, menerbitkan invoice dari sales order CRM, dan mencatat pelunasan. Modul
Utang Vendor dan HPP mencatat tagihan supplier dari SCM setelah dicocokkan dengan

3

## Halaman 4

pesanan pembelian dan penerimaan barang, serta mencatat biaya produksi. Modul
Jurnal dan Laporan Keuangan membentuk jurnal otomatis dari setiap transaksi dan
menyusun laporan laba rugi serta neraca. Modul Integration Hub dan Audit Log
mengatur kredensial mitra dan mencatat setiap pertukaran data.

Integrasi dengan HRM (Kelompok 12), CRM (Kelompok 7), dan SCM
(Kelompok 8) dilakukan melalui REST API berformat JSON [3] dengan autentikasi
Bearer Token. Setiap sistem memiliki basis data sendiri dan hanya berkomunikasi
melalui layanan yang disepakati, sesuai prinsip Service-Oriented Architecture (SOA)
[2]. Dengan integrasi ini, alur dari permintaan anggaran dan pesanan pelanggan sampai
pembayaran gaji dan pelunasan invoice berjalan otomatis dan tercatat.

1.2   Rumusan Masalah
Berdasarkan uraian yang telah dijelaskan, rumusan masalah dari penelitian ini
adalah sebagai berikut:

● Bagaimana membangun aplikasi Keuangan berbasis web untuk mengelola
persetujuan anggaran rekrutmen, pembayaran payroll, penagihan pelanggan,
limit kredit, utang vendor, dan laporan keuangan di PT Panata Jaya Mandiri?

● Bagaimana mengintegrasikan aplikasi Keuangan dengan sistem HRM, CRM,
dan SCM melalui REST API agar permintaan anggaran, tagihan payroll, limit
kredit, invoice, tagihan supplier, dan status pembayaran dapat dipertukarkan
secara otomatis?

● Bagaimana menjaga keamanan dan keterlacakan pertukaran data antara aplikasi
Keuangan dan sistem mitra?

1.3   Tujuan Penelitian
Berdasarkan rumusan masalah yang telah dijelaskan, tujuan dari penelitian ini
adalah sebagai berikut:

4

## Halaman 5

● Membangun aplikasi Keuangan berbasis web yang mengelola persetujuan
anggaran rekrutmen, pembayaran payroll, penagihan pelanggan, limit kredit,
utang vendor, dan laporan keuangan PT Panata Jaya Mandiri.
● Mengintegrasikan aplikasi Keuangan dengan sistem HRM, CRM, dan SCM
melalui REST API berformat JSON sehingga alur anggaran, pembayaran gaji,
dan penagihan berjalan otomatis.
● Menerapkan autentikasi OAuth dan Bearer Token serta pencatatan log integrasi
agar setiap pertukaran data antarsistem aman dan dapat ditelusuri.

5

## Halaman 6

BAB II
HASIL DAN PEMBAHASAN

2.1   Perancangan Sistem
2.1.1 Arsitektur Sistem

> [Gambar: Gambar 2.1.1 Arsitektur Sistem Keuangan dan Sistem Mitra]

Sistem Keuangan menjadi titik pertemuan arus dana dari tiga sistem mitra. HRM
mengirim permintaan anggaran rekrutmen dan rekap payroll, CRM mengirim

6

## Halaman 7

permintaan pengecekan limit kredit dan data sales order untuk ditagih, dan SCM
mengirim tagihan supplier dan biaya produksi per pesanan. Keuangan mengembalikan
keputusan anggaran, nomor referensi, status pembayaran, dan status pelunasan. Setiap
sistem memiliki basis data sendiri, dan Keuangan tidak pernah membaca atau
mengubah basis data mitra secara langsung. Pertukaran terjadi melalui REST API
berformat JSON dengan autentikasi Bearer Token, sesuai integrasi tingkat API dan
prinsip SOA [2], [3]. Aplikasi Keuangan terdiri atas empat lapisan. Lapisan tampilan
berisi dashboard dan halaman setiap modul yang dipakai staf Keuangan. Lapisan REST
API dipakai sistem mitra untuk mengirim dan mengambil data. Kedua lapisan tersebut
memakai lapisan layanan yang sama, sehingga aturan bisnis dan pembentukan jurnal
hanya ditulis satu kali. Basis data hanya diakses melalui lapisan layanan, sedangkan
pengiriman status ke mitra dan pencatatan log ditangani oleh Integration Hub.

7

## Halaman 8

2.1.2 Rancangan Basis Data

> [Gambar: Gambar 2.1.2 Rancangan Relasi Tabel Basis Data Keuangan]

Basis data Keuangan terdiri atas 19 tabel utama yang dikelompokkan seperti
pada Tabel 2.1, ditambah tabel company_profile untuk profil perusahaan dan tabel
mock_inbox untuk simulator mitra. Tabel journal_entries dan journal_lines menjadi
pusat pencatatan karena setiap transaksi payroll, piutang, utang, dan HPP membentuk
jurnal yang mengacu ke tabel accounts melalui kolom account_code. Data milik modul
lain tidak disalin sebagai tabel master, melainkan disimpan sebagai kode referensi, yaitu
batch_code dan employee_code dari HRM, sales_order_code dan customer_code dari

8

## Halaman 9

CRM, serta po_code dan supplier_code dari SCM. Gambar 2.1.2 hanya menampilkan
kolom kunci (PK dan FK) agar mudah dibaca.

Tabel 2.1 Kelompok Tabel Basis Data Keuangan

| Kelompok Data | Tabel |
| --- | --- |
| Anggaran | budget_reservations, material_budget_reservations |
| Payroll | payroll_accruals, journal_entries, journal_lines |
| Utang vendor | purchase_orders, goods_receipts, vendor_bills, material_consumptions, vendor_debit_notes |
| Piutang | invoices, invoice_items, customer_advances, credit_notes, payments |
| Pembayaran dan Close | payment_approvals, period_closes |
| Integrasi | callback_attempts, audit_logs |

2.1.3 Teknologi dan Endpoint API
Teknologi yang digunakan ditunjukkan pada Tabel 2.2. Endpoint yang
disediakan Keuangan untuk sistem mitra ditunjukkan pada Tabel 2.3, sedangkan
endpoint mitra yang dipanggil Keuangan ditunjukkan pada Tabel 2.4. Seluruh endpoint /
v1 wajib menyertakan header Authorization: Bearer <token> yang diperoleh melalui /
oauth/token. Permintaan tanpa token atau dengan token yang tidak valid ditolak dengan
kode 401 Unauthorized [4], [5]. Endpoint SCM masih bersifat usulan dan akan
disesuaikan dengan kontrak API Kelompok 8.

Tabel 2.2 Teknologi yang Digunakan

| Komponen | Teknologi |
| --- | --- |
| Backend & REST API | Python, FastAPI |
| Frontend | HTML, Jinja2, Tailwind CSS |
| Basis data | SQLite |
| Pertukaran data | REST API, JSON |
| Autentikasi API | OAuth client credentials dan Bearer Token |
| Dokumentasi API | Swagger UI / OpenAPI (/docs) |
| Deployment | Railway |
| Pengujian | Swagger UI dan simulator mitra (mock HRM, CRM, SCM) |

Tabel 2.3 Endpoint yang Disediakan Keuangan untuk Sistem Mitra

| Method | Path | Pemanggil | Fungsi |
| --- | --- | --- | --- |
| POST | /oauth/token | semua mitra | Tukar kredensial demo menjadi token |
| POST | /v1/budget-reservations | HRM | Reservasi komitmen gaji per cost center dan periode |
| POST | /v1/material-budget-reservations | SCM | Reservasi anggaran bahan saat PO |

9

## Halaman 10

| Method | Path | Pemanggil | Fungsi |
| --- | --- | --- | --- |
| POST | /v1/credit-checks | CRM | Hitung exposure terhadap limit |
| POST | /v1/customer-advances | CRM | Catat DP sebagai liabilitas |
| POST | /v1/invoices | CRM | Terbitkan invoice saat SHIPPED |
| POST | /v1/credit-notes | CRM | Potong piutang dari komplain kualitas |
| POST | /v1/purchase-orders | SCM | Kirim PO untuk three-way match |
| POST | /v1/goods-receipts | SCM | Kirim GR, harga, lot, kepemilikan |
| POST | /v1/vendor-bills | SCM | Ajukan tagihan supplier |
| POST | /v1/material-consumptions | SCM | Titik utang dan HPP konsinyasi |
| POST | /v1/production-costs | SCM | Biaya produksi per order |
| POST | /v1/payroll-accruals | HRM | Posting beban gaji dan utang gaji |

Tabel 2.4 Endpoint Sistem Mitra yang Dipanggil Keuangan

```
    Mitra       Method                            Path                                       Fungsi
    HRM         POST          /api/v1/external/payroll/{batch_code}/payment-        Kirim PaymentStatus payroll
                                                  callback
    CRM          PATCH                    /sales-orders/{id}/status             Ubah status menjadi COMPLETED
                                                                                        saat invoice lunas
    CRM          POST        /api/v1/external/invoices/{invoice_no}/payment-      Kirim PaymentStatus invoice
                                                  callback
```

10

## Halaman 11

2.2   Persetujuan Anggaran Rekrutmen
2.2.1 Alur Persetujuan Anggaran

> [Gambar: Gambar 2.2.1 Diagram Alir Persetujuan Anggaran Rekrutmen]

Persetujuan anggaran dimulai dari permintaan tenaga kerja (manpower request)
di HRM yang berasal dari SCM, CRM, atau Admin HR. HRM mengirim permintaan ke
endpoint /v1/budget-reservations berisi kode permintaan, posisi dan departemen, jumlah

11

## Halaman 12

kebutuhan, dan estimasi gaji. Keuangan menilai permintaan berdasarkan total biaya gaji
per bulan, yaitu jumlah kebutuhan dikali estimasi gaji. Permintaan disetujui apabila total
tersebut tidak melebihi batas persetujuan otomatis sebesar Rp 100.000.000 per bulan
dan masih tersedia sisa anggaran rekrutmen tahunan, kemudian nominal yang disetujui
langsung mengurangi sisa anggaran, lalu mengembalikan keputusan disetujui atau
ditolak beserta nomor referensi. Jika ditolak, HRM tidak memproses permintaan. Jika
disetujui, HRM melanjutkan seleksi pelamar.

Selain      BudgetReservation         dari     HRM,         Keuangan    menerima
MaterialBudgetReservation dari SCM saat purchase order dibuat. Reservasi bahan
memakai key material-budget:{po_code}, dengan batas otomatis Rp 250.000.000 per
PO. Reservasi gaji dilepas saat PayrollAccrual diposting; reservasi bahan dilepas saat
vendor bill diposting. Setiap reservasi dilepas tepat satu kali.

2.2.2 Riwayat Permintaan Anggaran

> [Gambar: Gambar 2.2.2 Riwayat Permintaan Anggaran Rekrutmen]

Halaman ini menampilkan setiap permintaan yang masuk dari HRM, meliputi
nomor referensi Keuangan, kode permintaan tenaga kerja, posisi, total biaya per bulan,
dan hasil keputusan. Sebagai contoh, permintaan MR-2026-001 untuk dua operator
gudang dengan estimasi gaji Rp 6.500.000 per bulan, total Rp 13.000.000 per bulan,
berstatus disetujui dengan nomor referensi FIN-BGT-001. Nomor referensi tersimpan
pada kolom Anggaran Keuangan di HRM sehingga keputusan dapat ditelusuri dari
kedua sistem.

12

## Halaman 13

2.3   Pembayaran Payroll
2.3.1 Alur Pembayaran Payroll

> [Gambar: Gambar 2.3.1 Diagram Alir Pembayaran Payroll]

13

## Halaman 14

HRM mengirim PayrollAccrual ke POST /v1/payroll-accruals setelah gaji
dihitung. Keuangan memposting jurnal accrual Dr Beban Gaji / Cr Utang Gaji,
mencatat status POSTED, lalu membayar dengan maker–checker. Setelah pembayaran,
Keuangan memanggil POST /api/v1/external/payroll/{batch_code}/payment-callback
dengan PaymentStatus. Status PAID membuat slip gaji dapat dicetak; FAILED tidak
mengubah status POSTED. Nominal di atas Rp 100.000.000 memerlukan finance
manager

2.3.2 Penerimaan Rekap Payroll

> [Gambar: Gambar 2.3.2 Daftar Tagihan Payroll dari HRM]

Halaman ini menampilkan batch payroll yang masuk dari HRM beserta nomor
referensi Keuangan, jumlah karyawan, total gaji, dan status pembayaran. Data yang
diterima Keuangan untuk setiap batch ditunjukkan pada Tabel 2.5.

Tabel 2.5 Data Rekap Payroll yang Diterima Keuangan

| Data | Keterangan |
| --- | --- |
| Kode batch | Pengenal unik batch payroll dari HRM, mis. PAY-2026-11 |
| Periode | Bulan payroll yang dibayarkan |
| Jumlah karyawan | Banyaknya karyawan dalam batch |
| Total gaji | Total gaji yang harus dibayarkan pada batch |
| Rincian per karyawan | Bank, nomor rekening, gaji bersih, dan PPh 21 setiap karyawan |

14

## Halaman 15

2.3.3 Pembayaran dan Callback Status

> [Gambar: Gambar 2.3.3 Status Pembayaran Batch Payroll]

Staf Keuangan menandai batch sebagai dibayar setelah dana ditransfer ke
rekening karyawan pada rincian. Sistem lalu mengirim callback ke HRM tanpa input
ulang di sisi HRM. Sebagai contoh, batch PAY-2026-11 berisi delapan karyawan dengan
total Rp 80.218.841 diterima dengan nomor referensi FIN-PAY-202611-01 dan berstatus
PAID setelah pembayaran. Status tersebut kemudian tampil di HRM sehingga slip gaji
dapat dicetak.

15

## Halaman 16

2.4   Penagihan dan Limit Kredit Pelanggan
2.4.1 Pengecekan Limit Kredit

> [Gambar: Gambar 2.4.1 Pengecekan Limit Kredit Pelanggan]

16

## Halaman 17

CRM menyimpan credit_limit_minor dan mengirim nilai sales order, termin,
serta customer_id ke POST /v1/credit-checks. Keuangan menghitung exposure =
invoice belum lunas + nilai sales order baru dan mengembalikan APPROVED atau
REJECTED beserta remaining_limit_minor. Cek dilakukan saat konfirmasi sales order
dan diulang sebelum invoice diterbitkan. Bila exposure berubah dan melewati limit,
invoice ditahan 422 CREDIT_LIMIT_EXCEEDED.

17

## Halaman 18

2.4.2 Penerbitan Invoice dari Sales Order

> [Gambar: Gambar 2.4.2 Penerbitan Invoice dari Sales Order]

Penagihan dimulai saat SCM mengubah status sales order menjadi SHIPPED.
CRM memanggil POST /v1/invoices dengan data pesanan, pelanggan, dan termin.

18

## Halaman 19

Keuangan menerbitkan invoice dengan PPN 11%, jatuh tempo tanggal invoice + termin
(default 30 hari), dan memotong CustomerAdvance yang sudah diterima. Satu sales
order hanya boleh memiliki satu invoice. Keuangan mengembalikan invoice_id yang
disimpan CRM. Sebelum invoice terbit, cek kredit diulang.

19

## Halaman 20

2.4.3 Pencatatan Pembayaran dan Status Pelunasan

> [Gambar: Gambar 2.4.3 Pencatatan Pembayaran Invoice]

20

## Halaman 21

Staf Keuangan mencatat pembayaran customer terhadap invoice. Pembayaran
sebagian dialokasikan ke invoice paling tua yang jatuh tempo dan mengubah status
menjadi PARTIALLY_PAID. Ketika sisa tagihan nol, status menjadi PAID, Keuangan
mengirim PaymentStatus ke CRM, dan mengubah status sales order menjadi
COMPLETED        melalui   PATCH /sales-orders/{id}/status.   Setiap   pembayaran
membentuk jurnal penerimaan kas. Pembayaran memakai maker–checker; nominal di
atas Rp 100.000.000 memerlukan finance manager.

21

## Halaman 22

2.5   Integration Hub dan Audit Log
2.5.1 Kredensial Mitra

> [Gambar: Gambar 2.5.1 Kredensial API Mitra]

22

## Halaman 23

Keuangan menerbitkan client ID dan client secret untuk setiap mitra beserta
cakupan akses (scope). Mitra menukar kredensial tersebut menjadi token melalui
endpoint POST /oauth/token, lalu memakai token pada header Authorization untuk
mengakses endpoint Keuangan. Sebagai contoh, HRM memakai client ID hrm-kel12,
CRM memakai crm-kel7, dan SCM memakai scm-kel8.

2.5.2 Audit Log Pertukaran Data

> [Gambar: Gambar 2.5.2 Audit Log Pertukaran Data]

Setiap permintaan masuk dan keluar dicatat pada Audit Log, meliputi waktu,
arah, mitra, method dan URL, kode status, serta isi permintaan dan respons. Log ini
menjadi bukti pengujian integrasi, misalnya permintaan tanpa token yang ditolak
dengan kode 401 dan pengambilan token yang berhasil dengan kode 200.

2.6   Pertukaran Data dengan SCM

Pertukaran data dengan SCM mencakup lima proses. Pertama, SCM mengirim
purchase order melalui POST /v1/purchase-orders dan MaterialBudgetReservation
melalui POST /v1/material-budget-reservations. Kedua, SCM mengirim goods receipt
beserta lot_no dan ownership melalui POST /v1/goods-receipts. Ketiga, SCM mengirim
vendor bill melalui POST /v1/vendor-bills; Keuangan melakukan three-way match
eksak pada kuantitas dan harga, menolak selisih 422, mengakui utang, dan melepas
reservasi   bahan.   Keempat,      untuk    konsinyasi,      goods   receipt   mencatat
ownership=SUPPLIER tanpa utang; saat produksi menarik barang, SCM mengirim
POST /v1/material-consumptions dan di titik itu utang, HPP, serta pelepasan anggaran

23

## Halaman 24

terbentuk. Kelima, SCM mengirim biaya produksi per order melalui POST /v1/
production-costs; HPP pembelian biasa dicatat saat invoice customer diterbitkan. Lot
cacat dari supplier memicu VendorDebitNote yang dikirim ke SCM.

2.7 DP, Credit Note, dan Period Close
DP diterima melalui POST /v1/customer-advances dengan key customer-
advance:{sales_order_id} dan dicatat sebagai liabilitas CustomerAdvance. Saat invoice,
DP dipotong dari piutang. Komplain kualitas dengan keputusan POTONGAN_HARGA
memicu     CreditNote    melalui   POST /v1/credit-notes     dengan    key    credit-note:
{complaint_id}; tidak ada refund tunai. Bila lot cacat berasal dari supplier, Keuangan
menerbitkan VendorDebitNote dan mengirimkannya ke SCM. Buku periode ditutup
tanggal 5 bulan berikutnya melalui POST /v1/periods/{period}/close; mutasi setelah
close ditolak 422 PERIOD_CLOSED sampai dibuka dengan persetujuan tertulis.
Laporan laba rugi, neraca, aging, dan sisa anggaran tersedia melalui /v1/reports/*.

24

## Halaman 25

BAB III
KESIMPULAN DAN REKOMENDASI

3.1   Kesimpulan
Kelompok 2 membangun aplikasi Keuangan berbasis web untuk PT Panata Jaya
Mandiri dengan enam modul, yaitu Persetujuan Anggaran Rekrutmen, Pembayaran
Payroll, Penagihan dan Limit Kredit Pelanggan, Utang Vendor dan HPP, Jurnal dan
Laporan Keuangan, serta Integration Hub dan Audit Log. Aplikasi mengelola proses
mulai dari penilaian permintaan anggaran dan penerimaan tagihan payroll sampai
pencatatan pembayaran, pelunasan invoice, dan penyusunan laporan keuangan.

Integrasi dengan HRM, CRM, dan SCM dilakukan melalui REST API berformat
JSON. HRM mengirim permintaan anggaran rekrutmen dan rekap payroll, sedangkan
Keuangan mengembalikan keputusan anggaran beserta nomor referensi dan mengirim
status pembayaran melalui callback. CRM mengecek limit kredit dan menagih sales
order, sedangkan Keuangan mengembalikan hasil pengecekan dan status pelunasan.
Integrasi dengan SCM mencakup pencatatan tagihan supplier yang dicocokkan dengan
pesanan pembelian dan penerimaan barang, serta pencatatan biaya produksi sebagai
harga pokok penjualan. Dengan alur ini, persetujuan anggaran, pembayaran gaji, dan
penagihan tidak lagi dipindahkan secara manual.

Keamanan pertukaran data dijaga dengan kredensial client dan Bearer Token
pada setiap endpoint, sedangkan keterlacakan dijaga dengan Audit Log yang mencatat
seluruh permintaan dan respons, termasuk permintaan yang ditolak.

3.2   Rekomendasi
Berdasarkan kesimpulan di atas, beberapa rekomendasi adalah sebagai berikut:
● Persetujuan anggaran bertingkat: menetapkan aturan persetujuan berdasarkan
nominal dan sisa anggaran departemen, dengan persetujuan manual oleh pejabat
keuangan untuk nominal besar.

25

## Halaman 26

● Antrean ulang callback: menambahkan mekanisme pengiriman ulang otomatis
agar status pembayaran dan pelunasan tetap sampai ke HRM dan CRM saat
salah satu sistem sedang tidak dapat dihubungi.
● Rekonsiliasi pembayaran: mencocokkan mutasi bank dengan tagihan payroll dan
invoice pelanggan secara otomatis untuk mengurangi pencatatan manual.
● Login dan hak akses: menambahkan halaman login serta pembagian akses untuk
staf keuangan dan manajer agar pembayaran hanya dapat diproses oleh pihak
yang berwenang.

26

## Halaman 27

DAFTAR PUSTAKA

[1] M. B. Romney dan P. J. Steinbart, Accounting Information Systems, 14th ed.
Boston: Pearson, 2018.

[2] T. Erl, Service-Oriented Architecture: Concepts, Technology, and Design.
Upper Saddle River, NJ: Prentice Hall, 2005.

[3] L. Richardson dan S. Ruby, RESTful Web Services, 1st ed. Sebastopol:
O'Reilly Media, 2007.

[4] D. Hardt (Ed.), "The OAuth 2.0 Authorization Framework," RFC 6749,
Internet Engineering Task Force, 2012.

[5] M. Jones dan D. Hardt, "The OAuth 2.0 Authorization Framework: Bearer
Token Usage," RFC 6750, Internet Engineering Task Force, 2012.

27
