# Data Analyst Portfolio — Simulasi Industri Junior Data Analyst

> Tujuh modul analisis data end-to-end — dari memilih dataset sampai membangun business case dan portfolio project — dikemas mengikuti alur kerja junior data analyst di industri.

**Author:** Eduardus Defino Ananda Hutama — Junior Data Analyst

## Tentang Program

Repo ini berisi hasil simulasi program junior data analyst yang terdiri dari **7 modul**: data collection, database & SQL, data cleaning, exploratory data analysis, problem solving, reporting & data storytelling, dan final project.

Alurnya dibuat berurutan: data collection → cleaning → EDA → problem solving → storytelling, dengan database & SQL sebagai fondasi teknis dan final project sebagai studi kasus mandiri. Dataset utama yang dipakai ada dua:

- **Cyber Breach Analysis (HIBP via Kaggle)** — 777 insiden kebocoran data global, 2007–2024, total 13,5 miliar akun terdampak. Dipakai di Week 2, 5, 6-7, 8-9, dan 10.
- **Marketing Campaign Performance (Kaggle)** — 1.800 campaign lintas Google Ads, Meta Ads, dan TikTok Ads sepanjang 2024. Dipakai di final project Week 11–12.

Setiap folder week punya README sendiri dengan konteks, deliverables, insight, cara menjalankan, dan catatan keterbatasan.

## Struktur Repo

```text
data analyst/
├── README.md
├── requirements.txt
├── data/cleaned_breach_data.csv   # dataset shared Week 6-9
├── scripts/cleaning.py             # path helper untuk notebook Week 6-7
├── week 2/                  # Data Collection & Understanding
│   └── Data collection/
├── week 4/                  # Database & SQL
│   └── Database/
├── week 5/                  # Data Cleaning & Preparation
│   └── data cleaning/
├── week 6-7/                # Exploratory Data Analysis
│   └── EDA/
├── week 8-9/                # Problem Solving & Business Recommendation
│   └── problem-solving/
├── week 10/                 # Reporting & Data Storytelling
│   └── Data-storytelling/
└── week 11-12/              # Final Project & Portfolio
    └── FINAL_PROJECT_MARKETING_CAMPAIGN/
```

> Week 1 dan Week 3 tidak ada di snapshot repo ini. Penomoran mengikuti urutan modul asli.

## Indeks Week

| Week | Topik | Dataset | Fokus | Deliverable utama | Status |
|------|-------|---------|-------|-------------------|--------|
| [Week 2](<week 2/README.md>) | Data Collection & Understanding | Cyber Breach (HIBP) + 2 kandidat | Pemilihan dataset, profiling, data dictionary | `Data Understanding Report.pdf`, `Data Dictionary.xlsx` | Lengkap |
| [Week 4](<week 4/README.md>) | Database & SQL | Tabel latihan SQL + `sample-file.csv` | SELECT, JOIN, aggregate, GROUP BY/HAVING, cleaning | 9 quiz docx (part1–8, 10), `cleaned-sample-file.csv` | Lengkap* |
| [Week 5](<week 5/README.md>) | Data Cleaning & Preparation | Cyber Breach (HIBP) | Audit, missing/duplicate, standardisasi, feature engineering | 4 notebook, 4 versi dataset, 6 dokumen | Lengkap* |
| [Week 6-7](<week 6-7/README.md>) | Exploratory Data Analysis | `data/cleaned_breach_data.csv` | Univariate, bivariate, korelasi, tren, segmen, outlier | 8 PDF report, 2 notebook, dashboard | Lengkap |
| [Week 8-9](<week 8-9/README.md>) | Problem Solving & Business Recommendation | `data/cleaned_breach_data.csv` | Business question, KPI, root cause, solusi, business case | `Final Business Case.pdf`, `Solution Analysis.xlsx` | Lengkap |
| [Week 10](<week 10/README.md>) | Reporting & Data Storytelling | Cyber Breach (HIBP) | Analisis naratif, visualisasi, dashboard, presentasi | `06_Final_Data_Story.pdf`, 13-slide deck | Lengkap* |
| [Week 11-12](<week 11-12/README.md>) | Final Project & Portfolio | Marketing Campaign (Kaggle) | EDA, root cause, rekomendasi budget, dashboard, report | `Final_Analysis_Report.pdf`, `Portfolio_Project.pdf` | Lengkap* |

**Arti status:**

- **Lengkap** — artefak dan dokumentasi tersedia, bisa dibuka langsung.
- **Lengkap\*** — artefak lengkap, tapi ada catatan kecil pada dokumentasi atau snapshot dataset (detail di README week masing-masing).
- **Perlu setup** — output sudah ada, tetapi notebook/script butuh file pendukung atau perbaikan path sebelum bisa dijalankan ulang.

## Dataset

| Dataset | Baris × Kolom | Periode | Dipakai di |
|---------|---------------|---------|------------|
| Cyber Breach Analysis (HIBP) | 777 × 18 (17 variabel + index) | 2007-07-12 – 2024-05-30 | Week 2, 5, 6-7, 8-9, 10 |
| Telco Customer Churn | 7.043 × 21 | — | Week 2 (kandidat) |
| Most Streamed Spotify Songs 2025 | 730 × 10 | — | Week 2 (kandidat) |
| Marketing Campaign Performance | 1.800 × 14 raw / 1.800 × 34 clean | 2024-01-01 – 2024-12-30 | Week 11-12 |
| `cleaned-sample-file.csv` (output cleaning) | 399 × 3 | — | Week 4 |

Dataset Cyber Breach mencakup **13.517.282.665 akun** terdampak. Angka ini adalah total `PwnCount` dari 777 insiden, bukan jumlah korban unik — satu orang bisa muncul di beberapa breach.

## Tools

| Kategori | Tools |
|----------|-------|
| Spreadsheet | Microsoft Excel / Google Sheets |
| Bahasa & analisis | Python 3, pandas, numpy |
| Visualisasi | matplotlib, seaborn |
| Notebook | Jupyter Notebook |
| Database | SQL |
| Reporting | openpyxl, reportlab |
| Presentasi & dokumen | PowerPoint, Word, PDF |

## Cara Navigasi

Kalau baru pertama kali buka repo ini, ikuti urutan berikut:

1. **[Week 2](<week 2/README.md>)** — pahami dataset dan konteks bisnisnya.
2. **[Week 4](<week 4/README.md>)** — latihan SQL dan cleaning dasar.
3. **[Week 5](<week 5/README.md>)** — lihat bagaimana data mentah dirapikan jadi dataset analisis.
4. **[Week 6-7](<week 6-7/README.md>)** — eksplorasi pola dan outlier.
5. **[Week 8-9](<week 8-9/README.md>)** — dari temuan ke pertanyaan bisnis dan rekomendasi.
6. **[Week 10](<week 10/README.md>)** — bagaimana temuan dikemas jadi cerita.
7. **[Week 11-12](<week 11-12/README.md>)** — final project dengan dataset dan problem yang berbeda.

Setiap README week punya link **prev/next** di bagian atas, jadi bisa dibaca berurutan tanpa balik ke halaman ini.

**Jalur review cepat:**

- **5 menit** — baca Week 10 dan `Portfolio_Project.pdf` di Week 11-12.
- **15 menit** — tambah Week 5 untuk melihat pipeline cleaning.
- **30 menit** — telusuri Week 11-12 dari charter sampai portfolio.
- **Interview prep** — `Business Case Interview - Panduan Jawaban.pdf` di Week 9.
- **Technical deep dive** — notebook Week 5 dan `src/` Week 11-12.

## Catatan Teknis / Known Issues

Repo ini adalah snapshot pembelajaran, jadi ada beberapa hal yang perlu diketahui sebelum mencoba re-run:

1. **Notebook Week 6-7 dan Week 8** bergantung pada `data/cleaned_breach_data.csv` dan `scripts/cleaning.py` di root repo. Keduanya sudah disertakan; jangan dipindah tanpa mengubah path di notebook.
2. **Path sudah relatif** di Week 5 Day 4 dan seluruh script Week 11-12. Jalankan Jupyter/script dari dalam repo agar helper `scripts/cleaning.py` tetap ketemu.
3. **Week 11-12** sudah diselaraskan: clean dataset 34 kolom, metrik platform berlabel mean per campaign vs blended weighted, gap ditulis 5,43 poin (2,32x), dan proyeksi R1 dihitung dari data (≈+$15,2 juta, ROAS 6,25x). Proyeksi tetap skenario, bukan eksperimen.
4. **Week 4**: quiz part9 tidak ada, raw `sample-file.csv` tidak disertakan, dan tidak ada file `.sql` berisi jawaban query.
5. **Week 2**: `Dataset Discovery.xlsx` menulis 776 baris, sedangkan aktual dataset 777 baris.
6. **Definisi "mega-breach" berbeda**: Week 7 memakai 129 outlier IQR, Week 10 memakai 27 insiden dengan >100 juta record. Jangan dibandingkan langsung tanpa label.
7. **Naming folder belum konsisten** (spasi, huruf besar/kecil, `week 6-7` vs `Week 6`). Week 1 dan Week 3 tidak ada di snapshot.
8. **`requirements.txt` sudah tersedia** di root; raw breach CSV muncul dua kali (Week 2 dan Week 5) sebagai snapshot — bukan dua dataset berbeda.
9. **Week 10**: angka 12,05 miliar adalah total record 761 breach organisasi 2007–2024, bukan subset 2011–2024 (subset = 11,67 miliar/751 breach). Angka 97 insiden 2016 juga hanya untuk 761 breach organisasi; total 777 record = 101 insiden.

---

Dibuat untuk keperluan portfolio. Silakan buka README week untuk detail metodologi dan insight tiap modul.
