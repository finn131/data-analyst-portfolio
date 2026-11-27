# Week 5 — Data Cleaning & Preparation

> Pipeline empat hari yang mengubah data breach mentah menjadi dataset analisis yang bersih, terdokumentasi, dan siap dipakai untuk EDA.

[← README utama](<../README.md>) · [← Week sebelumnya](<../week 4/README.md>) · [Week berikutnya →](<../week 6-7/README.md>)

## Ringkasan

Week ini adalah inti pekerjaan data preparation. Dataset Cyber Breach yang sudah dipahami di Week 2 diolah lewat **empat tahap berurutan**: audit, penanganan missing & duplicate, standardisasi, lalu feature engineering. Setiap tahap punya notebook dan output dataset sendiri, sehingga perubahan antar versi bisa dilacak. Hasil akhirnya adalah **777 baris × 21 kolom** tanpa missing value dan tanpa duplikat — naik dari 18 kolom di data mentah karena ada 6 fitur turunan baru dan beberapa kolom teknis yang dibuang.

## Tujuan

- Mengaudit dataset secara sistematis dan menangani missing value/duplikat dengan keputusan yang bisa dipertanggungjawabkan.
- Menyeragamkan format tanggal, teks, dan nama kolom, lalu mengubah kolom mentah menjadi fitur siap analisis.
- Mendokumentasikan setiap transformasi agar pipeline bisa direproduksi.

## Dataset

| Atribut | Detail |
|---------|--------|
| File input | `breached_services_info.csv` |
| Ukuran raw | 777 baris × 18 kolom (17 variabel + index) |
| Rentang | 2007-07-12 – 2024-05-30 |
| Total akun | 13,5 miliar |
| Catatan | File raw identik MD5 dengan raw di Week 2 |

Empat versi dataset dihasilkan sepanjang pipeline:

| Versi | Ukuran | Keterangan |
|-------|--------|------------|
| Raw | 777 × 18 | Data mentah, belum disentuh |
| v1 | 777 × 18 | Missing `Domain` diisi, duplikat dicek |
| v2 | 777 × 17 | Tanggal ISO 8601, domain lowercase, teks dirapikan, kolom snake_case |
| Final | 777 × 21 | `logo_path` & `description` dibuang, 6 fitur baru ditambahkan |

## Struktur Folder

```text
week 5/
├── README.md
└── data cleaning/
    ├── Notebook Audit.ipynb
    ├── Notebook Day 2 - Missing & Duplicate.ipynb
    ├── Notebook Day 3 - Standardisasi.ipynb
    ├── Notebook Day 4 - Data Preparation & Feature Engineering.ipynb
    ├── Initial Data Audit.xlsx
    ├── Data Cleaning Log.xlsx
    ├── Data Preparation Report.pdf
    ├── Data Standardization Report.pdf
    ├── Feature Engineering Documentation.pdf
    ├── Presentation.pptx
    └── Dataset/ (Raw, Clean v1, Clean v2, Final)
```

## Deliverables

| File | Isi |
|------|-----|
| `Notebook Audit.ipynb` | Audit 9 masalah kualitas data (IS-01–IS-09) |
| `Notebook Day 2 - Missing & Duplicate.ipynb` | Penanganan missing value dan pengecekan duplikat |
| `Notebook Day 3 - Standardisasi.ipynb` | Parsing tanggal, normalisasi teks, rename kolom |
| `Notebook Day 4 - Data Preparation & Feature Engineering.ipynb` | Seleksi kolom dan pembuatan 6 fitur turunan |
| `Initial Data Audit.xlsx` | Rekap temuan audit per kolom |
| `Data Cleaning Log.xlsx` | Log perubahan data |
| 3 PDF report | `Data Preparation Report.pdf`, `Data Standardization Report.pdf`, `Feature Engineering Documentation.pdf` |
| `Presentation.pptx` | Ringkasan pipeline untuk presentasi |
| 4 versi dataset | Raw, v1, v2, Final |

## Hasil / Insight Kunci

### Temuan audit (Day 1)

- **9 masalah** tercatat sebagai **IS-01 sampai IS-09**.
- **38 missing value** di kolom `Domain` (4,89%) dan **1 domain uppercase** (`OwnedCore.com`).
- **0 duplikat** pada data mentah.
- **3 kolom tanggal** masih string dan **746 deskripsi** mengandung HTML.
- **`PwnCount` sangat skewed**: mean 17,4 juta vs median 1,14 juta akun per breach.

### Transformasi utama

| Tahap | Aksi | Output |
|-------|------|--------|
| Day 2 | `Domain` missing (38 baris) diisi `"Unknown"`; duplikat dicek | v1: 777 × 18 |
| Day 3 | Tanggal → ISO 8601; domain lowercase; trim spasi; collapse spasi ganda; parse `DataClasses`; bersihkan HTML; rename 17 kolom ke snake_case | v2: 777 × 17 |
| Day 4 | Drop `logo_path` & `description`; tambah 6 fitur | Final: 777 × 21, 0 missing, 0 duplikat |

**6 fitur turunan:** `data_class_count`, `has_password`, `has_email`, `exposure_level`, `breach_year`, `breach_lag_days`.

### Insight setelah cleaning

| Temuan | Angka |
|--------|-------|
| Insiden yang membocorkan password | 587 (75,5%) |
| Insiden yang membocorkan email | 771 |
| Exposure level Major | 377 (48,5%) |
| Exposure level Moderate | 358 (46,1%) |
| Exposure level Critical | 30 (3,9%) |
| Exposure level Minor | 12 (1,5%) |
| Median breach lag | 205 hari |
| Total akun terdampak | 13,5 miliar |

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Bahasa | Python 3 |
| Manipulasi data | pandas, numpy |
| Excel | openpyxl |
| PDF report | reportlab |
| Notebook | Jupyter |

## Cara Menjalankan

Jalankan notebook **berurutan** dari folder `week 5/data cleaning`:

1. `Notebook Audit.ipynb`
2. `Notebook Day 2 - Missing & Duplicate.ipynb`
3. `Notebook Day 3 - Standardisasi.ipynb`
4. `Notebook Day 4 - Data Preparation & Feature Engineering.ipynb`

Keempat notebook memakai path yang di-resolve dari folder kerja (`Path.cwd()`), jadi bisa dijalankan selama Notebook dijalankan dari dalam `week 5/data cleaning` dan struktur folder tidak berubah.

> **Catatan:** Day 4 dulu hardcode path Windows; sekarang sudah diganti ke path relatif berbasis folder repo.

## Catatan / Keterbatasan

- **`Data Cleaning Log.xlsx` hanya mendokumentasikan Day 2** (missing & duplicate), bukan seluruh empat hari. Transformasi Day 3–4 baru terdokumentasi di notebook dan PDF.
- **Slide presentasi menulis "Lowercase: 39 baris Domain"**, padahal audit menemukan **1 baris uppercase** dan **38 baris Unknown**. Angka 39 adalah penjumlahan keduanya, tapi framing-nya menyesatkan karena dua hal itu berbeda.
- **Raw dataset adalah duplikat snapshot Week 2**, dan **`PwnCount` bukan jumlah korban unik** — total 13,5 miliar tidak bisa dibaca sebagai "13,5 miliar orang".
- Nilai `"Unknown"` pada `Domain` adalah hasil imputasi, bukan data asli. Analisis per domain sebaiknya mengecualikannya (seperti yang dilakukan di Week 6-7).
