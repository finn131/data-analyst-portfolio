# Week 8-9 — Problem Solving & Business Recommendation

> Dari pertanyaan bisnis yang terstruktur sampai business case: merumuskan masalah, memetakan akar penyebab, menilai lima alternatif solusi, dan memilih prioritas.

[← README utama](<../README.md>) · [← Week sebelumnya](<../week 6-7/README.md>) · [Week berikutnya →](<../week 10/README.md>)

## Ringkasan

Week 8 mengubah temuan EDA menjadi **pertanyaan bisnis yang bisa dijawab**. Ada 4 business question dengan 16 sub-question, 8 KPI beserta baseline, problem tree, dan root cause analysis. Week 9 membawa hasilnya ke level keputusan: lima alternatif solusi (S1–S5) dinilai dengan skoring, disimulasikan dampaknya, lalu disusun jadi roadmap dan business case.

Fokusnya bukan lagi "apa yang terjadi", tapi **"apa yang harus dilakukan"** — lengkap dengan alasan, prioritas, dan ekspektasi dampak.

## Tujuan

- Menerjemahkan temuan data menjadi pertanyaan bisnis yang spesifik dan terukur.
- Menetapkan KPI, baseline, dan mapping dari pertanyaan ke metrik.
- Memetakan masalah secara struktural lewat problem tree dan root cause analysis.
- Menyusun beberapa alternatif solusi, bukan langsung lompat ke satu jawaban.
- Menilai alternatif dengan kriteria yang eksplisit dan simulasi dampak.
- Menyusun rekomendasi, roadmap, dan business case yang bisa dipertahankan saat interview.

## Dataset

| Atribut | Detail |
|---------|--------|
| File yang dirujuk | `data/cleaned_breach_data.csv` (root repo) |
| Jumlah insiden | 777 |
| Total akun | 13,52 miliar |
| Status | **Tersedia di repo** |

Dataset yang sama dengan Week 6-7. `Analysis Notebook.ipynb` otomatis mencari file ini di root repo, jadi analisis bisa dijalankan ulang dari folder `week 8` atau dari root.

## Struktur Folder

```text
week 8-9/
├── README.md
└── problem-solving/
    ├── week 8/
    │   ├── Business Problem Statement.pdf
    │   ├── Business Question.xlsx
    │   ├── KPI Definition.xlsx
    │   ├── Problem Tree.pdf
    │   ├── Root Cause Analysis.pdf
    │   └── Analysis Notebook.ipynb
    └── week 9/
        ├── Solution Analysis.xlsx
        ├── Recommendation Report.pdf
        ├── Final Business Case.pdf
        ├── Business Case Interview - Panduan Jawaban.pdf
        └── Final Presentation week 9.pptx
```

## Deliverables

### Week 8 — Problem Framing

| File | Isi |
|------|-----|
| `Business Problem Statement.pdf` | Rumusan masalah dan konteks bisnis |
| `Business Question.xlsx` | 4 business question, 16 sub-question |
| `KPI Definition.xlsx` | 8 KPI + baseline + mapping pertanyaan ke metrik |
| `Problem Tree.pdf` | Pohon masalah: gejala → penyebab → dampak |
| `Root Cause Analysis.pdf` | Analisis akar penyebab |
| `Analysis Notebook.ipynb` | Analisis pendukung |

### Week 9 — Solution & Business Case

| File | Isi |
|------|-----|
| `Solution Analysis.xlsx` | 5 alternatif (S1–S5), skoring, simulasi dampak, roadmap |
| `Recommendation Report.pdf` | Rekomendasi dan prioritas |
| `Final Business Case.pdf` | Business case lengkap |
| `Business Case Interview - Panduan Jawaban.pdf` | Panduan menjawab pertanyaan interview |
| `Final Presentation week 9.pptx` | Deck presentasi akhir |

## Hasil / Insight Kunci

| Temuan | Angka |
|--------|-------|
| Total akun terdampak | 13,52 miliar |
| Kontribusi 10 insiden terbesar | 41,0% dari total akun |
| Insiden yang membocorkan kredensial (email + password) | 74,6% |
| Akun dari 40 insiden tidak terverifikasi | 22,2% akun (5,2% insiden) |
| Akun dari spam list | 10,9% |
| Insiden pada 2018–2024 | 54,6% |
| Akun pada 2018–2024 | 57,8% |

**Arah solusi:**

- **S1 — risk scoring berlapis** menjadi prioritas utama. Pendekatan ini memungkinkan prioritas ditentukan secara berlapis, bukan hanya berdasarkan volume.
- Efektivitas S1 diuji lewat simulasi: **top-10 prioritas naik dari 6/10 valid menjadi 10/10**.
- Set prioritas yang dihasilkan mencakup **35,7% akun** dari **547 insiden** — cukup luas untuk relevan, cukup sempit untuk bisa dieksekusi.

**Tiga rekomendasi strategis:**

| Kode | Rekomendasi | Fokus |
|------|-------------|-------|
| R1 | Risk scoring berlapis | Menentukan prioritas insiden dan akun |
| R2 | Proteksi kredensial / MFA | Mengurangi dampak kebocoran email + password |
| R3 | Validasi & pelabelan agregator | Memisahkan breach nyata dari spam/combo list |

## Tools

| Kebutuhan | Tools |
|-----------|-------|
| Analisis & skoring | Excel, Python/pandas |
| Dokumen | Microsoft Word / PDF |
| Presentasi | Microsoft PowerPoint |
| Notebook | Jupyter |

## Cara Menjalankan

Week 8:

1. Baca `Business Problem Statement.pdf` untuk konteks.
2. Buka `Business Question.xlsx` dan `KPI Definition.xlsx` untuk melihat kerangka pertanyaan dan metrik.
3. Jalankan `Analysis Notebook.ipynb`; notebook otomatis menemukan `data/cleaned_breach_data.csv` di root repo.

Week 9 tidak punya code. Cukup buka `Solution Analysis.xlsx` untuk melihat skoring dan simulasi, lalu baca `Final Business Case.pdf`.

## Catatan / Keterbatasan

- **`Analysis Notebook.ipynb` bergantung pada `data/cleaned_breach_data.csv` di root repo**; jangan dipindah tanpa memperbarui path di notebook.
- **Week 9 tidak punya code/notebook** — seluruh analisis solusi ada di dokumen dan spreadsheet. Skoring serta simulasi dampak tidak bisa direproduksi secara otomatis.
- **Angka 35,7% akun** adalah cakupan set prioritas, bukan klaim bahwa 35,7% akun berhasil dilindungi. Ini adalah ukuran seberapa besar populasi yang tercakup oleh 547 insiden prioritas.
- **Simulasi dampak bersifat asumsi**, bukan hasil eksperimen. Sensitivitasnya bergantung pada bobot skoring yang dipilih.
- **Tidak ada data biaya implementasi**, sehingga business case belum menghitung ROI atau payback period secara finansial.
- Definisi "mega-breach" di week ini mengikuti konteks analisis prioritas, bukan definisi 129 outlier IQR di Week 7 atau 27 insiden >100 juta di Week 10.
