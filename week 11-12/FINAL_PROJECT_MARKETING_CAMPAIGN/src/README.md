# Marketing Campaign Performance - Project Scripts

## Nama Projek
Marketing Campaign Performance & Budget Efficiency Analysis

## Fungsi Tiap Script

| File | Fungsi |
|------|--------|
| `01_clean.py` | Data preparation: downloads raw dataset from Kaggle, validates integrity, cleans outliers, outputs `Marketing_Campaign_Clean.csv` and `Data_Cleaning_Log.xlsx` |
| `02_charter.py` | Membuat Project Charter PDF (10 komponen) sebagai dokumentasi awal proyek |
| `03_eda.py` | Exploratory Data Analysis: menghasilkan 12 figure PNG, `eda_findings.json`, dan `EDA_Report.pdf` |
| `04_root_cause.py` | Root Cause Analysis: menghasilkan 7 figure PNG, `root_cause_findings.json`, dan `Root_Cause_Analysis.pdf` |
| `05_dashboard.py` | Membuat dashboard interaktif: `Final_Dashboard.xlsx` dengan 8 sheet (KPI Summary, Sales Trend, Product Performance, Customer Performance, Profitability, Key Insights, Recommendations, Data Source) |
| `06_root_cause_pdf.py` | Generator PDF untuk Root Cause Analysis (alternatif) |
| `generate_final_report.py` | Membuat `07_Report/Final_Analysis_Report.pdf` (13 sections) dari JSON hasil EDA & root cause |
| `generate_portfolio.py` | Membuat `09_Portfolio/Portfolio_Project.pdf` (10 sections) dari JSON hasil analisis |
| `download_data.py` | Downloader dataset Kaggle: `nudratabbas/global-ads-performance-google-meta-tiktok` |

## Urutan Eksekusi

```
download_data.py -> 01_clean.py -> 03_eda.py -> 04_root_cause.py -> 05_dashboard.py
                -> generate_final_report.py -> generate_portfolio.py
                               |---> 02_charter.py (opsional, sekali)
                               |---> 06_root_cause_pdf.py (opsional)
```

## Dependensi

- **pandas**, **numpy**: manipulasi & agregasi data
- **matplotlib**, **seaborn**: visualisasi
- **openpyxl**: baca/tulis Excel (Dashboard, Recommendation Matrix)
- **reportlab**, **pillow**: pembuatan PDF
- **kaggle**: API download dataset

Semua dependency juga tercantum di `requirements.txt` di root repo.

## Cara Run

```bash
# Install dependencies (dari root repo)
pip install -r requirements.txt

# Jalankan urutan dari folder FINAL_PROJECT_MARKETING_CAMPAIGN
python src/download_data.py
python src/01_clean.py
python src/03_eda.py
python src/04_root_cause.py
python src/05_dashboard.py
python src/generate_final_report.py
python src/generate_portfolio.py
```

## Output Utama

- `02_Data/Clean_Dataset/Marketing_Campaign_Clean.csv`
- `04_Analysis/eda_findings.json` + figures/
- `05_Business_Analysis/root_cause_findings.json` + figures/
- `06_Dashboard/Final_Dashboard.xlsx`
- `07_Report/Final_Analysis_Report.pdf`
- `09_Portfolio/Portfolio_Project.pdf`