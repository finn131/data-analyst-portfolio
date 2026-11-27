# Week 10 — Reporting & Data Storytelling

> "Jarang, Tapi Raksasa" — cerita tentang breach yang jumlah kasusnya menurun, tetapi ukurannya justru makin masif.

[← README utama](<../README.md>) · [← Week sebelumnya](<../week 8-9/README.md>) · [Week berikutnya →](<../week 11-12/README.md>)

## Ringkasan

Week ini mengubah analisis menjadi **cerita yang bisa dipahami pengambil keputusan**. Fokusnya bukan menambah analisis baru, melainkan memilih temuan yang paling penting, menyusunnya dalam alur yang logis, dan menyampaikannya lewat visual, dashboard, dan presentasi.

Tema yang diangkat: **"Jarang, Tapi Raksasa" — Pola Kebocoran Data Global 2011–2024**. Analisis mencakup 761 breach organisasi nyata (2007–2024) ditambah 16 spam/combo list, total 777 record dan 13,5 miliar record terdampak. Fokus tren dipersempit ke 2011–2024: **751 breach organisasi dan sekitar 11,67 miliar record**. Angka **12,05 miliar** adalah total record 761 breach organisasi sepanjang 2007–2024, bukan subset 2011–2024.

Narasi besarnya: jumlah insiden menurun, tetapi rata-rata ukuran breach naik. Artinya, risiko tidak hilang — hanya terkonsentrasi pada insiden yang lebih sedikit tapi jauh lebih besar.

## Tujuan

- Menyusun narasi data dengan struktur Situation → Complication → Resolution.
- Memilih visualisasi yang mendukung pesan, bukan sekadar mempercantik slide.
- Membangun dashboard yang bisa dipakai untuk eksplorasi mandiri.
- Menulis script presentasi dengan durasi dan alur yang terkontrol.
- Menyampaikan rekomendasi yang spesifik dan bisa dieksekusi.

## Dataset

| Atribut | Detail |
|---------|--------|
| Total record | 777 |
| Breach organisasi | 761 (2007–2024) |
| Spam / combo list | 16 |
| Total record terdampak | 13,5 miliar |
| Record organisasi (761 breach) | 12,05 miliar (2007–2024) |
| Fokus analisis tren | 2011–2024 (751 breach) |
| Record dalam fokus | 11,67 miliar |
| Sumber | `cleaned_breach_data.csv` (tidak disertakan) |

## Struktur Folder

```text
week 10/
├── README.md
└── Data-storytelling/
    ├── 01_Analysis_Report.pdf
    ├── 02_Visualization_Analysis.pdf
    ├── 03_Data_Storytelling_Script.docx
    ├── 04_Dashboard.xlsx
    ├── 05_Final_Presentation.pptx
    └── 06_Final_Data_Story.pdf
```

## Deliverables

| File | Isi |
|------|-----|
| `01_Analysis_Report.pdf` | Analisis lengkap dan metodologi |
| `02_Visualization_Analysis.pdf` | 5 visualisasi dengan alur chart → finding → insight → business impact |
| `03_Data_Storytelling_Script.docx` | Script presentasi 15–20 menit + Q&A 5 menit |
| `04_Dashboard.xlsx` | Sheet Dashboard/Data/ChartData, 761 baris data |
| `05_Final_Presentation.pptx` | 13 slide presentasi |
| `06_Final_Data_Story.pdf` | Narasi final: SITUATION → COMPLICATION → RESOLUTION |

## Hasil / Insight Kunci

| Temuan | Angka |
|--------|-------|
| Insiden 2016 | 97 kasus |
| Insiden 2024 | 22 kasus |
| Rata-rata breach 2024 | 22,6 juta record per kasus |
| Mega-breach (>100 juta record) | 27 kasus (3,5%) |
| Kontribusi mega-breach | 63% dari 12,05 miliar record organisasi (2007–2024) |
| Email dalam kasus | 99,2% |
| Password dalam kasus | 76,9% |
| Breach sensitif 2010–2019 | 8% |
| Breach sensitif 2020–2024 | 14% |
| Record dari 16 spam list | 1,47 miliar |

**Tiga hal yang membuat cerita ini kuat:**

1. **Jumlah kasus turun, ukuran naik.** Dari 97 insiden (2016) menjadi 22 insiden (2024), tetapi rata-rata breach 2024 mencapai 22,6 juta record. Menurunnya frekuensi bukan berarti membaik.
2. **Risiko terkonsentrasi.** Hanya 27 mega-breach (3,5% kasus), tapi menyumbang 63% dari total record. Ini alasan kenapa prioritas tidak boleh hanya berdasarkan jumlah insiden.
3. **Sensitivitas meningkat.** Porsi breach sensitif naik dari 8% ke 14% antar dekade, sementara email dan password tetap menjadi data yang paling sering bocor.

**Rekomendasi:**

| Kode | Rekomendasi |
|------|-------------|
| R1 | Wajibkan MFA/SSO dan modernisasi hashing password |
| R2 | Data minimization dan manajemen risiko vendor |
| R3 | Incident response 24/7 dan monitoring dark web |

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Analisis & dashboard | Excel |
| Dokumen | Microsoft Word / PDF |
| Presentasi | Microsoft PowerPoint |

## Cara Menjalankan

Tidak ada code/notebook di week ini. Untuk mereview:

1. Mulai dari `06_Final_Data_Story.pdf` untuk mendapat alur cerita lengkap.
2. Buka `02_Visualization_Analysis.pdf` untuk melihat reasoning di balik setiap chart.
3. Cek `04_Dashboard.xlsx` untuk eksplorasi data — sheet `Data` berisi 761 baris.
4. Baca `03_Data_Storytelling_Script.docx` untuk melihat struktur presentasi dan antisipasi Q&A.
5. `05_Final_Presentation.pptx` adalah versi slide dari cerita tersebut.

## Catatan / Keterbatasan

- **Tidak ada code/notebook** — seluruh analisis dan visual ada di dokumen, jadi tidak bisa direproduksi otomatis.
- **Source `cleaned_breach_data.csv` tidak disertakan**, meskipun angka di dokumen berasal dari sana.
- **Dashboard hanya memuat 761 baris** karena 16 spam/combo list dikecualikan. Ini konsisten dengan fokus analisis organisasi, tapi berbeda dari total 777 record.
- **Definisi mega-breach di sini adalah >100 juta record** (27 insiden). Ini berbeda dari Week 7 yang memakai 129 outlier IQR. Jangan membandingkan kedua angka tanpa menjelaskan definisinya.
- **Persentase 8% → 14%** membandingkan dua periode dekade (2010–2019 vs 2020–2024), bukan tren tahunan.
- **13,5 miliar adalah total record terdampak**, bukan jumlah korban unik.
- **12,05 miliar** adalah total record 761 breach organisasi sepanjang **2007–2024**; subset **2011–2024** sekitar **11,67 miliar** (751 breach). Jangan menyamakan 12,05 miliar dengan total 13,5 miliar (yang mencakup 16 spam list).
- **97 vs 101 insiden 2016** — Week 10 memakai 761 breach organisasi, sehingga 4 spam list tahun 2016 dikecualikan dan angkanya 97. Week 6-7 memakai seluruh 777 record, sehingga angkanya 101.
- **Koreksi sudah ditanam di artefak**: halaman "KOREKSI ANGKA — WEEK 10" ditambahkan di `01_Analysis_Report.pdf`, `02_Visualization_Analysis.pdf`, dan `06_Final_Data_Story.pdf`; script presentasi, dashboard XLSX, dan slide 5 juga sudah diperbarui.
