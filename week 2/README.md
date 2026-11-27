# Week 2 — Data Collection & Understanding

> Memilih tiga kandidat dataset, menilai kelayakannya, lalu membedah satu dataset utama sampai paham strukturnya sebelum menyentuh analisis.

[← README utama](<../README.md>) · Week sebelumnya: — · [Week berikutnya →](<../week 4/README.md>)

## Ringkasan

Tahap paling awal dari alur analisis: mencari data yang layak, membandingkan kandidat, dan memahami isi dataset terpilih. Tiga kandidat diambil dari Kaggle dengan topik berbeda — business, cyber crime, dan entertainment — lalu dinilai berdasarkan relevansi, ukuran, kualitas, dan potensi pertanyaan analisis.

Dataset yang akhirnya dipilih adalah **Cyber Breach Analysis** berbasis data Have I Been Pwned (HIBP): 777 insiden kebocoran data global dari 2007 sampai 2024, dengan total 13.517.282.665 akun terdampak. Alasan pemilihan: topiknya relevan untuk analisis risiko, strukturnya cukup kaya (tanggal, kategori data, status verifikasi), dan punya banyak sudut pandang analisis. Output week ini berupa dokumen, bukan kode — fokusnya memastikan dataset dipahami sebelum diolah.

## Tujuan

- Membandingkan minimal tiga kandidat dataset dari sisi relevansi bisnis, ukuran, dan kualitas data.
- Menilai masalah kualitas data pada kandidat terpilih (missing value, tipe data, format tidak konsisten).
- Menyusun data dictionary yang menjelaskan setiap kolom, tipe, dan artinya.
- Merumuskan pemahaman awal tentang pola dan potensi insight dari dataset.
- Mendokumentasikan keputusan pemilihan dataset secara eksplisit.

## Dataset

### Kandidat yang dievaluasi

| Dataset | Baris × Kolom | Topik | Peran |
|---------|---------------|-------|-------|
| Telco Customer Churn | 7.043 × 21 | Business (churn) | Kandidat |
| Cyber Breach Analysis | 777 × 18 (17 variabel + index) | Cyber crime | **Dipilih** |
| Most Streamed Spotify Songs 2025 | 730 × 10 | Entertainment | Kandidat |

### Dataset terpilih: Cyber Breach Analysis

| Atribut | Detail |
|---------|--------|
| File | `breached_services_info.csv` |
| Jumlah insiden | 777 baris |
| Rentang tanggal | 2007-07-12 – 2024-05-30 |
| Total akun terdampak | 13.517.282.665 |
| Kolom boolean / tanggal | 7 flag; 3 tanggal (masih string) |
| Missing value | 38 di kolom `Domain` (4,89%) |

Karakteristik data yang perlu ditangani di tahap berikutnya:

- **Tanggal masih string** — tiga kolom tanggal belum bertipe datetime.
- **`DataClasses` masih string mirip list** — perlu di-parse sebelum bisa dianalisis per kategori.
- **`Description` mengandung HTML** — perlu dibersihkan untuk analisis teks.
- **Domain tidak sepenuhnya bersih** — ada nilai kosong dan setidaknya satu domain uppercase (`OwnedCore.com`).

## Struktur Folder

```text
week 2/
├── README.md
└── Data collection/
    ├── Dataset Discovery.xlsx
    ├── Data Dictionary.xlsx
    ├── Data Understanding Report.pdf
    ├── Dataset Summary.pdf
    ├── Presentation.pptx
    └── Dataset/
        ├── Cyber Breach Analysis/
        │   ├── about_the_dataset.txt
        │   └── breached_services_info.csv
        ├── Telco Customer Churn/
        │   └── WA_Fn-UseC_-Telco-Customer-Churn.csv
        └── Most Streamed Spotify Songs 2025/
            └── most_streamed_spotify_2025.csv
```

## Deliverables

| File | Isi |
|------|-----|
| `Dataset Discovery.xlsx` | Perbandingan tiga kandidat dataset: sumber, ukuran, topik, dan alasan pemilihan |
| `Data Dictionary.xlsx` | Definisi 17 variabel, tipe data, dan catatan kualitas per kolom |
| `Data Understanding Report.pdf` | Profiling dataset terpilih: distribusi, missing value, dan temuan awal |
| `Dataset Summary.pdf` | Ringkasan eksekutif dataset untuk pembaca non-teknis |
| `Presentation.pptx` | Deck presentasi proses pemilihan dan pemahaman dataset |

## Hasil / Insight Kunci

**Kategori data yang paling sering bocor** (dari 777 insiden):

| Kategori | Jumlah insiden |
|----------|----------------|
| Email | 771 |
| Password | 587 |
| Username | 406 |
| Names | 379 |

- **Collection #1** adalah insiden terbesar: **772.904.991 akun**.
- **737 insiden terverifikasi** dan **61 ditandai sensitif**; **puncak insiden terjadi pada 2016** dengan 101 insiden.
- Email hampir selalu ada di setiap breach, sementara password muncul di sekitar tiga perempat insiden — kombinasi ini yang membuat kredensial jadi aset paling berisiko.
- Missing value terkonsentrasi hanya di kolom `Domain` (38 baris), jadi tidak ada masalah missing yang tersebar di banyak kolom.

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Eksplorasi & profiling | Microsoft Excel / Google Sheets |
| Dokumentasi | Microsoft Word, PDF |
| Presentasi | Microsoft PowerPoint |

## Cara Menjalankan

Tidak ada code atau notebook di week ini. Untuk mereview:

1. Buka `Data collection/Dataset Discovery.xlsx` untuk melihat perbandingan kandidat.
2. Baca `Data Understanding Report.pdf` untuk profiling lengkap.
3. Cek `Data Dictionary.xlsx` saat membaca dataset mentah.
4. Buka `breached_services_info.csv` di Excel atau pandas kalau ingin verifikasi angka.

Contoh verifikasi cepat dengan pandas:

```python
import pandas as pd

df = pd.read_csv("Data collection/Dataset/Cyber Breach Analysis/breached_services_info.csv")
print(df.shape)            # (777, 18)
print(df["Domain"].isna().sum())  # 38
```

## Catatan / Keterbatasan

- **Tidak ada code/notebook** — week ini murni dokumen analisis, jadi angka tidak bisa direproduksi otomatis.
- **`Dataset Discovery.xlsx` menulis 776 baris**, padahal dataset aktual berisi **777 baris**. Selisih satu baris ini tidak dijelaskan di dokumen.
- **Tanggal masih berupa teks**, sehingga perhitungan tren belum bisa dilakukan tanpa parsing.
- **`PwnCount` bukan jumlah korban unik** — satu akun bisa muncul di beberapa insiden, dan angka ini adalah total akun terdampak per breach.
- **Cakupan data bergantung pada pelaporan HIBP** — breach yang tidak dilaporkan atau tidak terdeteksi tidak masuk dataset, jadi angka ini adalah lower bound, bukan total kejadian nyata.
- Kolom `DataClasses` dan `Description` belum dinormalisasi; keduanya baru diolah di Week 5.
