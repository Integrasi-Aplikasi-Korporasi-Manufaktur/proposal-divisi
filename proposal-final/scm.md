---
source: "Proposal Kelompok 8_scm.pdf"
source_path: "/home/primarizki/project/proposal-divisi/proposal-final/Proposal Kelompok 8_scm.pdf"
pages: 16
extracted_at: 2026-11-24
method: "pdftotext -layout"
status: derived transcript
catatan: "Sumber kebenaran adalah ../HASIL-DISKUSI-FINAL.md, ../API-CONTRACT.md, dan ../SINKRONISASI-4-DIVISI.md. Transkrip ini adalah turunan teks PDF, bukan revisi klaim."
---

## Halaman 1

PROPOSAL UAS MK
INTEGRASI APLIKASI KORPORASI

PERANCANGAN SISTEM SUPPLY CHAIN MANAGEMENT (SCM)
TERINTEGRASI PADA PT PANATA JAYA MANDIRI

Industri Manufaktur

Modul SCM

> [Gambar]

Disusun Oleh:
Kelompok 8:

Gracia Angela Hasjim (164231056)
Mikhael Elyezer Hasudungan S. (164231082)
Permata Nabila Balqis (164231109)
Bhunaya Kertavidhi (164241038)

PROGRAM STUDI S1 TEKNOLOGI SAINS DATA
FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN
UNIVERSITAS AIRLANGGA
SURABAYA
2026

## Halaman 2

DAFTAR ISI

DAFTAR ISI............................................................................................................................. ii
DAFTAR TABEL ................................................................................................................... iii
BAB I ......................................................................................................................................... 1
PENDAHULUAN .................................................................................................................... 1
1.1 Latar Belakang ............................................................................................................... 1
1.2 Rumusan Masalah .......................................................................................................... 3
1.3 Tujuan Penelitian ........................................................................................................... 3
BAB II ....................................................................................................................................... 4
TINJAUAN PUSTAKA ........................................................................................................... 4
2.1 Integrasi Aplikasi Korporasi .......................................................................................... 4
2.2 Supply Chain Management (SCM) ................................................................................ 4
2.3 Gambaran PT Panata Jaya Mandiri................................................................................ 5
2.4 Bill of Materials (BOM) dan Kebutuhan Material ........................................................ 5
2.5 Manajemen Persediaan .................................................................................................. 5
2.6 Pengadaan Bahan Baku dan Purchase Order (PO) ........................................................ 6
2.7 REST API dan Pertukaran Data ..................................................................................... 6
2.8 Teknologi Pengembangan Aplikasi ............................................................................... 7
BAB III...................................................................................................................................... 8
METODOLOGI ....................................................................................................................... 8
3.1 Pendekatan Pengembangan ............................................................................................ 8
3.2 Analisis Kebutuhan Sistem ............................................................................................ 8
3.3 Arsitektur Sistem dan Integrasi ...................................................................................... 8
3.4 Rancangan Alur Proses Bisnis ....................................................................................... 9
3.5 Rancangan Fitur ........................................................................................................... 10
3.6 Rancangan Database .................................................................................................... 10
3.7 Rancangan Endpoint REST API .................................................................................. 11
3.8 Tahapan Implementasi dan Pengujian ......................................................................... 11
DAFTAR PUSTAKA ............................................................................................................. 13

ii

## Halaman 3

DAFTAR TABEL

Tabel 1. Analisis Kebutuhan Sistem .......................................................................................... 8
Tabel 2. Arsitektur Sistem dan Integrasi.................................................................................... 9
Tabel 3. Rancangan Fitur ......................................................................................................... 10
Tabel 4. Rancangan Endpoint REST API ................................................................................ 11

iii

## Halaman 4

BAB I

PENDAHULUAN

1.1 Latar Belakang
Perusahaan manufaktur perlu memastikan ketersediaan bahan baku agar
kegiatan produksi dapat berjalan sesuai rencana. Kebutuhan bahan tidak selalu sama
dari waktu ke waktu karena jumlah pesanan, jenis produk, dan kondisi persediaan dapat
berubah. Jika informasi kebutuhan bahan tidak tercatat dengan baik, petugas akan lebih
sulit menentukan kapan harus melakukan pembelian dan berapa banyak bahan yang
perlu disiapkan. Penggunaan teknologi dalam rantai pasok dapat membantu perusahaan
memperoleh informasi pemesanan dan memantau proses pengadaan dengan lebih jelas
[1].
Pengelolaan bahan baku merupakan bagian dari Supply Chain Management
(SCM). SCM berkaitan dengan koordinasi kegiatan dan informasi mulai dari pemasok,
pengadaan, penyimpanan, sampai pemenuhan kebutuhan produksi. Dalam
penerapannya, bagian yang mengelola persediaan perlu berkomunikasi dengan bagian
lain agar kebutuhan material sesuai dengan permintaan. Integrasi informasi menjadi
penting karena data yang digunakan satu bagian sering kali berkaitan dengan pekerjaan
bagian lainnya. Penelitian pada perusahaan manufaktur menunjukkan bahwa integrasi
rantai pasok berperan dalam hubungan antara transformasi digital dan kinerja rantai
pasok [2].
Pada proyek UAS Integrasi Aplikasi Korporasi ini, PT Panata Jaya Mandiri
dipilih sebagai studi kasus perusahaan manufaktur. Berdasarkan dokumen sertifikasi
perusahaan, kegiatan desain dan manufakturnya mencakup filter udara, filter oli, filter
bahan bakar, dan filter hidraulik [3]. Keempat kategori tersebut digunakan sebagai
ruang lingkup katalog produk dalam aplikasi yang akan dikembangkan. Pemilihan
perusahaan ini bukan didasarkan pada temuan masalah internal, melainkan pada
kesesuaian jenis produk dan proses manufakturnya dengan rancangan aplikasi SCM.
Produk filter dengan fungsi yang berbeda dapat membutuhkan komponen dan
jumlah material yang berbeda pula. Karena itu, sistem perlu memiliki data produk dan
daftar kebutuhan bahan atau Bill of Materials (BOM) untuk setiap produk. Ketika ada
pesanan, petugas dapat melihat bahan yang dibutuhkan dan membandingkannya
dengan persediaan yang tersedia. Dari hasil tersebut, petugas dapat menentukan apakah
bahan sudah mencukupi atau masih perlu dibeli. Dalam proposal ini, komposisi bahan

1

## Halaman 5

dan angka kebutuhan yang digunakan merupakan data simulasi, bukan data produksi
resmi PT Panata Jaya Mandiri.
Pengelolaan persediaan juga berkaitan dengan proses pengadaan. Ketika stok
tidak mencukupi, petugas perlu membuat permintaan pembelian, memperoleh
persetujuan, dan menyiapkan purchase order (PO) untuk pemasok. Setelah barang
datang, jumlah bahan yang diterima harus dicatat agar stok pada sistem sesuai dengan
transaksi. Proses pengadaan dan penerimaan tersebut membutuhkan informasi yang
mudah ditelusuri. Kajian digitalisasi rantai pasok manufaktur menjelaskan bahwa
penggunaan teknologi dapat mendukung pelacakan permintaan, pengelolaan informasi
pemesanan, dan pengambilan keputusan [1].
Berdasarkan kebutuhan tersebut, aplikasi SCM yang diusulkan memiliki
beberapa fitur utama. Fitur manajemen supplier digunakan untuk menyimpan data
pemasok yang berkaitan dengan pembelian. Fitur bahan baku membantu petugas
melihat jenis material, satuan, jumlah stok, dan batas minimum persediaan. Sementara
itu, fitur produk dan BOM digunakan untuk mencatat komposisi bahan pada setiap jenis
filter. Melalui fitur kebutuhan material, sistem dapat menghitung bahan yang
diperlukan berdasarkan pesanan sehingga petugas tidak perlu melakukan perhitungan
ulang secara terpisah.
Fitur berikutnya adalah pengadaan bahan baku, yang meliputi pengajuan
pembelian dan pembuatan PO setelah memperoleh persetujuan. Sistem juga
menyediakan pencatatan penerimaan barang untuk menambah stok sesuai jumlah yang
diterima serta pencatatan penggunaan bahan untuk mengurangi stok ketika material
dikeluarkan. Setiap transaksi disimpan dalam riwayat mutasi stok agar perubahan
jumlah bahan dapat diperiksa kembali. Dengan demikian, fitur-fitur SCM tidak hanya
digunakan untuk menyimpan data, tetapi juga untuk membantu petugas mengikuti alur
kebutuhan bahan dari awal sampai akhir.
Pengembangan SCM dalam proyek ini perlu terhubung dengan tiga aplikasi
lain, yaitu Customer Relationship Management (CRM), Human Resource Management
(HRM), dan Keuangan. CRM mengirim informasi pesanan produk yang menjadi dasar
perhitungan kebutuhan bahan. Bagian Keuangan menangani persetujuan pembelian dan
informasi pembayaran, sedangkan HRM menyediakan data karyawan yang diperlukan
dalam kegiatan operasional. Pertukaran data direncanakan menggunakan REST API
agar setiap aplikasi tetap dapat dikembangkan oleh kelompok berbeda. Penelitian

2

## Halaman 6

mengenai integrasi rantai pasok menunjukkan bahwa koordinasi informasi antarfungsi
merupakan bagian penting dari pengelolaan rantai pasok berbasis digital [2].
Berdasarkan uraian tersebut, kelompok kami mengusulkan pengembangan
aplikasi SCM berbasis web dengan studi kasus PT Panata Jaya Mandiri. Aplikasi ini
dirancang untuk mengelola berbagai kategori produk filter melalui fitur supplier, bahan
baku, BOM, kebutuhan material, pengadaan, penerimaan, dan penggunaan bahan.
Integrasi dengan CRM, HRM, dan Keuangan diharapkan memudahkan pertukaran
informasi pesanan, kebutuhan bahan, serta transaksi pembelian tanpa harus
memasukkan data yang sama berulang kali. Pengembangan ini merupakan simulasi
akademik untuk menunjukkan penerapan integrasi aplikasi korporasi pada industri
manufaktur.
1.2 Rumusan Masalah
Berdasarkan uraian yang telah dijelaskan, rumusan masalah dari penelitian ini
adalah sebagai berikut:
1. Bagaimana merancang aplikasi SCM yang dapat mengelola pemasok,
persediaan bahan baku, serta kebutuhan material untuk beberapa kategori
produk filter?
2. Bagaimana merancang proses pengadaan dan pencatatan bahan baku, mulai dari
pengajuan pembelian hingga penerimaan dan penggunaan material?
3. Bagaimana merancang integrasi aplikasi SCM dengan CRM, HRM, dan
Keuangan melalui REST API agar pertukaran data dapat dilakukan sesuai
kebutuhan masing-masing bagian?
1.3 Tujuan Penelitian
Berdasarkan rumusan masalah yang telah dijelaskan, tujuan dari penelitian ini
adalah sebagai berikut:
1. Merancang aplikasi SCM berbasis web untuk mengelola data pemasok, bahan
baku, produk, BOM, dan persediaan.
2. Menyusun alur pengadaan serta pencatatan penerimaan dan penggunaan
material yang dapat ditelusuri melalui riwayat transaksi.
3. Merancang komunikasi data antara SCM dengan CRM, HRM, dan Keuangan
menggunakan REST API.

3

## Halaman 7

BAB II

TINJAUAN PUSTAKA

2.1 Integrasi Aplikasi Korporasi
Integrasi aplikasi korporasi merupakan upaya menghubungkan beberapa
aplikasi yang digunakan oleh bagian berbeda agar informasi dapat dipertukarkan sesuai
kebutuhan proses bisnis. Dalam perusahaan manufaktur, data pesanan pelanggan
berkaitan dengan perencanaan kebutuhan material, sedangkan pengadaan material
berkaitan dengan persetujuan pembelian dan pembayaran. Jika tiap bagian bekerja
dengan informasi yang berbeda, proses pengecekan menjadi lebih panjang. Digitalisasi
rantai pasok dapat membantu meningkatkan keterlihatan proses dan akses terhadap
informasi pemesanan [1].
Integrasi tidak berarti seluruh aplikasi harus menggunakan satu database.
Dalam rancangan proyek ini, CRM, SCM, HRM, dan Keuangan memiliki database dan
tanggung jawab masing-masing. Pertukaran data dilakukan melalui API yang
disepakati bersama, misalnya CRM mengirim data pesanan dan SCM mengirim status
kesiapan bahan. Penelitian Jing dan Fan [2] memperlihatkan peran integrasi rantai
pasok dalam hubungan antara transformasi digital dan kinerja rantai pasok. Hasil
penelitian tersebut menjadi landasan pentingnya koordinasi data, bukan bukti bahwa
rancangan proyek ini sudah meningkatkan kinerja perusahaan.
2.2 Supply Chain Management (SCM)
Supply Chain Management (SCM) berkaitan dengan pengelolaan kegiatan yang
diperlukan agar material dan informasi dapat mengalir dari pemasok sampai proses
pemenuhan permintaan. Pada manufaktur, kegiatan tersebut mencakup pemeriksaan
kebutuhan bahan, pengadaan, penyimpanan, serta pencatatan pemakaian material.
Kajian Adeyemi dkk. [1] membahas penggunaan teknologi Industri 4.0 untuk
mendukung visibilitas dan pengelolaan proses rantai pasok manufaktur.
Pada aplikasi yang akan dibuat, fungsi SCM dibatasi pada pengelolaan supplier,
bahan baku, produk dan BOM, permintaan kebutuhan material, pembelian, penerimaan
barang, dan penggunaan bahan. Pengiriman produk jadi serta pengendalian mesin
produksi belum menjadi bagian utama proyek. Batasan ini dibuat agar fitur yang
dikembangkan dapat diuji melalui satu alur yang jelas, mulai dari pesanan yang
diterima hingga ketersediaan bahan untuk produksi.

4

## Halaman 8

2.3 Gambaran PT Panata Jaya Mandiri
PT Panata Jaya Mandiri dipilih sebagai studi kasus pada bidang manufaktur
filter. Dokumen sertifikasi ISO 14001 yang tersedia untuk perusahaan tersebut
mencantumkan cakupan desain dan manufaktur filter udara, oli, bahan bakar, dan
hidraulik [3]. Informasi mengenai kategori produk ini digunakan untuk menentukan
cakupan katalog aplikasi.
Keempat kategori produk akan dikelola dalam satu sistem SCM, bukan dibuat
sebagai aplikasi yang terpisah. Setiap kategori dapat memiliki beberapa kode produk
dan masing-masing produk memiliki daftar bahan yang berbeda. Karena data BOM dan
transaksi internal perusahaan tidak tersedia untuk proyek ini, contoh bahan, pemasok,
stok, dan pembelian akan disusun sebagai data simulasi. Dengan cara ini, pengujian
tetap dapat menggambarkan alur manufaktur tanpa menganggap data contoh sebagai
informasi resmi perusahaan.
2.4 Bill of Materials (BOM) dan Kebutuhan Material
Bill of Materials (BOM) adalah daftar bahan atau komponen yang dibutuhkan
untuk membuat satu unit produk beserta jumlahnya. Dalam aplikasi SCM, BOM
menjadi penghubung antara data produk dan data bahan baku. Setiap produk filter akan
memiliki BOM tersendiri sehingga kebutuhan material dapat dihitung sesuai jenis dan
jumlah pesanan.
Sebagai contoh simulasi, apabila satu produk membutuhkan dua unit bahan A
dan pelanggan memesan 50 produk, kebutuhan kotornya adalah 100 unit bahan A.
Sistem kemudian membandingkan kebutuhan tersebut dengan stok yang tersedia dan
stok yang sudah dialokasikan. Perhitungan ini merupakan rancangan sederhana untuk
mendukung perencanaan kebutuhan material. Konsep perencanaan bahan dan akses
terhadap informasi permintaan merupakan bagian dari digitalisasi rantai pasok
manufaktur yang dibahas oleh Adeyemi dkk. [1]. Rancangan ini belum menerapkan
Material Requirements Planning (MRP) lengkap, seperti penjadwalan berdasarkan lead
time dan lot sizing.
2.5 Manajemen Persediaan
Manajemen persediaan merupakan kegiatan pencatatan dan pemantauan bahan
yang disimpan untuk mendukung operasional perusahaan. Informasi stok diperlukan
agar petugas dapat memeriksa kecukupan bahan sebelum proses produksi dilakukan.
Dalam konteks manufaktur, kemudahan memperoleh informasi permintaan dan

5

## Halaman 9

penggunaan sumber daya menjadi salah satu manfaat yang dibahas dalam kajian
digitalisasi rantai pasok [1].
Pada sistem yang diusulkan, stok akan bertambah setelah penerimaan barang
disahkan dan berkurang ketika bahan dikeluarkan untuk produksi. Setiap perubahan
dicatat dalam riwayat mutasi yang memuat jenis transaksi, jumlah, tanggal, dan
referensi dokumen. Selain jumlah stok, aplikasi juga menyediakan batas minimum
persediaan sebagai pengingat untuk memeriksa kebutuhan pembelian. Ketentuan ini
merupakan aturan bisnis yang dirancang untuk simulasi proyek, bukan kebijakan
persediaan resmi PT Panata Jaya Mandiri.
2.6 Pengadaan Bahan Baku dan Purchase Order (PO)
Pengadaan bahan baku dilakukan ketika persediaan yang tersedia belum
mencukupi kebutuhan. Dalam rancangan aplikasi, petugas SCM membuat permintaan
pembelian yang berisi jenis bahan, jumlah yang diperlukan, dan alasan pengadaan.
Permintaan tersebut diteruskan ke aplikasi Keuangan untuk diperiksa sebelum
dibuatkan purchase order (PO). Penggunaan sistem digital dalam rantai pasok dapat
membantu pengelolaan data permintaan dan pemesanan sehingga informasi lebih
mudah ditelusuri [1].
Setelah permintaan disetujui, SCM dapat menerbitkan PO kepada supplier.
Ketika barang diterima, petugas mencatat jumlah yang datang dan mencocokkannya
dengan dokumen pembelian. Informasi penerimaan dan tagihan kemudian dapat
digunakan oleh bagian Keuangan untuk proses pencocokan transaksi. Dalam proyek
ini, status permintaan dan pembelian akan dibuat jelas, misalnya diajukan, disetujui,
ditolak, dipesan, dan diterima, agar perpindahan proses antarmodul tidak
membingungkan.
2.7 REST API dan Pertukaran Data
Application Programming Interface (API) merupakan antarmuka yang
memungkinkan aplikasi saling bertukar data melalui aturan yang telah disepakati.
Proyek ini menggunakan pendekatan REST API dengan HTTP dan format JSON.
Melalui API, CRM dapat mengirim informasi pesanan kepada SCM tanpa harus
mengakses database SCM secara langsung. Demikian pula, SCM dapat mengirim
pengajuan pembelian kepada Keuangan dan meminta data karyawan yang relevan dari
HRM.
Pada implementasinya, endpoint akan dibuat menggunakan Flask. Dokumentasi
resmi Flask menjelaskan penggunaan routing, metode HTTP, dan pengolahan

6

## Halaman 10

permintaan dalam pengembangan aplikasi web [4]. Agar integrasi berjalan sesuai
rancangan, tiap kelompok perlu menyepakati format ID, isi JSON, kode status respons,
dan mekanisme autentikasi.
2.8 Teknologi Pengembangan Aplikasi
Backend aplikasi direncanakan menggunakan Python dengan framework Flask.
Flask dipilih karena mendukung pembuatan route dan penanganan permintaan HTTP
yang diperlukan untuk REST API. Dokumentasi resmi Flask [4] digunakan sebagai
acuan teknis ketika membuat endpoint, menerima data JSON, dan mengirim respons ke
aplikasi lain.
Data SCM akan disimpan menggunakan MySQL dalam tabel yang saling
berhubungan, seperti supplier, bahan baku, produk, BOM, pengadaan, dan mutasi stok.
Dokumentasi MySQL menjelaskan penggunaan database relasional dan transaksi
untuk menjaga konsistensi perubahan data [5]. Antarmuka aplikasi dibuat dengan
HTML, CSS, JavaScript, dan Bootstrap agar petugas dapat mengakses fitur melalui
browser. Pemilihan teknologi ini merupakan rencana implementasi kelompok dan
masih dapat disesuaikan dengan kesepakatan pengembangan.

7

## Halaman 11

BAB III

METODOLOGI

3.1 Pendekatan Pengembangan
Pengembangan aplikasi SCM dilakukan melalui analisis kebutuhan,
perancangan database dan API, pembuatan fitur, serta pengujian. Rancangan ini
menggunakan PT Panata Jaya Mandiri sebagai studi kasus simulasi. Dokumen acuan
kelompok besar menjadi dasar penyesuaian alur data SCM dengan Keuangan dan
HRM, sedangkan integrasi CRM tetap dipertahankan sebagai kebutuhan yang harus
disepakati bersama. Karena dokumen acuan belum memuat kontrak endpoint secara
lengkap, rincian teknis pada proposal ini merupakan usulan awal, bukan keputusan final
seluruh kelompok.
3.2 Analisis Kebutuhan Sistem
Pengguna utama SCM adalah petugas pengadaan dan gudang. Petugas
pengadaan mengelola supplier, BOM, kebutuhan bahan, purchase request, purchase
order (PO), dan harga bahan. Petugas gudang mencatat goods receipt, penggunaan
material, dan stok. Selain itu, SCM perlu menyediakan biaya material per order untuk
Keuangan, mengirim permintaan operator serta data lembur ke HRM, dan menerima
pesanan dari CRM. Setiap fitur dilengkapi validasi input dan hak akses sesuai peran
pengguna.

Tabel 1. Analisis Kebutuhan Sistem

| Jenis kebutuhan | Rincian |
| --- | --- |
| Fungsional | Kelola supplier, bahan, produk, BOM, kebutuhan material, pengajuan pembelian, PO, penerimaan, penggunaan, dan laporan stok. |
| Integrasi | CRM: pesanan dan status kesiapan bahan. Keuangan: PO, goods receipt, harga bahan, biaya per order, invoice, pembayaran, dan anggaran. HRM: permintaan operator, lembur, operator aktif, sertifikasi K3. |
| Nonfungsional | Login, validasi input, autentikasi API, pencegahan transaksi duplikat, histori perubahan, dan pesan kesalahan. |

3.3 Arsitektur Sistem dan Integrasi
Arsitektur usulan terdiri atas CRM, SCM, HRM, dan Keuangan, dengan
database terpisah pada setiap aplikasi. SCM menjadi pengelola utama data supplier,

8

## Halaman 12

bahan baku, BOM, PO, goods receipt, mutasi stok, harga material, dan biaya material
per pesanan. CRM mengelola data pelanggan dan pesanan. Keuangan mengelola
invoice, anggaran, dan pembayaran. HRM mengelola data operator, status aktif,
sertifikasi K3, dan lembur. Pertukaran data menggunakan REST API JSON tanpa
mengakses database modul lain secara langsung. Dokumen acuan kelompok besar
mengusulkan REST /v1, bearer token demo, X-Request-ID, format error seragam,
callback, dan integration log. Ketentuan tersebut akan digunakan sebagai dasar diskusi
kontrak API bersama.

Tabel 2. Arsitektur Sistem dan Integrasi

| Modul | Data yang dipertukarkan |
| --- | --- |
| CRM | ID pesanan, kode produk, jumlah pesanan, tanggal kebutuhan, status kesiapan bahan. |
| Keuangan | SCM → Keuangan: PO, goods receipt, harga material, biaya material per order. Keuangan → SCM: persetujuan (usulan), status invoice, pembayaran, sisa anggaran. |
| HRM | SCM → HRM: permintaan operator dan catatan lembur. HRM → SCM: operator aktif dan sertifikasi K3. |

3.4 Rancangan Alur Proses Bisnis
1. CRM mengirim ID pesanan, kode produk, jumlah, dan tanggal kebutuhan ke
SCM. Alur ini masih perlu disepakati dengan kelompok CRM.
2. SCM menghitung kebutuhan material setiap kategori filter berdasarkan BOM
dan stok yang belum dialokasikan.
3. Jika terdapat kekurangan, SCM membuat purchase request; Keuangan
memeriksa anggaran dan memberikan persetujuan sesuai kesepakatan integrasi.
4. SCM membuat PO yang telah disetujui, mencatat harga bahan, lalu mengirim
informasi PO ke Keuangan.
5. SCM mencatat goods receipt, memperbarui stok, dan mengirim data
penerimaan kepada Keuangan sebagai bahan three-way match dengan PO dan
invoice.
6. SCM mencatat penggunaan bahan dan biaya material per order untuk kebutuhan
perhitungan HPP oleh Keuangan. SCM juga mengirim permintaan operator dan

9

## Halaman 13

data lembur ke HRM, menerima status operator aktif serta sertifikasi K3, dan
memberi informasi kesiapan bahan kepada CRM.
3.5 Rancangan Fitur

Tabel 3. Rancangan Fitur

| Fitur | Fungsi utama |
| --- | --- |
| Dashboard | Ringkasan stok, permintaan material, pengadaan, dan bahan di bawah batas minimum. |
| Supplier | Menambah, melihat, memperbarui, dan menonaktifkan data supplier. |
| Bahan dan stok | Katalog bahan, satuan, stok minimum, mutasi stok. |
| Produk dan BOM | Empat kategori filter, kode produk, dan kebutuhan bahan per produk. |
| Permintaan material | Menghitung kebutuhan berdasarkan pesanan CRM dan stok tersedia. |
| Pengadaan | Purchase request, status persetujuan, dan PO. |
| Penerimaan dan penggunaan | Pencatatan barang masuk dan pengeluaran material. |
| Integrasi API | REST API CRM, Keuangan, HRM; log transaksi, callback, dan retry untuk pertukaran data. |
| Harga dan biaya material | Riwayat harga bahan serta biaya material per-order untuk pertukaran data dengan Keuangan. |
| Manpower dan lembur | Pengajuan kebutuhan operator dan pengiriman data lembur ke HRM. |
| Integration log | Pencatatan request ID, tujuan, status respons, waktu, dan upaya pengiriman ulang. |

3.6 Rancangan Database
Database SCM tetap mencakup suppliers, raw_materials, products,
bill_of_materials, production_requests, purchase_requests, purchase_request_details,
purchase_orders, purchase_order_details, goods_receipts, goods_receipt_details, dan
stock_movements. Untuk mendukung acuan kelompok besar, ditambahkan
material_prices, production_costs, manpower_requests, overtime_logs, dan
integration_logs. Tabel products menyimpan referensi kode produk dari CRM, bukan
menyalin seluruh data pelanggan. Harga material dan biaya per pesanan dicatat terpisah
agar dapat dikirim ke Keuangan. Relasi, kolom, dan batasan data akan ditetapkan pada
tahap desain database.

10

## Halaman 14

3.7 Rancangan Endpoint REST API

Tabel 4. Rancangan Endpoint REST API

| Endpoint usulan | Keterangan |
| --- | --- |
| POST /api/scm/production-requests | CRM mengirim permintaan material. |
| GET /api/scm/production-requests/{id} | CRM membaca status kesiapan bahan. |
| POST /api/finance/purchase-requests | SCM mengajukan pembelian ke Keuangan. |
| PATCH /api/scm/purchase-requests/{id}/approval | Keuangan mengirim status persetujuan. |
| GET /api/hrm/employees | SCM membaca data karyawan. |
| POST /api/finance/supplier-bills | SCM mengirim rincian tagihan supplier. |
| POST /v1/scm/manpower-requests | Usulan: SCM mengirim kebutuhan operator ke HRM melalui kontrak yang disepakati. |
| POST /v1/scm/overtime-logs | Usulan: mengirim data lembur ke HRM. |
| GET /v1/scm/integration-logs | Usulan: menampilkan catatan pertukaran data untuk pengujian. |

Contoh payload dari CRM: {"order_id":"ORD-001","product_id":"OIL-001","quantity":100,"requested_date":"2026-12-10"}. Kode tersebut hanya data
simulasi. Setiap transaksi lintas modul perlu memiliki ID unik dan X-Request-ID untuk
pelacakan. Pengiriman ulang dengan ID yang sama tidak boleh membuat PO,
penerimaan, atau biaya ganda. Detail nama endpoint, field, dan status respons perlu
disetujui bersama sebelum implementasi.
3.8 Tahapan Implementasi dan Pengujian
1. Menyepakati alur bisnis, daftar produk simulasi, kode data, dan kontrak API
antarkelompok.
2. Menyusun rancangan database, tampilan aplikasi, dan hak akses pengguna.
3. Membangun fitur supplier, bahan baku, BOM, pengadaan, penerimaan, dan
mutasi stok.
4. Menguji setiap endpoint menggunakan data simulasi dan menghubungkannya
dengan aplikasi kelompok lain.
5. Melakukan uji alur terpadu menggunakan beberapa kategori filter, termasuk
kondisi stok cukup dan stok kurang.
6. Mendokumentasikan screenshot, hasil pengujian, kesalahan yang ditemukan,
serta perbaikannya untuk laporan akhir.

11

## Halaman 15

Pengujian mencakup stok cukup dan stok kurang untuk beberapa kategori filter,
permintaan ganda, PO yang belum disetujui, barang datang dengan jumlah atau harga
berbeda, penolakan three-way match dengan status 422 sesuai acuan kelompok besar,
permintaan operator, callback pembayaran, serta autentikasi yang tidak valid. Log
integrasi digunakan untuk menelusuri permintaan, respons, dan pengiriman ulang. Hasil
pengujian baru akan dicantumkan pada laporan akhir setelah program dijalankan.

12

## Halaman 16

DAFTAR PUSTAKA

[1] O. A. Adeyemi, P. M. G. Pinto, F. Sunmola, A. M. Aibinu, J. O. Okesola, dan E. O.
Adeyemi. (2024). Towards the Adoption of Industry 4.0 Technologies in the Digitalization of
Manufacturing Supply Chain. Procedia Computer Science, 232, 337–347.
https://doi.org/10.1016/j.procs.2024.01.033

[2] H. Jing dan Y. Fan. (2024). Digital Transformation, Supply Chain Integration and Supply
Chain Performance: Evidence From Chinese Manufacturing Listed Firms. SAGE Open, 14(3),
1–18. https://doi.org/10.1177/21582440241281616

[3] TÜV SÜD PSB Pte Ltd. (2024). ISO 14001:2015 Certificate — PT Panata Jaya Mandiri.
https://afs.donaldson.com/content/dam/donaldson/corporate-
communications/certifications/ehs/iso-14001/Indonesia-Jakarta-ISO-14001.pdf

[4] Pallets. (2026). Flask Documentation. https://flask.palletsprojects.com/en/stable/

[5] Oracle. (2026). MySQL 8.4 Reference Manual. https://dev.mysql.com/doc/refman/8.4/en/

13
