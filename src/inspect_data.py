from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
FILES = [
    "defence_budget_2026_27.csv",
    "sipri_india_transfers.csv",
]

def peek_raw_lines(filepath: Path, n: int = 12) -> None:
    print(f"\n{'=' * 60}")
    print(f"FILE: {filepath.name}")
    print(f"{'=' * 60}")
    with filepath.open("r", encoding="utf-8", errors="replace") as f:
        for i in range(n):
            line = f.readline()
            if not line:
                break
            print(f"Line {i+1:02d}: {line.strip()[:140]}")

def profile_csv(filepath: Path) -> None:
    try:
        df = pd.read_csv(filepath, encoding="utf-8", on_bad_lines="skip")
    except Exception as e:
        print(f"Could not parse cleanly with default header: {e}")
        return

    print(f"\n--- DataFrame Summary ---")
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"Columns: {list(df.columns)}")
    print("\nMissing values per column:")
    print(df.isnull().sum()[df.isnull().sum() > 0].to_string() or "None")
    print("\nFirst 3 rows:")
    print(df.head(3).to_string())

if __name__ == "__main__":
    for filename in FILES:
        path = RAW_DIR / filename
        if not path.exists():
            print(f"MISSING FILE: {path}")
            continue
        peek_raw_lines(path, n=12)
        profile_csv(path)

