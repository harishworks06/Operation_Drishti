import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Load database credentials from .env
load_dotenv()

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def get_db_engine():
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "operation_drishti")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "")

    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db_name}"
    return create_engine(url)


def clean_defence_budget() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "defence_budget_2026_27.csv", encoding="utf-8")

    # Standardize text whitespace
    df["item_name"] = df["item_name"].astype(str).str.strip()
    df["item_type"] = df["item_type"].astype(str).str.strip().str.lower()

    # Flag summary rows (Gross / Net) so Power BI doesn't double-count line items
    df["is_summary_row"] = df["item_name"].str.lower().eq("gross") | df["item_name"].str.lower().str.contains("recoveries", na=False)

    # Calculate key variances (in INR Crore)
    df["yoy_change_actual_to_be26_cr"] = (
        df["be_2026_27_total_cr"] - df["actual_2024_25_total_cr"]
    ).round(2)
    df["be25_to_re25_variance_cr"] = (
        df["re_2025_26_total_cr"] - df["be_2025_26_total_cr"]
    ).round(2)

    # Keep only analytical columns (drop PDF hash/URL metadata)
    cols = [
        "demand_number",
        "ministry_department",
        "item_name",
        "item_type",
        "is_summary_row",
        "actual_2024_25_rev_cr",
        "actual_2024_25_total_cr",
        "be_2025_26_rev_cr",
        "be_2025_26_total_cr",
        "re_2025_26_rev_cr",
        "re_2025_26_total_cr",
        "be_2026_27_rev_cr",
        "be_2026_27_total_cr",
        "yoy_change_actual_to_be26_cr",
        "be25_to_re25_variance_cr",
        "unit",
        "row_index",
    ]
    cleaned = df[cols].copy()
    cleaned.to_csv(PROCESSED_DIR / "clean_defence_budget.csv", index=False)
    print(f"[BUDGET] Cleaned {len(cleaned)} rows -> data/processed/clean_defence_budget.csv")
    return cleaned


def clean_sipri_transfers() -> pd.DataFrame:
    # Real CSV header starts on line 12 (skip first 11 metadata lines)
    df = pd.read_csv(
        RAW_DIR / "sipri_india_transfers.csv",
        skiprows=11,
        encoding="latin1",
        on_bad_lines="skip",
    )

    # Drop completely empty columns and clean column names
    df = df.dropna(axis=1, how="all")
    df.columns = [str(c).strip().lower().replace(" ", "_").replace("(", "").replace(")", "") for c in df.columns]
    df = df.dropna(axis=1, how="all")
    df.columns = [str(c).strip().lower().replace(" ", "_").replace("(", "").replace(")", "") for c in df.columns]
    df = df.loc[:, [c for c in df.columns if c not in ("", ".1", ".2")]]


    # Drop rows without a Supplier or Weapon designation (trailing footer lines)
    if "supplier" in df.columns:
        df = df[df["supplier"].notna() & (df["supplier"].astype(str).str.strip() != "")]

    # Standardize string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    # Convert numeric columns safely (coerce '?' or blanks to NaN)
    for col in df.columns:
        if "tiv" in col or "number" in col:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.reset_index(drop=True)
    df.to_csv(PROCESSED_DIR / "clean_sipri_transfers.csv", index=False)
    print(f"[SIPRI]  Cleaned {len(df)} rows x {len(df.columns)} cols -> data/processed/clean_sipri_transfers.csv")
    print(f"[SIPRI]  Columns: {list(df.columns)}")
    return df


def load_to_postgres(budget_df: pd.DataFrame, sipri_df: pd.DataFrame) -> None:
    engine = get_db_engine()
    budget_df.to_sql("defence_budget", engine, if_exists="replace", index=False)
    print("[DB]     Loaded table: defence_budget")
    sipri_df.to_sql("sipri_transfers", engine, if_exists="replace", index=False)
    print("[DB]     Loaded table: sipri_transfers")


if __name__ == "__main__":
    print("Starting Operation Drishti ETL pipeline...")
    budget_clean = clean_defence_budget()
    sipri_clean = clean_sipri_transfers()
    load_to_postgres(budget_clean, sipri_clean)
    print("ETL pipeline completed successfully!")
