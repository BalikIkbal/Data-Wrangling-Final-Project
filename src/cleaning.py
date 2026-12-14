import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler


DUPLICATE_SUBSET_COLUMNS = [
    "hotel",
    "lead_time",
    "arrival_date_year",
    "arrival_date_month",
    "arrival_date_day_of_month",
    "adults",
    "children",
    "babies",
    "country",
    "market_segment",
    "distribution_channel",
    "reserved_room_type",
    "assigned_room_type",
]


def handle_missing_company(df):
    """Mengisi missing value kolom company dengan ID khusus 0."""
    df = df.copy()
    df["company"] = df["company"].fillna(0)
    return df


def handle_missing_agent(df):
    """Mengisi missing value agent dengan 0 jika memakai company, selainnya modus."""
    df = df.copy()
    mode_agent = df["agent"].mode()[0]

    condition_zero = df["agent"].isna() & df["company"].notna() & (df["company"] != 0)
    df.loc[condition_zero, "agent"] = 0

    condition_mode = df["agent"].isna() & (df["company"].isna() | (df["company"] == 0))
    df.loc[condition_mode, "agent"] = mode_agent
    return df


def handle_missing_country(df):
    """Mengisi missing value country dengan modus per market_segment."""
    df = df.copy()
    mode_country = df.groupby("market_segment")["country"].transform(
        lambda x: x.mode().iloc[0] if not x.mode().empty else pd.NA
    )
    df["country"] = df["country"].fillna(mode_country)
    return df


def handle_missing_country_knn(df):
    """Mengisi missing value country menggunakan KNeighborsClassifier."""
    df = df.copy()
    feature_cols = [
        "hotel",
        "market_segment",
        "distribution_channel",
        "customer_type",
        "lead_time",
        "stays_in_weekend_nights",
        "stays_in_week_nights",
        "adults",
        "adr",
    ]
    X = pd.get_dummies(df[feature_cols], drop_first=True)
    X_scaled = StandardScaler().fit_transform(X)

    known = df["country"].notna()
    missing = df["country"].isna()
    if missing.any():
        knn = KNeighborsClassifier(n_neighbors=5)
        knn.fit(X_scaled[known], df.loc[known, "country"])
        df.loc[missing, "country"] = knn.predict(X_scaled[missing])
    return df


def handle_missing_children_drop(df):
    """Menghapus baris dengan nilai missing pada kolom children."""
    return df.dropna(subset=["children"]).copy()


def handle_duplicates(df, resolve_potential=True):
    """Selalu menghapus exact duplicates, lalu menyelesaikan atau menandai potential duplicates."""
    df = df.copy()
    df = df.drop_duplicates(keep="first").copy()

    potential_mask = df.duplicated(subset=DUPLICATE_SUBSET_COLUMNS, keep=False)
    df["potential_duplicate"] = False

    if not resolve_potential:
        df.loc[potential_mask, "potential_duplicate"] = True
        return df

    potential_df = df.loc[potential_mask].copy()
    unique_df = df.loc[~potential_mask].copy()

    potential_df = potential_df.sort_values(
        by=["is_canceled", "booking_changes"],
        ascending=[True, False],
        kind="stable",
    )
    potential_df = potential_df.drop_duplicates(
        subset=DUPLICATE_SUBSET_COLUMNS,
        keep="first",
    )

    return pd.concat([unique_df, potential_df], axis=0).sort_index()


def handle_duplicates_flag_potential(df):
    """Menghapus exact duplicates dan menandai potential duplicates dengan flag."""
    return handle_duplicates(df, resolve_potential=False)


def handle_invalid_values(df):
    """Menghapus baris dengan adr negatif, total tamu 0, atau total malam 0."""
    df = df.copy()
    df = df.loc[df["adr"] >= 0].copy()

    total_guests = df["adults"] + df["children"] + df["babies"]
    df = df.loc[total_guests > 0].copy()

    total_nights = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df = df.loc[total_nights > 0].copy()
    return df


def handle_inconsistent_categories(df):
    """Menstandarisasi meal 'Undefined' ke 'SC' dan country 'CN' ke 'CHN'."""
    df = df.copy()
    df["meal"] = df["meal"].replace({"Undefined": "SC"})
    df["country"] = df["country"].replace({"CN": "CHN"})
    return df


def handle_incorrect_dtypes(df):
    """Mengonversi tipe data children ke Int64 serta agent dan company ke object."""
    df = df.copy()
    df["children"] = df["children"].astype("Int64")
    df["agent"] = df["agent"].astype("object")
    df["company"] = df["company"].astype("object")
    return df


def handle_outliers(df):
    """Mempertahankan outlier dan menandai anomali ekstrem pada potential_error."""
    df = df.copy()
    extreme_mask = (
        (df["adr"] > 5000)
        | (df["adults"] > 10)
        | (df["children"] > 5)
        | (df["babies"] > 5)
    )
    df["potential_error"] = extreme_mask
    return df


def run_cleaning_pipeline(df, resolve_potential_duplicates=True):
    """Menjalankan seluruh langkah pembersihan C1 dan C2 secara berurutan."""
    result = handle_missing_company(df)
    result = handle_missing_agent(result)
    result = handle_missing_country_knn(result)
    result = handle_missing_children_drop(result)
    result = handle_duplicates(result, resolve_potential=resolve_potential_duplicates)
    result = handle_invalid_values(result)
    result = handle_inconsistent_categories(result)
    result = handle_incorrect_dtypes(result)
    result = handle_outliers(result)
    return result
