import os
import numpy as np
import pandas as pd

from src.cleaning import run_cleaning_pipeline


MONTH_MAPPING = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}


def feature_construction(df):
    """Membuat fitur turunan total_guests, total_nights, total_stay_days, dan estimated_revenue."""
    df = df.copy()
    df["total_guests"] = df["adults"] + df["children"] + df["babies"]
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["total_stay_days"] = df["total_nights"] + 1
    df["estimated_revenue"] = df["adr"] * df["total_nights"]
    return df


def date_time_transformation(df):
    """Membentuk kolom tanggal kedatangan serta fitur bulan, kuartal, dan nama hari."""
    df = df.copy()
    df["arrival_month_number"] = df["arrival_date_month"].map(MONTH_MAPPING)
    df["arrival_date"] = pd.to_datetime(
        {
            "year": df["arrival_date_year"],
            "month": df["arrival_month_number"],
            "day": df["arrival_date_day_of_month"],
        },
        errors="coerce",
    )
    df["arrival_quarter"] = df["arrival_date"].dt.quarter
    df["arrival_day_name"] = df["arrival_date"].dt.day_name()
    return df


def integrate_h1_h2(h1_df, h2_df, target_columns):
    """Menyelaraskan skema H1 dan H2 lalu menggabungkannya menjadi satu tabel."""
    h1 = h1_df.copy()
    h2 = h2_df.copy()

    if "hotel" not in h1.columns:
        h1.insert(0, "hotel", "Resort Hotel")
    if "hotel" not in h2.columns:
        h2.insert(0, "hotel", "City Hotel")

    for frame in (h1, h2):
        frame.columns = frame.columns.str.replace(
            r"(?<!^)(?=[A-Z])", "_", regex=True
        ).str.lower()

    h1 = h1.rename(columns={"a_d_r": "adr"})
    h2 = h2.rename(columns={"a_d_r": "adr"})

    h1 = h1.apply(lambda col: col.str.strip() if col.dtype == "object" else col)
    h2 = h2.apply(lambda col: col.str.strip() if col.dtype == "object" else col)

    h1 = h1.replace(r"^\s*NULL\s*$", np.nan, regex=True)
    h2 = h2.replace(r"^\s*NULL\s*$", np.nan, regex=True)

    for frame in (h1, h2):
        frame["agent"] = pd.to_numeric(frame["agent"], errors="coerce").astype("Int64")
        frame["company"] = pd.to_numeric(frame["company"], errors="coerce").astype("Int64")
        frame["children"] = frame["children"].astype("Int64")

    h1 = h1[target_columns]
    h2 = h2[target_columns]
    return pd.concat([h1, h2], ignore_index=True)


def run_full_pipeline(
    raw_hotels_path="data/hotels.csv",
    output_path="data/processed/hotels_processed.csv",
    resolve_potential_duplicates=True,
):
    """Menjalankan pipeline lengkap dari data mentah hingga menyimpan dataset bersih."""
    raw_df = pd.read_csv(raw_hotels_path)
    cleaned = run_cleaning_pipeline(raw_df, resolve_potential_duplicates=resolve_potential_duplicates)
    transformed = feature_construction(cleaned)
    transformed = date_time_transformation(transformed)

    if output_path:
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        transformed.to_csv(output_path, index=False)

    return transformed
