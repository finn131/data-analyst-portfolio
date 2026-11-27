# Week 11-12 — Final Project & Portfolio

> Final project end-to-end: menilai performa 1.800 campaign lintas tiga platform, menemukan kebocoran budget, lalu menyusun rekomendasi re-alokasi yang terukur.

[← README utama](<../README.md>) · [← Week sebelumnya](<../week 10/README.md>) · Week berikutnya: —

## Ringkasan

Final project memakai dataset yang berbeda dari modul sebelumnya: **Marketing Campaign Performance & Budget Efficiency**. Dataset berisi 1.800 campaign dari Google Ads, Meta Ads, dan TikTok Ads sepanjang 2024, mencakup 4 campaign type, 5 industri, dan 7 negara. Pertanyaan utamanya: **apakah budget sudah ditempatkan di platform dan segmen yang paling efisien?** Jawabannya tidak. Blended ROAS 4,88x terlihat sehat, tetapi di baliknya ada 136 campaign rugi, konsentrasi loss di Google Ads, dan penurunan ROAS yang konsisten seiring naiknya spend. Project ini berakhir dengan lima rekomendasi yang punya target dan estimasi dampak.

## Tujuan

- Menjalankan siklus analisis lengkap: charter → cleaning → EDA → root cause → rekomendasi → report → portfolio.
- Mengukur performa campaign dengan metrik yang konsisten (ROAS, CPA, profit).
- Mengidentifikasi sumber inefisiensi budget dan segmen yang paling terdampak.
- Menyusun rekomendasi re-alokasi dengan estimasi dampak, lalu mengemasnya menjadi dashboard, report, presentasi, dan portfolio PDF.

## Dataset

| Atribut | Detail |
|---------|--------|
| Sumber | Kaggle — `nudratabbas/global-ads-performance-google-meta-tiktok` |
| Lisensi | CC0 |
| Periode | 2024-01-01 – 2024-12-30 |
| Campaign | 1.800 |
| Cakupan | 3 platform (Google Ads, Meta Ads, TikTok Ads), 4 campaign type, 5 industri, 7 negara |
| Raw | 1.800 × 14 kolom |
| Clean | 1.800 × 34 kolom, 0 missing, 0 duplikat |

## Struktur Folder

```text
week 11-12/
├── README.md
└── FINAL_PROJECT_MARKETING_CAMPAIGN/
    ├── 01_Project_Charter/
    ├── 02_Data/ (Raw_Dataset, Clean_Dataset)
    ├── 03_Data_Cleaning/
    ├── 04_Analysis/ (EDA_Notebook.ipynb, EDA_Report.pdf, eda_findings.json, 12 figures)
    ├── 05_Business_Analysis/ (Root_Cause_Analysis.pdf, Recommendation_Matrix.xlsx, 7 figures)
    ├── 06_Dashboard/ (Final_Dashboard.xlsx, 8 sheet)
    ├── 07_Report/ (Final_Analysis_Report.pdf)
    ├── 08_Presentation/ (Final_Presentation.pptx, 14 slide)
    ├── 09_Portfolio/ (Portfolio_Project.pdf)
    └── src/ (pipeline)
```

## Deliverables

| Area | File utama |
|------|------------|
| Setup | `Project_Charter.pdf`, `02_Data/` (raw & clean), `Data_Cleaning_Log.xlsx` |
| EDA | `EDA_Report.pdf`, `EDA_Notebook.ipynb`, 12 figures |
| Business analysis | `Root_Cause_Analysis.pdf`, `Recommendation_Matrix.xlsx`, 7 figures |
| Dashboard & report | `Final_Dashboard.xlsx` (8 sheet), `Final_Analysis_Report.pdf` |
| Diseminasi | `Final_Presentation.pptx` (14 slide), `Portfolio_Project.pdf` |

## Hasil / Insight Kunci

### Baseline

| Metrik | Nilai |
|--------|-------|
| Ad spend / Revenue | $11.108.749 / $54.183.331 |
| Blended ROAS / Konversi | 4,88x / 326.812 |
| Campaign profitable / unprofitable | 1.664 (92,4%) / 136 (7,6%) |
| Gross loss | -$416.602 |

**Konsentrasi loss:** 84,5% gross loss berasal dari **Google Ads**. Di level segmen, **Healthcare** mencatat loss terbesar (-$128.268), diikuti **Canada** (-$107.905).

### Performa platform

| Platform | Share spend | ROAS mean | CPA mean | ROAS weighted | CPA weighted |
|----------|-------------|-----------|----------|---------------|--------------|
| Google Ads | 57,2% | 4,11x | $64,06 | 3,47x | $48,43 |
| Meta Ads | 18,9% | 6,92x | $39,10 | 5,66x | $28,75 |
| TikTok Ads | 23,9% | 9,54x | $29,20 | 7,62x | $21,67 |

> **Cara membaca:** kolom *mean* adalah rata-rata per campaign (setiap campaign berbobot sama). Kolom *weighted* dihitung dari total revenue ÷ total spend (campaign besar lebih berpengaruh). Keduanya sah, tapi **jangan dicampur** — blended ROAS 4,88x adalah angka weighted.

### Diminishing returns

ROAS turun **59%** dari Q1 (8,96x) ke Q5 (3,66x). Di Q5 ada **$29,96 juta revenue at risk** — budget besar tidak lagi menghasilkan efisiensi yang sebanding.

### Rekomendasi

| Kode | Aksi | Estimasi dampak |
|------|------|-----------------|
| R1 | Re-alokasi 20pp Google Ads Display → TikTok Ads Search | $2,22 juta; proyeksi +$15,2 juta revenue; ROAS ~6,25x (dihitung dari data) |
| R2 | Pause 136 campaign rugi + circuit-breaker ROAS <1 | ROAS naik ke 5,40x |
| R3 | Perbaiki segmen Healthcare | Target ROAS ≥7,5x |
| R4 | Potong loss Canada + UK 50% | Mengurangi loss di Canada dan UK |
| R5 | Migrasi Shopping → Video | +$2,1 juta |

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Bahasa & visualisasi | Python, pandas, numpy, matplotlib, seaborn |
| Excel & PDF | openpyxl, reportlab, Pillow |
| Notebook | Jupyter |
| Data source | Kaggle API |

## Cara Menjalankan

```bash
pip install pandas numpy matplotlib seaborn openpyxl reportlab pillow kaggle
```

Jalankan dari root project (`FINAL_PROJECT_MARKETING_CAMPAIGN`):

```text
download_data.py → 01_clean.py → 03_eda.py → 04_root_cause.py
→ 05_dashboard.py → generate_final_report.py → generate_portfolio.py
```

`02_charter.py` dan `06_root_cause_pdf.py` opsional.

> **Catatan:** Seluruh path sudah relatif terhadap lokasi script/notebook (`Path(__file__)` untuk script, `Path.cwd()` untuk notebook). Jalankan dari dalam folder project atau repo.

## Catatan / Keterbatasan

- **Jumlah kolom clean = 34.** Dokumen kini otomatis memakai angka dari dataset (kolom helper `gross` tidak dihitung sebagai kolom sumber).
- **Metrik platform memakai mean ROAS/CPA per campaign**, sedangkan blended 4,88x bersifat weighted. Keduanya sudah diberi label di laporan; jangan dicampur (contoh Google 4,11x vs 3,47x weighted).
- **Gap platform kini ditulis sebagai 5,43 poin (rasio 2,32x)**, bukan "5,43x lebih tinggi".
- **Proyeksi R1 kini dihitung dari data**: 20pp spend × selisih ROAS sel TikTok Search (10,52x) − Google Display (3,68x) → **+$15,2 juta**, blended ROAS **6,25x**. Ini skenario, bukan hasil eksperimen.
- **`EDA_Notebook.ipynb` belum dieksekusi** (0 output), jadi notebook tidak bisa dijadikan bukti reproduksi.
- **`src/README.md` sudah mencantumkan seluruh 9 script**, termasuk `generate_final_report.py` dan `generate_portfolio.py`.
- **Dataset publik Kaggle (CC0)** — angka merepresentasikan snapshot 2024, bukan data live atau benchmark industri.
- **Gross loss -$416.602** adalah total kerugian campaign unprofitable, bukan net profit keseluruhan. Revenue total masih jauh di atas spend.
