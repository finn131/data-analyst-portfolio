"""Path helper for the cleaned Cyber Breach dataset used in Weeks 6-9.

The notebooks only need the location of the processed CSV. Keeping the path in
one place lets them run from any working directory inside this repository.
"""
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA_PATH = REPO_ROOT / "data" / "cleaned_breach_data.csv"

__all__ = ["REPO_ROOT", "PROCESSED_DATA_PATH"]
