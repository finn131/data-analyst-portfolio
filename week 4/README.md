# Week 4 — Database & SQL

> Latihan SQL berjenjang dari SELECT dasar sampai GROUP BY/HAVING, ditutup dengan satu studi kasus cleaning data yang mendokumentasikan setiap keputusan.

[← README utama](<../README.md>) · [← Week sebelumnya](<../week 2/README.md>) · [Week berikutnya →](<../week 5/README.md>)

## Ringkasan

Week ini adalah fondasi teknis untuk bekerja dengan database relasional. Ada dua bagian: **10 nomor quiz SQL** (9 file; part9 tidak ada) yang menaikkan level secara bertahap, dan **satu exercise cleaning** pada file CSV berisi data presenter/proyek.

Quiz dimulai dari konsep tabel-kolom-baris, lalu SELECT dan DISTINCT, filtering dengan WHERE, fungsi teks dan numerik, agregasi, JOIN dua tabel, JOIN dengan kondisi, import data multi-tabel, sampai GROUP BY/HAVING. Exercise cleaning melatih hal yang sering terlewat: menyeragamkan 113 varian nama menjadi 27 nama kanonik, menangani baris dengan lebih dari satu presenter, dan memutuskan kapan nilai aneh sebaiknya dipertahankan.

## Tujuan

- Memahami struktur tabel, kolom, baris, dan cara membaca data relasional.
- Menulis query SELECT, DISTINCT, alias, dan filtering dengan WHERE/OR.
- Menggunakan fungsi bawaan SQL (MOD, EXP, UPPER, LOWER, MIN, MAX) dan aggregate (SUM).
- Menggabungkan tabel dengan JOIN, termasuk JOIN yang punya kondisi tambahan.
- Mengimpor beberapa tabel sekaligus dan merapikan data sebelum dianalisis.
- Meringkas data dengan GROUP BY dan HAVING.
- Mendokumentasikan proses cleaning secara reproducible.

## Dataset

### Bagian SQL

| Materi | Tabel yang dipakai | Fokus |
|--------|--------------------|-------|
| Part 1 | Tabel latihan dasar | Tabel, kolom, baris, SELECT |
| Part 2 | Tabel latihan dasar | SELECT, DISTINCT, prefix, alias |
| Part 3 | Tabel latihan dasar | WHERE, OR, filtering |
| Part 4 | Tabel latihan dasar | MOD, EXP, UPPER, LOWER, MIN, MAX |
| Part 5 | Tabel latihan (revenue) | SUM dan laporan revenue |
| Part 6 | `tr_penjualan`, `ms_produk` | JOIN dua tabel |
| Part 7 | `tr_penjualan`, `ms_produk` | JOIN dengan kondisi |
| Part 8 | Customer, Invoice, Payment, Product, Subscription | Import multi-tabel + cleaning |
| Part 10 | `orderdetails`, `order` | GROUP BY, HAVING, JOIN |

> Part 9 tidak ada di repo — penomoran langsung dari part8 ke part10.

### Bagian cleaning

| Atribut | Detail |
|---------|--------|
| File input | `sample-file.csv` (tidak disertakan di repo) |
| File output | `cleaned-sample-file.csv` |
| Ukuran output | 399 baris × 3 kolom |
| Varian nama | 113 varian → 27 nama kanonik |
| Baris multi-presenter | 17 baris |

## Struktur Folder

```text
week 4/
├── README.md
└── Database/
    ├── QUIZ basis data part1.docx
    ├── QUIZ basis data part2.docx
    ├── ...
    ├── QUIZ basis data part8.docx
    ├── QUIZ basis data part10.docx
    ├── cleaned-sample-file.csv
    └── laporan-cleaning-sample-file.docx
```

## Deliverables

| File | Isi |
|------|-----|
| `QUIZ basis data part1.docx` – `part8.docx` | 8 quiz SQL, dari SELECT dasar sampai import multi-tabel |
| `QUIZ basis data part10.docx` | Quiz GROUP BY/HAVING + JOIN `orderdetails`/`order` |
| `cleaned-sample-file.csv` | Hasil cleaning: 399 baris × 3 kolom, nama presenter sudah kanonik |
| `laporan-cleaning-sample-file.docx` | Laporan proses cleaning, keputusan, dan link Google Drive |

## Hasil / Insight Kunci

**Progresi SQL yang dikuasai:**

- Dari membaca satu tabel → menggabungkan dua tabel → menggabungkan banyak tabel dengan kondisi.
- Dari filter baris → agregasi → pengelompokan dengan HAVING.
- Query revenue di part5 menunjukkan bagaimana SUM dipakai untuk laporan bisnis, bukan sekadar menghitung total.

**Hasil cleaning:**

- **113 varian nama** berhasil dipetakan ke **27 nama kanonik** — masalah utamanya variasi ejaan, spasi berlebih, dan format nama yang tidak konsisten.
- **17 baris** berisi lebih dari satu presenter.
- Spasi di awal/akhir nama di-trim.
- Nilai **"unknown"** dan **"?"** sengaja **dipertahankan** karena menghapusnya berarti kehilangan baris valid; keduanya diperlakukan sebagai kategori tersendiri.

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Query | SQL (DBMS apa pun yang mendukung JOIN dan GROUP BY) |
| Cleaning | Excel / Google Sheets |
| Dokumentasi | Microsoft Word |

## Cara Menjalankan

1. Buka file quiz `.docx` sesuai urutan part1 → part8 → part10.
2. Siapkan database lokal, lalu buat tabel sesuai instruksi di masing-masing quiz.
3. Jalankan query di DBMS pilihanmu — tidak ada file `.sql` jawaban, jadi query ditulis ulang dari instruksi.
4. Untuk bagian cleaning, buka `cleaned-sample-file.csv` dan bandingkan dengan `laporan-cleaning-sample-file.docx`.
5. Link Google Drive untuk file pendukung ada di laporan.

## Catatan / Keterbatasan

- **Raw `sample-file.csv` tidak disertakan**, jadi proses cleaning tidak bisa direproduksi dari nol — hanya hasil akhirnya yang tersedia.
- **Tidak ada file `.sql`** berisi jawaban query; semua jawaban ada di dalam dokumen quiz.
- **Part 9 tidak ada** di repo. Tidak ada penjelasan apakah memang tidak ditugaskan atau filenya hilang.
- **`cleaned-sample-file.csv` punya 111 baris duplikat.** Kemungkinan besar legitimate karena pasangan presenter/proyek memang berulang, tetapi keputusan ini belum didokumentasikan di laporan.
- Nama DBMS yang dipakai tidak tercatat, jadi ada kemungkinan perbedaan sintaks kalau query dijalankan di engine lain.
