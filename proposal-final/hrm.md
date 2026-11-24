---
source: Rancangan_Sistem_HRM_Kelompok12.pdf
source_path: /home/primarizki/project/proposal-divisi/proposal-final/Rancangan_Sistem_HRM_Kelompok12.pdf
pages: 20
extracted_at: 2026-11-24
method: "pdftotext -layout"
status: derived transcript
catatan: "Sumber kebenaran adalah ../HASIL-DISKUSI-FINAL.md, ../API-CONTRACT.md, ../SINKRONISASI-4-DIVISI.md."
---

## Halaman 1

LAPORAN UAS MK
INTEGRASI APLIKASI KORPORASI

Industri Manufaktur (PT Panata Jaya Mandiri)

Modul Human Resource Management (HRM)

Disusun Oleh:
Kelompok 12 SD-A1 :

Aisya Rizkya Hidayah                      164231034
Bonita Salwa Kalisha                      164231070
Greg Ezra Sebastian Sitorus               164241077
Aulia Rachmat Aditya                      164241080

PROGRAM STUDI S1 TEKNOLOGI SAINS DATA
FAKULTAS TEKNOLOGI MAJU DAN MULTIDISIPLIN
UNIVERSITAS AIRLANGGA
SURABAYA
2026

## Halaman 2

```
                                                    DAFTAR ISI

BAB I....................................................................................................................... 3
PENDAHULUAN...................................................................................................3
      1.1 Human Resource Management pada Perusahaan Manufaktur...................3
      1.2 Rumusan Masalah.......................................................................................4
      1.3 Tujuan Penelitian........................................................................................4
BAB II..................................................................................................................... 5
HASIL DAN PEMBAHASAN.............................................................................. 5
      2.1 Gambaran Umum Sistem............................................................................5
      2.2 Modul Karyawan dan Sertifikasi K3..........................................................7
      2.3 Modul Absensi, Lembur, dan Cuti..............................................................9
      2.4 Modul Rekrutmen dan Manpower............................................................11
      2.5 Modul Penggajian (Payroll)......................................................................13
      2.6 Modul Integration Hub dan Audit Log.....................................................16
BAB III.................................................................................................................. 19
KESIMPULAN DAN REKOMENDASI...........................................................19
      3.1 Kesimpulan...............................................................................................19
      3.2 Rekomendasi.............................................................................................19
```

2

## Halaman 3

BAB I

PENDAHULUAN

1.1 Human Resource Management pada Perusahaan Manufaktur

Human Resource Management (HRM) atau manajemen sumber daya manusia adalah rangkaian kegiatan untuk merekrut, melatih, menilai, dan memberi kompensasi kepada karyawan, sekaligus menjaga hubungan kerja, kesehatan, dan keselamatan mereka [1]. Pada perusahaan manufaktur, HRM berperan langsung terhadap kelancaran produksi. Jumlah operator harus sesuai dengan beban produksi, jadwal shift dan lembur harus tercatat dengan benar, operator mesin wajib memiliki sertifikat Keselamatan dan Kesehatan Kerja (K3) yang masih berlaku, dan gaji harus dibayar tepat waktu sesuai kehadiran serta lembur. Materi perkuliahan membagi HRM ke dalam delapan komponen inti, yaitu perencanaan tenaga kerja, rekrutmen, onboarding, penilaian kinerja, pelatihan, kompensasi, kepatuhan, dan absensi [4].

Kegiatan HRM tersebut tidak berdiri sendiri. Kebutuhan tambahan operator berasal dari bagian produksi dan gudang yang dikelola sistem Supply Chain Management (SCM). Komisi tenaga penjualan berasal dari sistem Customer Relationship Management (CRM). Persetujuan anggaran rekrutmen dan pembayaran gaji ditangani sistem Keuangan. Tanpa integrasi, data-data ini dipindahkan secara manual melalui pesan, email, atau spreadsheet, sehingga rawan terlambat, tercatat dua kali, atau salah orang.

Dokumen ini berisi rancangan sistem HRM Kelompok 12 untuk studi kasus PT Panata Jaya Mandiri, perusahaan manufaktur komponen otomotif. Pembahasan dibatasi sampai tahap perancangan, yaitu pembagian modul, data yang dipertukarkan dengan kelompok lain, dan diagram alir (flowchart) setiap proses. Implementasi aplikasi akan dikerjakan pada tahap berikutnya berdasarkan rancangan ini.

Sistem HRM dirancang terdiri atas lima modul, yaitu Karyawan dan Sertifikasi K3, Absensi, Lembur, dan Cuti, Rekrutmen dan Manpower, Penggajian (Payroll), serta Integration Hub dan Audit Log. Integrasi dengan sistem SCM (Kelompok 8), CRM (Kelompok 7), dan Keuangan (Kelompok 2) direncanakan melalui REST API dengan format JSON dan autentikasi Bearer Token [3], [5]. Setiap sistem memiliki basis data sendiri dan hanya berkomunikasi melalui layanan yang disepakati, sesuai prinsip Service-Oriented Architecture (SOA) [2], [6].

3

## Halaman 4

1.2 Rumusan Masalah

Berdasarkan uraian yang telah dijelaskan, rumusan masalah dari penelitian ini adalah sebagai berikut:

1. Bagaimana rancangan modul sistem HRM yang dapat mengelola data karyawan, sertifikasi K3, absensi, cuti, rekrutmen, dan penggajian di PT Panata Jaya Mandiri?
2. Bagaimana rancangan alur pertukaran data antara sistem HRM dengan sistem SCM, CRM, dan Keuangan pada kelompok besar manufaktur?
3. Bagaimana rancangan pengamanan dan pencatatan pertukaran data antara sistem HRM dan sistem mitra?

1.3 Tujuan Penelitian

Berdasarkan rumusan masalah yang telah dijelaskan, tujuan dari penelitian ini adalah sebagai berikut:

1. Merancang modul sistem HRM beserta diagram alir setiap prosesnya untuk PT Panata Jaya Mandiri.
2. Merancang data yang dipertukarkan dan alur integrasi sistem HRM dengan sistem SCM, CRM, dan Keuangan melalui REST API berformat JSON.
3. Merancang mekanisme autentikasi Bearer Token dan audit log agar setiap pertukaran data antarsistem aman dan dapat ditelusuri.

4

## Halaman 5

BAB II

HASIL DAN PEMBAHASAN

Bab ini menyajikan hasil perancangan sistem HRM. Pembahasan diawali dengan gambaran umum sistem, yaitu arsitektur, pembagian modul, dan rancangan data yang dipertukarkan dengan kelompok lain. Setelah itu setiap modul dijelaskan melalui diagram alir proses utamanya.

2.1 Gambaran Umum Sistem
2.1.1 Arsitektur Rancangan

> [Gambar: Gambar 2.1.1 Rancangan Arsitektur Sistem HRM dan Sistem Mitra]

Pengguna sistem HRM adalah Admin HR, HR Manager, dan karyawan. Mereka mengakses sistem melalui antarmuka web. Sistem mitra mengakses HRM melalui layanan API dengan format JSON dan Bearer Token. Antarmuka web dan layanan API sama-sama memakai modul HRM, sehingga aturan bisnis seperti perhitungan gaji cukup dibuat satu kali. Basis data HRM hanya diakses oleh sistem HRM, sehingga kelompok lain tidak membaca atau mengubah tabel HRM secara langsung.

5

## Halaman 6

2.1.2 Pembagian Modul

Sistem HRM dibagi menjadi lima modul seperti pada Tabel 2.1. Modul Karyawan menjadi pusat data karena seluruh modul lain dan sistem mitra mengacu pada kode karyawan EMP-xxx.

Tabel 2.1 Rancangan Modul Sistem HRM

| Modul | Fungsi Utama | Pengguna |
|---|---|---|
| Karyawan & Sertifikasi K3 | Mengelola data induk karyawan (EMP-xxx), departemen, jabatan, gaji pokok, dan sertifikat K3 | Admin HR |
| Absensi, Lembur & Cuti | Mencatat kehadiran harian, jam lembur (termasuk dari SCM), serta pengajuan dan persetujuan cuti | Admin HR, HR Manager, karyawan |
| Rekrutmen & Manpower | Menerima permintaan tenaga kerja, mengecek anggaran ke Keuangan, menyeleksi pelamar, dan membuat data karyawan baru | Admin HR |
| Penggajian (Payroll) | Menghitung gaji per periode, mengirim rekap ke Keuangan, dan menerbitkan slip gaji | Admin HR |
| Integration Hub & Audit Log | Mengatur koneksi dan kredensial mitra serta mencatat setiap pertukaran data | Admin HR |

2.1.3 Rancangan Pertukaran Data dengan Kelompok Lain

Tabel 2.2 merangkum data yang direncanakan untuk dipertukarkan antara HRM dan sistem mitra. Arah keluar berarti HRM yang meminta atau mengirim data ke mitra, sedangkan arah masuk berarti mitra yang memanggil layanan HRM. Rincian nama endpoint dan field akan disepakati bersama kelompok besar sebelum tahap implementasi.

Tabel 2.2 Rancangan Data yang Dipertukarkan

| Data | Arah | Mitra | Kegunaan |
|---|---|---|---|
| Data karyawan (EMP-xxx) | Masuk | Keuangan, CRM, SCM | Mitra memakai ID karyawan yang sama |
| Permintaan tenaga kerja | Masuk | SCM, CRM | Dasar pembukaan lowongan |
| Cek anggaran rekrutmen | Keluar | Keuangan | Persetujuan anggaran lowongan |
| Data lembur shift | Keluar | SCM | Komponen lembur pada payroll |

6

## Halaman 7

| Data | Arah | Mitra | Kegunaan |
|---|---|---|---|
| Komisi sales | Keluar | CRM | Komponen komisi pada payroll |
| Rekap payroll | Keluar | Keuangan | Pengajuan pembayaran gaji |
| Status pembayaran gaji | Masuk | Keuangan | Mengubah status batch menjadi PAID |

2.2 Modul Karyawan dan Sertifikasi K3
2.2.1 Alur Pendaftaran Karyawan

> [Gambar: Gambar 2.2.1 Diagram Alir Pendaftaran Karyawan]

Admin HR mengisi data karyawan baru, yaitu nama, departemen, jabatan, gaji pokok, tunjangan, dan role integrasi. Role integrasi menandai karyawan yang datanya dibutuhkan mitra, misalnya tenaga penjualan untuk CRM atau operator

7

## Halaman 8

gudang untuk SCM. Jika data belum lengkap, sistem menampilkan pesan pada kolom yang salah. Jika sudah benar, sistem membuat kode unik EMP-xxx dan menyimpan karyawan dengan status AKTIF. Sejak saat itu data karyawan dapat dibaca oleh sistem mitra melalui API.

2.2.2 Alur Pengelolaan Sertifikasi K3

> [Gambar: Gambar 2.2.2 Diagram Alir Pengelolaan Sertifikasi K3]

Sertifikat K3 dicatat per karyawan, lengkap dengan nama sertifikat, penerbit, dan tanggal kedaluwarsa. Sistem memeriksa masa berlaku setiap sertifikat. Sertifikat yang akan habis dalam 30 hari ditandai SEGERA HABIS dan muncul sebagai peringatan di dashboard, sehingga HRD dapat menjadwalkan perpanjangan sebelum operator dilarang mengoperasikan mesin.

8

## Halaman 9

2.3 Modul Absensi, Lembur, dan Cuti
2.3.1 Alur Pencatatan Absensi dan Lembur

> [Gambar: Gambar 2.3.1 Diagram Alir Pencatatan Absensi dan Lembur]

Admin HR mencatat kehadiran harian setiap karyawan dengan status HADIR, IZIN, SAKIT, CUTI, atau ALPHA, beserta jam reguler dan jam lembur. Pada akhir periode, HRM meminta data lembur shift karyawan gudang dan produksi ke sistem SCM. Data dari SCM disimpan dengan sumber SCM_SYNC agar dapat dibedakan dari catatan internal. Jika SCM tidak merespons, kegagalan dicatat di audit log dan perhitungan tetap memakai data internal. Rekap kehadiran dan lembur per periode kemudian dipakai modul Payroll.

9

## Halaman 10

2.3.2 Alur Pengajuan dan Persetujuan Cuti

> [Gambar: Gambar 2.3.2 Diagram Alir Pengajuan dan Persetujuan Cuti]

Karyawan atau Admin HR mengajukan cuti dengan mengisi jenis cuti, tanggal, dan alasan. Sistem terlebih dahulu memeriksa sisa kuota cuti. Pengajuan yang lolos disimpan dengan status PENDING lalu ditinjau HR Manager. Jika disetujui, status menjadi APPROVED, kuota cuti berkurang, dan tanggal cuti tercatat pada absensi sehingga tidak dihitung sebagai ALPHA. Jika ditolak, status menjadi REJECTED.

10

## Halaman 11

2.4 Modul Rekrutmen dan Manpower
2.4.1 Alur Permintaan Tenaga Kerja dan Cek Anggaran

> [Gambar: Gambar 2.4.1 Diagram Alir Permintaan Tenaga Kerja dan Cek Anggaran]

Kebutuhan tenaga kerja berasal dari SCM atau CRM. Kedua sistem tersebut mengirim permintaan tenaga kerja (manpower request) ke HRM melalui API, berisi posisi, departemen, jumlah orang, dan estimasi gaji. HRM menyimpan permintaan dengan status anggaran BELUM_CEK, lalu meminta persetujuan anggaran ke sistem Keuangan. Jika anggaran disetujui, lowongan dibuka dengan status OPEN. Jika ditolak, status anggaran menjadi REJECTED dan peminta dapat melihatnya melalui API.

11

## Halaman 12

2.4.2 Alur Seleksi Pelamar dan Onboarding

> [Gambar: Gambar 2.4.2 Diagram Alir Seleksi Pelamar dan Onboarding]

Pelamar ditambahkan pada lowongan yang berstatus OPEN, kemudian melalui tahap SCREENING, INTERVIEW, dan OFFERED. Pelamar yang tidak lolos atau menolak tawaran diberi status REJECTED. Ketika pelamar mencapai tahap HIRED, sistem langsung membuat data karyawan baru dengan kode EMP-xxx (auto-onboarding), sehingga Admin HR tidak perlu mengetik ulang datanya.

12

## Halaman 13

Proses ini diulang sampai jumlah kebutuhan terpenuhi, lalu lowongan ditutup dengan status CLOSED.

2.5 Modul Penggajian (Payroll)
2.5.1 Alur Perhitungan Payroll

> [Gambar: Gambar 2.5.1 Diagram Alir Perhitungan Payroll]

Payroll dihitung per periode bulan. Sistem mengambil karyawan berstatus AKTIF beserta gaji pokok dan tunjangan, rekap lembur dari modul absensi, serta

13

## Halaman 14

data komisi sales per EMP-xxx dari sistem CRM. Setelah itu sistem menghitung potongan dan gaji bersih setiap karyawan dengan komponen pada Tabel 2.3. Jika hasilnya belum benar, Admin HR memperbaiki data karyawan atau absensi lalu menghitung ulang. Hasil yang sudah benar disimpan sebagai batch payroll berstatus DRAFT.

Tabel 2.3 Rancangan Komponen Perhitungan Gaji

| Komponen | Sumber Data | Keterangan |
|---|---|---|
| Gaji pokok + tunjangan | Modul Karyawan | Sesuai jabatan karyawan |
| Lembur | Modul Absensi dan SCM | Jam lembur pada periode tersebut dikali tarif lembur |
| Komisi | CRM (Kel. 7) | Total komisi per EMP-xxx pada periode tersebut |
| Potongan | Perhitungan HRM | PPh 21, BPJS, dan potongan ketidakhadiran (ALPHA) |
| Gaji bersih | Perhitungan HRM | Gaji pokok + tunjangan + lembur + komisi − potongan |

14

## Halaman 15

2.5.2 Alur Pembayaran Gaji melalui Keuangan

> [Gambar: Gambar 2.5.2 Diagram Alir Pembayaran Gaji melalui Keuangan]

Batch payroll berstatus DRAFT dikirim ke sistem Keuangan dalam bentuk rekap berisi kode batch, periode, jumlah karyawan, total gaji, serta rincian per karyawan. Keuangan mengembalikan nomor referensi dan status batch berubah menjadi MENUNGGU PEMBAYARAN. Setelah gaji dibayarkan, Keuangan memanggil layanan callback HRM sehingga status batch berubah menjadi PAID. Jika callback tidak diterima, Admin HR dapat mengecek status pembayaran ke Keuangan secara manual. Setelah PAID, slip gaji setiap karyawan dapat dibuka dan dicetak.

15

## Halaman 16

2.6 Modul Integration Hub dan Audit Log
2.6.1 Alur Mitra Mengakses Data HRM

> [Gambar: Gambar 2.6.1 Diagram Alir Mitra Mengakses Layanan HRM]

Setiap kelompok mitra diberi client ID dan client secret. Untuk mengakses data HRM, mitra terlebih dahulu menukar kredensial tersebut dengan Bearer Token. Token kemudian dikirim pada header Authorization di setiap request. HRM memeriksa keabsahan token dan cakupan aksesnya (scope), misalnya CRM hanya boleh membaca data, sedangkan Keuangan boleh membaca dan mengirim status

16

## Halaman 17

pembayaran. Request yang gagal ditolak dengan kode 401, dan seluruh request, baik berhasil maupun ditolak, dicatat di audit log.

2.6.2 Alur HRM Memanggil Sistem Mitra

> [Gambar: Gambar 2.6.2 Diagram Alir HRM Memanggil Sistem Mitra]

Ketika modul HRM membutuhkan data dari mitra, Integration Hub mengambil konfigurasi mitra yang tersimpan, yaitu alamat server, kredensial, dan pemetaan field. Pemetaan field diperlukan karena setiap kelompok dapat memakai nama field yang berbeda, misalnya employee_id dan emp_code. Respons yang berhasil dipetakan ke format HRM lalu disimpan pada modul terkait. Respons yang

17

## Halaman 18

gagal dicatat di audit log dan dapat diulang, sehingga kesalahan integrasi mudah ditelusuri.

18

## Halaman 19

BAB III

KESIMPULAN DAN REKOMENDASI

3.1 Kesimpulan

Sistem HRM Kelompok 12 untuk PT Panata Jaya Mandiri dirancang dengan lima modul, yaitu Karyawan dan Sertifikasi K3, Absensi, Lembur, dan Cuti, Rekrutmen dan Manpower, Penggajian (Payroll), serta Integration Hub dan Audit Log. Modul Karyawan menjadi sumber utama data karyawan dengan kode EMP-xxx yang dipakai bersama oleh seluruh kelompok.

Alur integrasi dirancang melalui REST API berformat JSON. SCM dan CRM mengirim permintaan tenaga kerja dan membaca data karyawan, HRM mengambil data lembur dari SCM dan komisi dari CRM, sedangkan Keuangan menyetujui anggaran rekrutmen dan mengonfirmasi pembayaran gaji. Seluruh proses tersebut telah dituangkan dalam diagram alir setiap modul.

Keamanan pertukaran data dirancang dengan kredensial client dan Bearer Token, sedangkan keterlacakan dirancang dengan audit log yang mencatat setiap request dan respons, termasuk yang gagal atau ditolak.

3.2 Rekomendasi

Berdasarkan rancangan di atas, beberapa rekomendasi untuk tahap selanjutnya adalah sebagai berikut:

- Menyepakati format data bersama kelompok besar, terutama nama endpoint, nama field, format ID karyawan EMP-xxx, dan format periode gaji, sebelum implementasi dimulai.
- Mengimplementasikan rancangan secara bertahap, dimulai dari modul Karyawan sebagai pusat data, lalu Absensi, Rekrutmen, Payroll, dan terakhir integrasi dengan sistem mitra.
- Menambahkan login dan pembagian hak akses per peran (Admin HR, HR Manager, dan karyawan) pada tahap implementasi agar data gaji hanya dapat dibuka oleh pihak yang berwenang.

19

## Halaman 20

DAFTAR PUSTAKA

[1] G. Dessler, Human Resource Management, 16th ed. Hoboken, NJ: Pearson, 2020.

[2] T. Erl, Service-Oriented Architecture: Concepts, Technology, and Design. Upper Saddle River, NJ: Prentice Hall, 2005.

[3] R. T. Fielding, "Architectural Styles and the Design of Network-based Software Architectures," Disertasi Ph.D., University of California, Irvine, 2000.

[4] A. Fajar, "Human Resource Management (HRM)," Materi Kuliah TM 13 Integrasi Aplikasi Korporasi, Program Studi S1 Teknologi Sains Data, Universitas Airlangga, Surabaya, 2026.

[5] Tim Dosen Integrasi Aplikasi Korporasi, "RESTful API," Materi Kuliah TM 12 Integrasi Aplikasi Korporasi, Universitas Airlangga, Surabaya, 2026.

[6] Tim Dosen Integrasi Aplikasi Korporasi, "Service Oriented Architecture (SOA)," Materi Kuliah TM 11 Integrasi Aplikasi Korporasi, Universitas Airlangga, Surabaya, 2026.

20
