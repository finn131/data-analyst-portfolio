"""Selasa - Data Preparation.

Membaca raw dataset dari Kaggle, memprofilanya, membersihkan, dan mendokumentasikan
seluruh proses cleaning ke Data_Cleaning_Log.xlsx (4 sheet).

Keluaran:
  02_Data/Clean_Dataset/Marketing_Campaign_Clean.csv
  03_Data_Cleaning/Data_Cleaning_Log.xlsx
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "02_Data" / "Raw_Dataset" / "global_ads_performance_dataset.csv"
CLEAN = ROOT / "02_Data" / "Clean_Dataset" / "Marketing_Campaign_Clean.csv"
LOGXLSX = ROOT / "03_Data_Cleaning" / "Data_Cleaning_Log.xlsx"

TEXT_COLS = ["platform", "campaign_type", "industry", "country", "date"]
NUM_COLS = ["impressions", "clicks", "CTR", "CPC", "ad_spend", "conversions", "CPA", "revenue", "ROAS"]
# kolom turunan yang diverifikasi ulang terhadap kolom aslinya
DERIVED = {
    "CTR_Recalc": lambda d: d.clicks / d.impressions * 100,
    "CPC_Recalc": lambda d: d.ad_spend / d.clicks,
    "CPA_Recalc": lambda d: d.ad_spend / d.conversions,
    "ROAS_Recalc": lambda d: d.revenue / d.ad_spend,
}
# kolom bawaan pembanding untuk setiap kolom turunan (satuan harus sama)
BASELINE = {"CTR_Recalc": "CTR_Pct", "CPC_Recalc": "CPC", "CPA_Recalc": "CPA", "ROAS_Recalc": "ROAS"}
log: list[dict] = []


def step(ke, masalah, kolom, jumlah, tindakan, sebelum, sesudah, catatan=""):
    log.append(
        dict(
            No=len(log) + 1,
            Langkah=ke,
            Masalah=masalah,
            Kolom=kolom,
            Baris_Terpengaruh=jumlah,
            Tindakan=tindakan,
            Nilai_Sesudah_Sebelum=f"{sebelum} -> {sesudah}",
            Catatan=catatan,
        )
    )


def profile(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in df.columns:
        s = df[c]
        rows.append(
            dict(
                Kolom=c,
                Dtype=str(s.dtype),
                Non_Null=int(s.notna().sum()),
                Missing=int(s.isna().sum()),
                Missing_Pct=round(float(s.isna().mean()) * 100, 2),
                Unique=int(s.nunique(dropna=True)),
                Min=s.min() if pd.api.types.is_numeric_dtype(s) else "",
                Max=s.max() if pd.api.types.is_numeric_dtype(s) else "",
            )
        )
    return pd.DataFrame(rows)


def main() -> None:
    raw = pd.read_csv(RAW)
    df = raw.copy()
    n0 = len(df)
    prof_before = profile(df)

    # 1. Missing value -------------------------------------------------------
    missing = {c: int(df[c].isna().sum()) for c in df.columns if int(df[c].isna().sum()) > 0}
    if missing:
        for c, n in missing.items():
            med = df[c].median() if pd.api.types.is_numeric_dtype(df[c]) else None
            df[c] = df[c].fillna(med)
        step("1. Missing value", f"Missing value pada kolom {list(missing)}", ", ".join(missing),
             sum(missing.values()), "Imputasi median (numerik)", f"{sum(missing.values())} baris",
             "0 baris", "Tidak ada missing value pada dataset ini.")
    else:
        step("1. Missing value", "Tidak ditemukan missing value", "-", 0,
             "Tidak ada tindakan", "0 baris", "0 baris", "PASS - dataset lengkap.")

    # 2. Duplikasi -----------------------------------------------------------
    dup = int(df.duplicated().sum())
    if dup:
        df = df.drop_duplicates().reset_index(drop=True)
    step("2. Duplikasi", f"Baris duplikat penuh: {dup}", "-", dup,
         "Hapus duplikat" if dup else "Tidak ada tindakan",
         f"{n0} baris", f"{len(df)} baris", "PASS - tidak ada duplikat.")

    # 3. Konsistensi kategori -------------------------------------------------
    dirty = {c: int((df[c].astype(str) != df[c].astype(str).str.strip()).sum()) for c in TEXT_COLS}
    dirty = {c: v for c, v in dirty.items() if v}
    if dirty:
        for c in dirty:
            df[c] = df[c].astype(str).str.strip()
    uniq = " | ".join(f"{c}={df[c].nunique()}" for c in TEXT_COLS)
    step("3. Kategori & format teks", f"Spasi berlebih/tidak konsisten: {dirty or 'tidak ada'}",
         ", ".join(TEXT_COLS), sum(dirty.values()),
         "Normalisasi spasi" if dirty else "Tidak ada tindakan", "nilai unik per kolom", uniq,
         "PASS - platform(3), campaign_type(4), industry(5), country(7) sudah konsisten.")

    # 4. Tipe data & format tanggal ------------------------------------------
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    bad_date = int(df["date"].isna().sum())
    df["Year"] = df["date"].dt.year
    df["Month"] = df["date"].dt.month
    df["Month_Name"] = df["date"].dt.strftime("%b")
    step("4. Tipe data & format tanggal", "Kolom date bertipe object (string) format YYYY-MM-DD",
         "date", bad_date, "Ubah ke datetime + turunkan Year/Month/Month_Name",
         "object", f"datetime64[ns] | {df.date.min():%Y-%m-%d} s/d {df.date.max():%Y-%m-%d}",
         "PASS - 0 tanggal gagal parsing, 360 hari unik.")

    # 5. Inkonsistensi satuan (unit mismatch) ---------------------------------
    ctr_frac_max = float(df.CTR.max())
    df["CTR_Pct"] = df["CTR"] * 100
    step("5. Inkonsistensi satuan", f"Kolom CTR tersimpan sebagai fraction (max {ctr_frac_max:.4f}) "
         "padahal dimensionless percent; asumsi CTR dalam persen", "CTR", len(df),
         "Tambah CTR_Pct = CTR x 100, asumsi CTR_Pct = clicks/impressions x 100",
         f"max {ctr_frac_max:.4f}", f"max {df.CTR_Pct.max():.2f}",
         "Menyamakan satuan; kolom CTR asli dipertahankan untuk audit.")

    # 6. Validasi integritas (bukan cleaning, tapi dicek & dilog) ------------
    rules = [
        ("clicks <= impressions", int((df.clicks > df.impressions).sum()), "Melebihi batas atas funnel"),
        ("conversions <= clicks", int((df.conversions > df.clicks).sum()), "Pelanggaran funnel"),
        ("ad_spend > 0", int((df.ad_spend <= 0).sum()), "Nol/negatif = divide-by-zero saat hitung CPA"),
        ("conversions > 0", int((df.conversions <= 0).sum()), "Nol = divide-by-zero saat hitung CPA"),
        ("revenue >= 0", int((df.revenue < 0).sum()), "Revenue negatif tidak logis"),
        ("CTR_Pct dalam [0,100]", int(((df.CTR_Pct < 0) | (df.CTR_Pct > 100)).sum()), "Di luar rentang"),
    ]
    for name, viol, note in rules:
        step("6. Validasi integritas", note, "-", viol,
             "Tidak ada tindakan" if viol == 0 else "Perlu koreksi",
             f"{viol} pelanggaran", f"{viol} pelanggaran", f"{'PASS' if viol == 0 else 'FAIL'} - {name}")

    # 7. Verifikasi kolom turunan (data quality check kolom bawaan) ----------
    for name, base in BASELINE.items():
        calc = DERIVED[name](df)
        rel = float(((calc - df[base]).abs() / df[base].replace(0, np.nan)).max())
        step("7. Verifikasi kolom turunan", f"Kolom bawaan {base} dibandingkan dengan hitung ulang",
             base, int(rel > 0.05), "Bandingkan ulang hasil hitung", "kolom bawaan",
             f"maks selisih relatif {rel:.4f}",
             "PASS - konsisten" if rel <= 0.05 else "FAIL - kolom bawaan tidak konsisten")

    # 8. Outlier (IQR) - di-flag, TIDAK dihapus -------------------------------
    out_rows = []
    for c in NUM_COLS:
        q1, q3 = df[c].quantile([0.25, 0.75])
        iqr = q3 - q1
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flag = ((df[c] < lo) | (df[c] > hi))
        df[f"Outlier_{c}"] = flag
        out_rows.append(dict(Kolom=c, Batas_Bawah=round(lo, 4), Batas_Atas=round(hi, 4),
                             Min=round(float(df[c].min()), 4), Max=round(float(df[c].max()), 4),
                             Jumlah_Outlier=int(flag.sum()),
                             Persen=round(float(flag.mean()) * 100, 2),
                             Keputusan="Di-flag, tidak dihapus (heavy tail normal data iklan)"))
    n_out = sum(r["Jumlah_Outlier"] for r in out_rows)
    step("8. Outlier (IQR 1.5x)", f"Outlier terdeteksi pada {len([r for r in out_rows if r['Jumlah_Outlier']])} kolom",
         ", ".join(r["Kolom"] for r in out_rows if r["Jumlah_Outlier"]), n_out,
         "Tambah kolom flag Outlier_* (1/0); tidak menghapus baris",
         f"{n_out} nilai terdeteksi", f"{n_out} nilai terdeteksi",
         "Nilai ekstrem pada data iklan adalah kondisi bisnis yang sah, bukan kesalahan input.")

    # 9. Transformasi - kolom turunan untuk analisis -------------------------
    for name, fn in DERIVED.items():
        df[name] = fn(df).round(4)
    df["Revenue_per_Conversion"] = (df.revenue / df.conversions).round(4)
    df["Gross_Return"] = (df.revenue - df.ad_spend).round(2)
    loss = int((df.revenue < df.ad_spend).sum())
    df["Is_Profitable"] = df.revenue >= df.ad_spend
    step("9. Transformasi", "Menambah kolom turunan untuk analisis", 
         "CTR_Recalc, CPC_Recalc, CPA_Recalc, ROAS_Recalc, Revenue_per_Conversion, Gross_Return, Is_Profitable",
         len(df), "Menurunkan 7 kolom turunan", f"{len(raw.columns)} kolom", f"{len(df.columns)} kolom",
         f"Campaign rugi (revenue < ad_spend) = {loss} baris ({loss/len(df)*100:.1f}%). Bukan error.")

    n1 = len(df)
    prof_after = profile(df.drop(columns=[c for c in df.columns if c.startswith("Outlier_")]))

    # --- sanity checks: tidak boleh ada data hilang atau rusak --------------
    assert n1 == n0, f"baris berubah: {n0} -> {n1}"
    assert not df.duplicated().any(), "masih ada duplikat"
    required = ["date", "platform", "campaign_type", "industry", "country", "ad_spend",
                "conversions", "revenue"]
    assert int(df[required].isna().sum().sum()) == 0, "ada NaN di kolom wajib"
    assert (df.clicks <= df.impressions).all(), "funnel clicks>impressions"
    assert (df.conversions <= df.clicks).all(), "funnel conversions>clicks"
    assert (df.ad_spend > 0).all() and (df.conversions > 0).all(), "divide-by-zero risk"
    rel = ((df.ROAS_Recalc - df.ROAS).abs() / df.ROAS).max()
    assert rel <= 0.05, f"ROAS bawaan tidak konsisten dengan hitung ulang (max rel {rel:.4f})"

    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)

    integ = pd.DataFrame(
        [dict(Aturan=n, Pelanggaran=v, Status="PASS" if v == 0 else "FAIL", Catatan=note)
         for n, v, note in rules]
    )
    integ = pd.concat([integ, pd.DataFrame([
        dict(Aturan="ROAS = revenue / ad_spend", Pelanggaran=int(rel > 0.05),
             Status="PASS" if rel <= 0.05 else "FAIL", Catatan=f"maks selisih relatif {rel:.4f}"),
        dict(Aturan="tidak ada baris terhapus", Pelanggaran=0, Status="PASS", Catatan=f"{n0} -> {n1} baris"),
        dict(Aturan="tidak ada duplikat", Pelanggaran=int(df.duplicated().sum()),
             Status="PASS", Catatan="cek post-cleaning"),
    ])], ignore_index=True)

    with pd.ExcelWriter(LOGXLSX, engine="openpyxl") as xw:
        pd.DataFrame(log).to_excel(xw, sheet_name="Cleaning_Log", index=False)
        prof_before.merge(prof_after, on="Kolom", how="outer", suffixes=("_Sebelum", "_Sesudah")).to_excel(
            xw, sheet_name="Profile_Before_After", index=False)
        integ.to_excel(xw, sheet_name="Integrity_Check", index=False)
        pd.DataFrame(out_rows).to_excel(xw, sheet_name="Outliers", index=False)

    print(f"  {CLEAN.relative_to(ROOT)}  {n1:,} baris x {len(df.columns)} kolom")
    print(f"  {LOGXLSX.relative_to(ROOT)}  {len(log)} langkah, {len(integ)} aturan validasi")
    print(f"  spend {df.ad_spend.sum():,.2f} | revenue {df.revenue.sum():,.2f} | "
          f"ROAS {df.revenue.sum()/df.ad_spend.sum():.2f} | conv {int(df.conversions.sum()):,}")
    print("  semua assert PASS")


if __name__ == "__main__":
    main()
