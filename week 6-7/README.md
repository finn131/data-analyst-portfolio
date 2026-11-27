# Week 6-7 — Exploratory Data Analysis

> Dua minggu eksplorasi: Week 6 membedah distribusi dan hubungan antar variabel, Week 7 mencari tren, segmen, outlier, dan menerjemahkannya jadi rekomendasi bisnis.

[← README utama](<../README.md>) · [← Week sebelumnya](<../week 5/README.md>) · [Week berikutnya →](<../week 8-9/README.md>)

## Ringkasan

Week 6 dan Week 7 adalah satu rangkaian EDA. Week 6 bersifat **deskriptif** — memahami bentuk data satu variabel, hubungan dua variabel, dan korelasi. Week 7 bersifat **interpretatif** — mencari pola waktu, membandingkan segmen, mengidentifikasi outlier, lalu menyusun insight dan rekomendasi. Analisis memakai dataset breach yang sudah dibersihkan di Week 5: 777 insiden, rentang 2007–2024, total 13,52 miliar akun. Fokusnya menjawab pertanyaan seperti: kapan breach memuncak, kategori data apa yang paling sering bocor, dan seberapa besar skew distribusi ukuran breach.

## Tujuan

- Menghitung statistik deskriptif dan memahami distribusi setiap variabel.
- Menganalisis hubungan antar variabel kategorikal dan numerik, termasuk korelasi.
- Mengidentifikasi tren insiden dan akun terdampak per tahun.
- Membandingkan segmen berdasarkan platform, kategori data, dan status verifikasi.
- Mendeteksi outlier IQR, menilai dampaknya, lalu menyusun insight dan rekomendasi bisnis.

## Dataset

| Atribut | Detail |
|---------|--------|
| File yang dirujuk | `data/cleaned_breach_data.csv` (root repo) |
| Jumlah insiden | 777 |
| Periode | 2007–2024 |
| Total akun | 13,52 miliar |
| Status | **Tersedia di repo** |

File ini memuat 17 kolom dengan nama PascalCase (`BreachDate`, `PwnCount`, `Domain`, `DataClasses`, flag `Is*`) sesuai yang dipakai notebook. Modul `scripts/cleaning.py` di root menyediakan `PROCESSED_DATA_PATH` sehingga notebook bisa dijalankan dari folder Week 6 atau Week 7.

## Struktur Folder

```text
week 6-7/
├── README.md
└── EDA/
    ├── Week 6/
    │   ├── Notebook.ipynb
    │   ├── Univariate Report.pdf
    │   ├── Bivariate Report.pdf
    │   ├── Correlation Analysis.pdf
    │   ├── Statistical Summary.xlsx
    │   └── Presentation.pptx
    └── Week 7/
        ├── Notebook.ipynb
        ├── Trend Analysis.pdf
        ├── Segment Analysis.pdf
        ├── Outlier Analysis.pdf
        ├── Insight Report.pdf
        ├── Business Recommendation.pdf
        ├── Dashboard.xlsx
        └── Final Presentation.pptx
```

## Deliverables

### Week 6 — Univariate, Bivariate, Correlation

| File | Isi |
|------|-----|
| 3 PDF report | `Univariate Report.pdf` (distribusi), `Bivariate Report.pdf` (hubungan dua variabel), `Correlation Analysis.pdf` (korelasi) |
| `Statistical Summary.xlsx` | Tabel ringkasan statistik |
| `Notebook.ipynb` | Proses analisis lengkap |
| `Presentation.pptx` | Deck presentasi Week 6 |

### Week 7 — Trend, Segment, Outlier, Rekomendasi

| File | Isi |
|------|-----|
| 3 PDF report | `Trend Analysis.pdf` (tren tahunan), `Segment Analysis.pdf` (perbandingan segmen), `Outlier Analysis.pdf` (outlier IQR) |
| `Insight Report.pdf` | Sintesis temuan |
| `Business Recommendation.pdf` | Rekomendasi berbasis data |
| `Dashboard.xlsx` | Dashboard ringkasan |
| `Notebook.ipynb` | Proses analisis lengkap |
| `Final Presentation.pptx` | Deck presentasi akhir |

## Hasil / Insight Kunci

| Temuan | Angka |
|--------|-------|
| Puncak insiden | 2016 — 101 insiden |
| Insiden terverifikasi | 94,9% |
| Domain unik (tanpa `Unknown`) | 720 |
| Outlier IQR | 129 insiden |
| Insiden membocorkan email | 771 |
| Insiden membocorkan password | 587 |
| Median akun per breach | 1,14 juta |
| Mean akun per breach | 17,4 juta |
| Total akun | 13,52 miliar |
| TLD paling dominan | `.com` — 490 insiden |

**Cara membaca temuan ini:**

- **Distribusi sangat skewed.** Mean 17,4 juta jauh di atas median 1,14 juta — sebagian kecil breach raksasa menarik rata-rata ke atas, jadi median lebih representatif. **129 outlier IQR** bukan data error: outlier di sini adalah breach berukuran ekstrem yang justru menjadi inti masalah.
- **2016 adalah tahun puncak** dari sisi jumlah insiden, tetapi bukan otomatis puncak dari sisi jumlah akun. Dua metrik ini perlu dibedakan.
- **Email dan password mendominasi** kategori data, sehingga risiko utama dataset ini adalah penyalahgunaan kredensial.
- **`.com` mendominasi TLD** (490 dari 777 insiden), wajar karena mayoritas layanan global memakai domain tersebut.

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Manipulasi data | pandas, numpy |
| Visualisasi | matplotlib |
| Notebook | Jupyter |
| Tabulasi & dashboard | Excel |
| Presentasi | PowerPoint |

## Cara Menjalankan

Notebook Week 6 dan Week 7 mengimpor `scripts.cleaning` dari root repo dan membaca `data/cleaned_breach_data.csv`. Keduanya sudah tersedia.

Jalankan Jupyter dari folder `week 6-7/EDA/Week 6` atau `week 6-7/EDA/Week 7`. Notebook otomatis naik sampai ke root repo untuk menemukan `scripts/` dan `data/`.

```text
data analyst/
├── data/cleaned_breach_data.csv
└── scripts/cleaning.py
```

Output analisis juga masih tersimpan di notebook dan PDF, jadi review tetap bisa dilakukan tanpa re-run.

## Catatan / Keterbatasan

- **Dataset pendukung dan modul `scripts.cleaning` ada di root repo**; jangan dipindah tanpa memperbarui path di notebook.
- **Definisi "mega-breach" berbeda antar week.** Di Week 7, mega-breach = **129 outlier IQR**. Di Week 10, mega-breach = **27 insiden dengan >100 juta record**. Keduanya sah untuk tujuannya masing-masing, tapi jangan dibandingkan langsung tanpa label.
- **Analisis korelasi tidak menyiratkan kausalitas** — hubungan antar variabel di dataset ini sebagian besar dipengaruhi ukuran breach.
- **Domain `Unknown`** (hasil imputasi Week 5) dikecualikan dari hitungan 720 domain unik, dan **`PwnCount` bukan korban unik** — jadi 13,52 miliar bukan jumlah individu.
