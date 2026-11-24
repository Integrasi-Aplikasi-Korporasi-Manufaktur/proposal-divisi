---
source: "Proposal UAS IAK_Kelompok 7.pdf"
source_path: "/home/primarizki/project/proposal-divisi/proposal-final/Proposal UAS IAK_Kelompok 7.pdf"
pages: 16
extracted_at: 2026-11-24
method: "pdftotext -layout"
status: derived transcript
source_of_truth:
  - "../HASIL-DISKUSI-FINAL.md"
  - "../API-CONTRACT.md"
  - "../SINKRONISASI-4-DIVISI.md"
note: "Transkrip turunan dari PDF keluaran. Sumber kebenaran adalah ../HASIL-DISKUSI-FINAL.md, ../API-CONTRACT.md, dan ../SINKRONISASI-4-DIVISI.md. Klaim pada transkrip ini tidak diselaraskan dengan dokumen kanonik."
---

## Halaman 1

```
PROPOSAL FINAL PROJECT MK
INTEGRASI APLIKASI KORPORASI

Industri Panata Jaya Mandiri

Modul Customer Relationship Management

Disusun Oleh:
Kelompok 7 :

Atika Nur Fitri                         164231010
Samuel Donovan Situngkir                164231026
Ishaq Lutfi Jamaluddin Anwar            164241044
Christoper Hendri Wijaya                164241057

PROGRAM STUDI S1 TEKNOLOGI SAINS DATA
FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN
UNIVERSITAS AIRLANGGA
SURABAYA
2026
```

## Halaman 2

```
DAFTAR ISI

DAFTAR ISI........................................................................................................... 2
BAB I....................................................................................................................... 3
PENDAHULUAN...................................................................................................3
  1.1 Customer Relationship Management pada Industri Manufaktur................. 3
  1.2 Rumusan Masalah........................................................................................ 4
  1.3 Tujuan Penelitian..........................................................................................5
BAB II..................................................................................................................... 6
RANCANGAN SISTEM DAN INTEGRASI...................................................... 6
  2.1 Posisi CRM dalam Sistem............................................................................6
  2.2 Fitur Modul CRM........................................................................................ 7
  2.3 Alur Kerja Sistem.........................................................................................8
  2.4 Status Pesanan dan Pemilik Perubahan........................................................9
  2.5 Rancangan Database.................................................................................. 10
  2.6 Rancangan Integrasi API............................................................................11
BAB III..................................................................................................................13
RENCANA PELAKSANAAN PROYEK.......................................................... 13
  3.1 Hal yang Perlu Disepakati Antar Modul.................................................... 13
  3.2 Rencana Pengerjaan dan Luaran Proyek....................................................14
DAFTAR PUSTAKA............................................................................................16
      (Klik kanan pada daftar isi → Update Field → Update entire table untuk
memperbarui nomor halaman.)
```

2

## Halaman 3

BAB I

PENDAHULUAN

1.1 Customer Relationship Management pada Industri Manufaktur

Customer Relationship Management (CRM) merupakan pendekatan dan sistem bisnis yang berfokus pada pengelolaan interaksi dengan pelanggan, mulai dari penjaringan prospek, pengelolaan transaksi penjualan, hingga layanan purna jual untuk membangun hubungan jangka panjang [1]. Pada final project mata kuliah Integrasi Aplikasi Korporasi, tim besar ditugaskan membangun satu sistem perusahaan terintegrasi bertema manufaktur yang terbagi ke dalam empat modul utama, yaitu Customer Relationship Management (CRM), Human Resource Management (HRM), Supply Chain Management (SCM), dan Keuangan. Studi kasus simulasi praktikum yang digunakan adalah PT Panata Jaya Mandiri, sebuah perusahaan manufaktur komponen otomotif berupa suku cadang, dengan seluruh alur bisnis yang dirancang sebagai asumsi simulasi praktikum dan bukan klaim atas proses bisnis aktual perusahaan. Kelompok 7 bertanggung jawab merancang dan membangun modul CRM. Pada lingkungan manufaktur, pesanan pelanggan menjadi titik awal seluruh rantai operasional karena menentukan kebutuhan produksi pada modul SCM sekaligus menjadi dasar penagihan pada modul Keuangan. Tanpa sistem yang terstruktur, proses pencatatan prospek, penawaran harga, pemantauan pesanan, hingga keluhan pelanggan rentan mengalami input berulang dan ketidaksinkronan data. Oleh karena itu, modul CRM berperan sebagai pintu masuk pesanan pelanggan sekaligus penerima pembaruan status dari modul lain.

Untuk memenuhi kebutuhan operasional penjualan pada perusahaan manufaktur, modul CRM dirancang dengan enam fitur utama yang disusun mengikuti alur kerja tim sales. Fitur Pelanggan dan Kontak mengelola data perusahaan B2B atau distributor, kontak PIC, limit kredit, serta status aktif dan nonaktif untuk mencegah pembuatan penawaran bagi pelanggan yang sudah tidak aktif. Fitur Lead dan Opportunity melacak calon pelanggan melalui tahap Baru, Negosiasi, hingga Deal atau Gagal beserta sales penanggung jawabnya. Fitur Quotation memfasilitasi penyusunan penawaran berisi produk, jumlah, harga, dan diskon dengan kontrol status Draft, Terkirim, Disetujui, dan Ditolak, di mana

3

## Halaman 4

perubahan data hanya diperbolehkan pada status Draft. Fitur Sales Order mengonversi quotation yang disetujui menjadi pesanan resmi dengan pelacakan status terurut dari Draft hingga Selesai. Selanjutnya, fitur Komplain Produk mencatat tiket keluhan terkait pesanan tertentu lengkap dengan kategori, prioritas, dan status penanganannya. Sebagai dukungan pemantauan kinerja, fitur Dashboard merangkum total penjualan, jumlah pesanan per status, komplain terbuka, performa penjualan per sales, serta tingkat konversi lead menjadi deal.

Secara arsitektural, integrasi keempat modul dilakukan pada tingkat aplikasi, di mana setiap modul memiliki basis data sendiri dan saling bertukar data melalui Application Programming Interface (API) berbasis REST dan format JSON [2], [3]. Modul CRM tidak menyalin data master milik modul lain, melainkan merujuk ID produk dari SCM dan ID karyawan sales dari HRM, serta berkoordinasi dengan modul Keuangan untuk pengecekan limit kredit dan penagihan. Integrasi ini memberikan manfaat nyata berupa sinkronisasi otomatis atas status pesanan, ketersediaan stok, jadwal produksi, pengiriman barang, hingga status pelunasan invoice tanpa perlu input ulang lintas divisi. Seluruh tahapan perancangan dan pembangunan sistem akan didokumentasikan dalam laporan langkah pembuatan sistem serta didemonstrasikan melalui satu alur lengkap pada jadwal UAS.

1.2 Rumusan Masalah

Berdasarkan uraian yang telah dijelaskan, rumusan masalah dari proyek ini adalah sebagai berikut:

1. Bagaimana merancang dan membangun aplikasi modul CRM pada studi kasus PT Panata Jaya Mandiri yang mengelola data pelanggan dan kontak, lead, quotation, sales order, komplain produk, serta dashboard secara terstruktur?
2. Bagaimana mengintegrasikan modul CRM dengan modul SCM, Keuangan, dan HRM melalui API agar data produk, stok, daftar sales, status pesanan, dan invoice tersinkronisasi tanpa input ulang?

4

## Halaman 5

3. Bagaimana menyusun laporan langkah pembuatan sistem serta mendemonstrasikan satu alur integrasi lengkap dari tahap lead hingga pembayaran pada jadwal UAS?

1.3 Tujuan Proyek

Berdasarkan rumusan masalah yang telah dijelaskan, tujuan dari proyek ini adalah sebagai berikut:

1. Membangun aplikasi CRM yang mengelola pelanggan dan kontak, lead, quotation, sales order, komplain produk, serta dashboard.
2. Menghubungkan CRM dengan SCM, Keuangan, dan HRM lewat API agar status pesanan, stok, daftar sales, dan invoice tersinkronisasi tanpa input ulang.
3. Menyusun laporan langkah pembuatan sistem dan mendemonstrasikan satu alur lengkap, mulai dari lead sampai pembayaran selesai, pada jadwal UAS.

5

## Halaman 6

BAB II

RANCANGAN SISTEM DAN INTEGRASI

Bab ini memaparkan rancangan menyeluruh modul Customer Relationship Management (CRM) untuk studi kasus PT Panata Jaya Mandiri, mulai dari posisi CRM dalam arsitektur perusahaan, daftar fitur utama, alur kerja bisnis, aturan transisi status pesanan, rancangan basis data, hingga rancangan antarmuka integrasi dengan modul Supply Chain Management (SCM), Keuangan, dan Human Resource Management (HRM). Seluruh rancangan disusun untuk memastikan setiap modul bekerja secara mandiri pada basis datanya masing-masing, tetapi tetap terhubung secara sinkron melalui pertukaran data terstandar.

2.1 Posisi CRM dalam Sistem

Integrasi antarmodul dilakukan pada tingkat aplikasi, di mana setiap modul memiliki basis data sendiri dan saling bertukar data melalui Application Programming Interface (API) [2]. Modul CRM tidak menyalin data master milik modul lain. Data produk dan harga dirujuk melalui ID dari modul SCM, sedangkan data karyawan sales dirujuk melalui ID dari modul HRM. Dengan pembagian tanggung jawab tersebut, CRM mengelola data pelanggan, lead, quotation, pesanan, dan komplain, sambil mengirim permintaan produksi ke SCM serta permintaan pengecekan limit kredit dan pembuatan invoice ke Keuangan. Sebaliknya, CRM menerima informasi produk, stok, status produksi, dan pengiriman dari SCM, daftar sales dari HRM, serta pembaruan status selesai saat invoice lunas dari Keuangan. Hubungan dan pertukaran data antarmodul ditunjukkan pada Gambar 2.1.

6

## Halaman 7

> [Gambar: Gambar 2.1 Posisi CRM dan Pertukaran Data dengan Modul Lain]

2.2 Fitur Modul CRM

Modul CRM dirancang memiliki enam fitur utama yang disusun mengikuti urutan kerja tim sales, mulai dari pengenalan pelanggan hingga penanganan komplain purna jual. Ringkasan fitur modul CRM disajikan pada Tabel 2.1.

Tabel 2.1 Daftar Fitur Modul CRM

| No | Fitur | Cakupan Utama |
| --- | --- | --- |
| 1 | Pelanggan dan kontak | Data B2B/distributor, PIC, limit kredit, status |
| 2 | Lead dan opportunity | Pipeline Baru, Negosiasi, Deal/Gagal, PIC sales |
| 3 | Quotation | Penawaran produk, harga, diskon, kontrol status |
| 4 | Sales order | Pesanan resmi dari quotation yang disetujui |
| 5 | Komplain Produk | Tiket keluhan per pesanan, kategori, prioritas |
| 6 | Dashboard | Ringkasan penjualan, pesanan, komplain, konversi |

Penjelasan aturan operasional untuk masing-masing fitur pada Tabel 2.1 adalah sebagai berikut:

1) Pelanggan dan kontak: Menyimpan data perusahaan B2B atau distributor, daftar kontak PIC, batas limit kredit, serta status aktif atau nonaktif. Pelanggan berstatus nonaktif tidak dapat dibuatkan quotation baru.

7

## Halaman 8

2) Lead dan opportunity: Mencatat calon pelanggan beserta sales penanggung jawab yang dipilih dari modul HRM, dengan perpindahan tahap dari Baru ke Negosiasi hingga berakhir pada Deal atau Gagal.
3) Quotation: Memuat daftar produk, jumlah, harga, dan diskon dengan alur status Draft, Terkirim, Disetujui, atau Ditolak. Perubahan isi penawaran hanya diperbolehkan ketika quotation masih berstatus Draft.
4) Sales order: Dihasilkan dari quotation yang telah disetujui pelanggan dengan pelacakan status berjenjang mulai dari Draft sampai Selesai sebagaimana dijelaskan pada Subbab 2.4.
5) Komplain produk: Mencatat tiket keluhan yang terhubung langsung dengan satu sales order, dilengkapi kategori keluhan, tingkat prioritas, dan status penanganannya.
6) Dashboard: Menampilkan ringkasan kinerja secara langsung, meliputi total penjualan, jumlah pesanan per status, jumlah komplain terbuka, total penjualan per sales, serta tingkat konversi lead menjadi deal.

2.3 Alur Kerja Sistem

Alur kerja sistem menggambarkan rangkaian proses bisnis dari tahap lead masuk hingga pesanan selesai beserta modul yang terlibat pada setiap langkah, sekaligus menjadi skenario utama pada demonstrasi UAS. Saat quotation dibuat, nama dan harga produk dari SCM disalin langsung ke rincian quotation sehingga nilai penawaran tidak berubah meskipun harga master pada modul SCM mengalami pembaruan di kemudian hari. Setelah pesanan dikonfirmasi dan melewati pengecekan limit kredit ke Keuangan, proses dilanjutkan ke produksi dan pengiriman oleh SCM.

Pada tahap penagihan, pemicu pembuatan tagihan dilakukan secara otomatis melalui integrasi antarmodul. Saat modul SCM memperbarui status sales order menjadi Dikirim melalui endpoint pembaruan status di CRM, sistem CRM langsung memicu pembuatan tagihan ke modul Keuangan melalui POST /invoices dengan mengirimkan data pesanan dan pelanggan terkait. Modul Keuangan kemudian menerbitkan invoice dan mengembalikan respons berisi invoice_id, yang disimpan oleh CRM pada data pesanan sebagai referensi penagihan. Setelah

8

## Halaman 9

pelanggan melunasi tagihan, modul Keuangan memperbarui status pesanan menjadi Selesai. Sementara itu, tiket komplain dapat dibuat kapan saja setelah sales order terbentuk, dan komplain yang berkaitan dengan kualitas produk diteruskan ke modul SCM. Rangkaian alur kerja lengkap disajikan pada Gambar 2.2.

> [Gambar: Gambar 2.2 Alur Kerja dari Lead sampai Pesanan Selesai]

2.4 Status Pesanan dan Pemilik Perubahan

Status sales order hanya boleh berjalan maju secara berurutan dan tidak diperbolehkan melompati tahapan, kecuali jalur langsung dari Confirmed ke Siap Kirim apabila stok barang di SCM sudah mencukupi. Setiap transisi status hanya dapat dilakukan oleh modul pemilik wewenang, yaitu status Draft dibuat dan diubah menjadi Confirmed oleh CRM, status Diproduksi, Siap Kirim, dan Dikirim diubah oleh SCM, serta status Selesai diubah oleh Keuangan. Perubahan status yang dikirim oleh modul bukan pemiliknya atau yang melanggar urutan akan ditolak oleh sistem. Aturan ini mencegah perubahan status secara sembarangan sekaligus memperjelas batas tanggung jawab antarkelompok, seperti ditunjukkan pada Gambar 2.3.

9

## Halaman 10

> [Gambar: Gambar 2.3 Alur Status Sales Order dan Pemilik Perubahannya]

2.5 Rancangan Database

Basis data modul CRM terdiri atas sembilan tabel utama, yaitu customers, contacts, leads, quotations, quotation_items, sales_orders, sales_order_items, sales_order_status_history, dan complaints. Selaras dengan prinsip basis data terpisah per modul, entitas milik modul lain tidak dibuatkan tabel di basis data CRM melainkan hanya disimpan sebagai referensi ID, yakni sales_id dari HRM, product_id dan production_request_id dari SCM, serta invoice_id dari Keuangan.

Dua komponen penting disediakan secara khusus untuk mendukung keandalan integrasi. Pertama, tabel sales_order_status_history mencatat setiap riwayat perpindahan status pesanan beserta modul pelakunya (CRM, SCM, atau Keuangan), waktu perubahan, dan catatan sebagai bukti audit integrasi. Kedua, kolom sync_status pada tabel sales_orders menandai pesanan yang pengirimannya gagal ke modul lain agar dapat diproses ulang tanpa kehilangan data. Struktur relasi kesembilan tabel tersebut ditunjukkan pada Gambar 2.4.

10

## Halaman 11

> [Gambar: Gambar 2.4 Rancangan Database CRM]

2.6 Rancangan Integrasi API

Komunikasi antara modul CRM dengan SCM, Keuangan, dan HRM dirancang menggunakan arsitektur REST API berformat JSON [3] dengan mekanisme autentikasi per modul. Nama endpoint pada Tabel 2.2 masih bersifat usulan awal dan akan diselaraskan kembali sesuai kesepakatan kontrak API bersama kelompok lain.

Tabel 2.2 Layanan API yang Terlibat dengan CRM

| Pihak | Fungsi | Method | Endpoint Usulan |
| --- | --- | --- | --- |
| CRM | Data pelanggan | GET | /customers/{id} |
| CRM | Daftar dan detail pesanan | GET | /sales-orders, /sales-orders/{id} |
| CRM | Ubah status pesanan | PATCH | /sales-orders/{id}/status |
| CRM | Ubah status komplain kualitas | PATCH | /complaints/{id}/status |

11

## Halaman 12

| Pihak | Fungsi | Method | Endpoint Usulan |
| --- | --- | --- | --- |
| SCM | Produk, harga, dan stok | GET | /products, /products/{id} |
| SCM | Permintaan produksi | POST | /production-requests |
| SCM | Komplain kualitas produk | POST | /quality-complaints |
| Keuangan | Cek limit kredit | POST | /credit-check |
| Keuangan | Pembuatan invoice | POST | /invoices |
| HRM | Daftar karyawan sales | GET | /employees?role=sales |

Penjelasan mekanisme pertukaran data dan penanganan gangguan pada layanan API di atas mencakup tiga hal utama:

1) Sinkronisasi status dan pemicu invoice: Modul SCM dan Keuangan memperbarui status pesanan melalui PATCH /sales-orders/{id}/status dengan validasi kepemilikan status. Khusus ketika status diperbarui menjadi Dikirim oleh SCM, CRM otomatis memanggil POST /invoices ke modul Keuangan dan menyimpan invoice_id hasil respons pada tabel sales_orders.
2) Alur balik komplain kualitas dari SCM: Saat pelanggan mengajukan komplain terkait kualitas produk, CRM meneruskan tiket tersebut ke SCM lewat POST /quality-complaints beserta ID komplain dan ID pesanan. Agar tim sales dapat memantau perkembangan penyelesaian langsung dari CRM, modul SCM mengirimkan pembaruan status penanganan (seperti Diproses, Penggantian Dikirim, atau Selesai) beserta catatan tindak lanjut kembali ke CRM melalui endpoint callback PATCH /complaints/{id}/status.
3) Penanganan kegagalan koneksi: Apabila salah satu modul mitra tidak dapat dihubungi saat proses integrasi berlangsung, sistem CRM menampilkan pesan kesalahan yang informatif kepada pengguna dan menandai kolom sync_status pada pesanan terkait sebagai belum sinkron agar pengiriman data dapat dicoba ulang secara aman tanpa menimbulkan duplikasi transaksi.

12

## Halaman 13

BAB III

RENCANA PELAKSANAAN PROYEK

Bab ini memuat daftar kesepakatan teknis dan alur bisnis yang perlu diputuskan bersama kelompok mitra sebelum integrasi dimulai, jadwal pelaksanaan pengembangan beserta strategi pengujiannya, serta luaran akhir yang ditargetkan pada jadwal UAS.

3.1 Hal yang Perlu Disepakati Antar Modul

Sebelum tahap integrasi dimulai, beberapa poin teknis dan aturan bisnis perlu disepakati bersama kelompok SCM, Keuangan, dan HRM agar kontrak antarmodul berjalan selaras:

1) Waktu pembuatan invoice: Menetapkan pemicu penerbitan tagihan, dengan usulan awal dari CRM dilakukan saat status pesanan berubah menjadi Dikirim.
2) Pemilik harga produk: Menetapkan modul pemegang master harga produk, dengan usulan awal berada pada modul SCM.
3) Mekanisme pengecekan kredit dan termin: Menyepakati apakah pengecekan kredit dilakukan dengan mengirim batas limit dari CRM agar Keuangan menghitung piutang dan memberi keputusan, atau turut menyertakan termin pembayaran pada sales order serta penerimaan ringkasan aging per pelanggan sesuai usulan rancangan modul Keuangan.
4) Bentuk permintaan produksi: Menentukan struktur permintaan produksi ke SCM, apakah dikirim satu permintaan per pesanan atau satu permintaan per item, beserta rincian atribut yang dibutuhkan SCM.
5) Status pembatalan pesanan: Memutuskan perlu tidaknya status Dibatalkan pada alur sales order serta modul mana saja yang berwenang melakukan pembatalan.
6) Alur balik penanganan komplain kualitas: Menyepakati daftar status penanganan komplain kualitas serta format payload callback yang dikirim SCM kembali ke CRM.

13

## Halaman 14

7) Ruang lingkup integrasi HRM: Mengonfirmasi apakah pertukaran data dengan HRM hanya mencakup pengambilan daftar karyawan sales, atau turut mencakup pengiriman data komisi penjualan dari CRM ke HRM.
8) Standar autentikasi, kontrak API, dan stack teknologi: Menyepakati skema autentikasi (API key sederhana atau Bearer Token), penerapan prefix /v1, header X-Request-ID, keseragaman format error envelope, serta stack teknologi yang digunakan bersama.

3.2 Rencana Pengerjaan dan Luaran Proyek

Pengembangan fitur internal CRM dikerjakan lebih dahulu menggunakan data tiruan (mock) untuk layanan modul lain agar proses implementasi tidak terhambat menunggu kesiapan kelompok mitra. Setelah kontrak API disepakati bersama, data tiruan diganti dengan layanan asli dari SCM, Keuangan, dan HRM, lalu diuji secara menyeluruh mengikuti skenario pada Gambar 2.2. Penyusunan laporan dijalankan secara paralel sejak akhir tahap implementasi agar dokumentasi tidak menumpuk menjelang UAS, sedangkan pengujian end-to-end dialokasikan selama tiga hari penuh sebelum jadwal presentasi. Rincian jadwal pengerjaan disajikan pada Tabel 3.1:

Tabel 3.1 Rencana Pengerjaan Proyek

| Tahap | Kegiatan | Waktu |
| --- | --- | --- |
| Analisis | Kesepakatan API dan status | 20 November 2026 |
| Perancangan | ERD, kontrak API, antarmuka | 20 - 22 November 2026 |
| Implementasi | Fitur CRM dengan data mock | 23 - 29 November 2026 |
| Integrasi | Koneksi SCM, Keuangan, HRM | 30 November - 3 Desember 2026 |
| Pengujian | Uji alur end-to-end | 4 - 6 Desember 2026 |
| Penyusunan laporan | Dokumentasi paralel bertahap | 28 November - 6 Desember 2026 |
| Demo | Presentasi pada jadwal UAS | 7 Desember 2026 |

14

## Halaman 15

Penjelasan pelaksanaan setiap tahap pada Tabel 3.1 adalah sebagai berikut:

1) Analisis dan Perancangan: Menyepakati daftar endpoint API, aturan transisi status, rancangan ERD, serta desain antarmuka modul CRM sebelum penulisan kode dimulai.
2) Implementasi dan Integrasi: Membangun enam fitur utama CRM secara mandiri memakai data tiruan, kemudian menghubungkannya dengan layanan asli milik SCM, Keuangan, dan HRM setelah seluruh endpoint tersedia.
3) Pengujian dan Penyusunan Laporan: Menguji alur kerja lengkap dari tahap lead hingga pembayaran selesai sekaligus mencatat setiap kendala integrasi untuk segera diperbaiki, sementara dokumen laporan disusun bertahap mengikuti progres sistem.
4) Demo: Mempresentasikan aplikasi yang terintegrasi beserta dokumentasi sistem pada jadwal UAS mata kuliah Integrasi Aplikasi Korporasi.

Luaran proyek ini mencakup tiga hasil utama, yaitu aplikasi modul CRM yang terintegrasi dengan modul SCM, Keuangan, dan HRM; dokumen laporan yang memuat langkah-langkah pembuatan sistem; serta demonstrasi alur kerja lengkap pada jadwal UAS

15

## Halaman 16

DAFTAR PUSTAKA

[1] F. Buttle dan S. Maklan, Customer Relationship Management: Concepts and Technologies, 4th ed. London: Routledge, 2019.

[2] G. Hohpe dan B. Woolf, Enterprise Integration Patterns: Designing, Building, and Deploying Messaging Solutions, 1st ed. Boston: Addison-Wesley, 2003.

[3] L. Richardson dan S. Ruby, RESTful Web Services, 1st ed. Sebastopol: O'Reilly Media, 2007.

16
