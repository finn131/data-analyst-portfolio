"""Download dataset Marketing Campaign Performance (ads) dari Kaggle.

Sumber : https://www.kaggle.com/datasets/nudratabbas/global-ads-performance-google-meta-tiktok
Lisensi: CC0: Public Domain
Isi    : 1 file CSV, 1.800 baris x 14 kolom, periode 2024-01-01 s/d 2024-12-30
"""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

DATASET = "nudratabbas/global-ads-performance-google-meta-tiktok"
URL = f"https://www.kaggle.com/api/v1/datasets/download/{DATASET}"
MEMBER = "global_ads_performance_dataset.csv"
RAW = Path(__file__).resolve().parent.parent / "02_Data" / "Raw_Dataset"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL) as resp:
        blob = io.BytesIO(resp.read())

    with zipfile.ZipFile(blob) as zf:
        assert MEMBER in zf.namelist(), f"file {MEMBER} tidak ada di arsip: {zf.namelist()}"
        (RAW / MEMBER).write_bytes(zf.read(MEMBER))

    df = pd.read_csv(RAW / MEMBER)
    print(f"  tersimpan 02_Data/Raw_Dataset/{MEMBER}")
    print(f"  {len(df):,} baris x {len(df.columns)} kolom")
    print(f"  periode {df.date.min()} s/d {df.date.max()}")


if __name__ == "__main__":
    main()
