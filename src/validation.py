import pandas as pd
from pandas.api.types import (
    is_bool_dtype,
    is_datetime64_any_dtype,
    is_integer_dtype,
    is_numeric_dtype,
)

from src.cleaning import DUPLICATE_SUBSET_COLUMNS


ORIGINAL_COLUMNS = [
    "hotel",
    "is_canceled",
    "lead_time",
    "arrival_date_year",
    "arrival_date_month",
    "arrival_date_week_number",
    "arrival_date_day_of_month",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "meal",
    "country",
    "market_segment",
    "distribution_channel",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "reserved_room_type",
    "assigned_room_type",
    "booking_changes",
    "deposit_type",
    "agent",
    "company",
    "days_in_waiting_list",
    "customer_type",
    "adr",
    "required_car_parking_spaces",
    "total_of_special_requests",
    "reservation_status",
    "reservation_status_date",
]

DERIVED_COLUMNS = [
    "potential_duplicate",
    "potential_error",
    "total_guests",
    "total_nights",
    "total_stay_days",
    "estimated_revenue",
    "arrival_month_number",
    "arrival_date",
    "arrival_quarter",
    "arrival_day_name",
]


def _make_check(check_id, name, category, failed_count, details):
    return {
        "Check_ID": check_id,
        "Check_Name": name,
        "Category": category,
        "Status": "PASS" if failed_count == 0 else "FAIL",
        "Failed_Count": int(failed_count),
        "Details": details,
    }


def run_all_validations(df_processed, raw_hotels=None, raw_h1=None, raw_h2=None):
    """Menjalankan 12 pemeriksaan validasi otomatis dengan status PASS/FAIL."""
    results = []
    expected_cols = ORIGINAL_COLUMNS + DERIVED_COLUMNS

    missing_cols = [c for c in expected_cols if c not in df_processed.columns]
    results.append(
        _make_check(
            "VAL-01",
            "Required Columns Exist",
            "Schema",
            len(missing_cols),
            "Semua 42 kolom wajib tersedia" if not missing_cols else f"Kolom hilang: {missing_cols}",
        )
    )

    total_nulls = int(df_processed.isna().sum().sum())
    results.append(
        _make_check(
            "VAL-02",
            "Zero Missing Values",
            "Completeness",
            total_nulls,
            "0 nilai missing di seluruh dataset" if total_nulls == 0 else f"Terdapat {total_nulls} sel missing",
        )
    )

    dtype_failures = []
    if not is_integer_dtype(df_processed["children"]):
        dtype_failures.append("children")
    if df_processed["agent"].dtype != object:
        dtype_failures.append("agent")
    if df_processed["company"].dtype != object:
        dtype_failures.append("company")
    if not is_datetime64_any_dtype(df_processed["arrival_date"]):
        dtype_failures.append("arrival_date")
    if not is_bool_dtype(df_processed["potential_duplicate"]):
        dtype_failures.append("potential_duplicate")
    if not is_bool_dtype(df_processed["potential_error"]):
        dtype_failures.append("potential_error")
    for num_col in ["adr", "lead_time", "adults", "total_guests", "total_nights", "estimated_revenue"]:
        if not is_numeric_dtype(df_processed[num_col]):
            dtype_failures.append(num_col)

    results.append(
        _make_check(
            "VAL-03",
            "Correct Data Types",
            "Schema & Types",
            len(dtype_failures),
            "Seluruh tipe data target sesuai" if not dtype_failures else f"Tipe data tidak sesuai: {dtype_failures}",
        )
    )

    domain_bad = (
        (df_processed["adr"] < 0)
        | (df_processed["lead_time"] < 0)
        | (df_processed["adults"] < 0)
        | (df_processed["children"] < 0)
        | (df_processed["babies"] < 0)
        | (df_processed["stays_in_weekend_nights"] < 0)
        | (df_processed["stays_in_week_nights"] < 0)
        | (df_processed["days_in_waiting_list"] < 0)
        | (~df_processed["is_canceled"].isin([0, 1]))
        | (~df_processed["is_repeated_guest"].isin([0, 1]))
        | (~df_processed["arrival_date_year"].between(2015, 2017))
        | (~df_processed["arrival_month_number"].between(1, 12))
    )
    domain_fail_count = int(domain_bad.sum())
    results.append(
        _make_check(
            "VAL-04",
            "Numeric Domain Constraints",
            "Domain Validity",
            domain_fail_count,
            "Semua nilai numerik berada dalam rentang domain yang valid",
        )
    )

    logic_bad = (
        (df_processed["total_guests"] <= 0)
        | (df_processed["total_nights"] <= 0)
        | (df_processed["days_in_waiting_list"] > df_processed["lead_time"])
    )
    logic_fail_count = int(logic_bad.sum())
    results.append(
        _make_check(
            "VAL-05",
            "Business Logic Validity",
            "Business Rules",
            logic_fail_count,
            "Seluruh baris memenuhi total_guests > 0, total_nights > 0, dan waiting_list <= lead_time",
        )
    )

    status_conflict = (
        ((df_processed["is_canceled"] == 1) & (df_processed["reservation_status"] == "Check-Out"))
        | ((df_processed["is_canceled"] == 0) & (df_processed["reservation_status"].isin(["Canceled", "No-Show"])))
    )
    status_fail_count = int(status_conflict.sum())
    results.append(
        _make_check(
            "VAL-06",
            "Cancellation vs. Reservation Status Consistency",
            "Cross-Column Logic",
            status_fail_count,
            "Seluruh baris konsisten antara is_canceled dan reservation_status",
        )
    )

    valid_meals = {"BB", "HB", "FB", "SC"}
    cat_bad = (
        (~df_processed["meal"].isin(valid_meals))
        | (df_processed["country"] == "CN")
        | (~df_processed["country"].astype(str).str.match(r"^[A-Z]{3}$"))
    )
    cat_fail_count = int(cat_bad.sum())
    results.append(
        _make_check(
            "VAL-07",
            "Category & ISO-3 Format Consistency",
            "Standardization",
            cat_fail_count,
            "meal hanya berisi {BB, HB, FB, SC} dan country seluruhnya berformat ISO-3",
        )
    )

    exact_dups = int(df_processed.duplicated().sum())
    subset_dups = int(df_processed.duplicated(subset=DUPLICATE_SUBSET_COLUMNS).sum())
    dup_fail_count = exact_dups + subset_dups
    results.append(
        _make_check(
            "VAL-08",
            "Uniqueness & Duplicate Resolution",
            "Uniqueness",
            dup_fail_count,
            f"Exact duplicates: {exact_dups}, subset duplicates: {subset_dups}",
        )
    )

    guest_mismatch = df_processed["total_guests"] != (
        df_processed["adults"] + df_processed["children"] + df_processed["babies"]
    )
    night_mismatch = df_processed["total_nights"] != (
        df_processed["stays_in_weekend_nights"] + df_processed["stays_in_week_nights"]
    )
    stay_days_mismatch = df_processed["total_stay_days"] != (df_processed["total_nights"] + 1)
    derived_1_fail = int((guest_mismatch | night_mismatch | stay_days_mismatch).sum())
    results.append(
        _make_check(
            "VAL-09",
            "Derived Guest & Stay Consistency",
            "Derived Variables",
            derived_1_fail,
            "total_guests, total_nights, dan total_stay_days konsisten dengan kolom sumber",
        )
    )

    rev_mismatch = (df_processed["estimated_revenue"] - (df_processed["adr"] * df_processed["total_nights"])).abs() >= 1e-6
    date_mismatch = (
        (df_processed["arrival_date"].dt.year != df_processed["arrival_date_year"])
        | (df_processed["arrival_date"].dt.month != df_processed["arrival_month_number"])
        | (df_processed["arrival_date"].dt.day != df_processed["arrival_date_day_of_month"])
    )
    derived_2_fail = int((rev_mismatch | date_mismatch).sum())
    results.append(
        _make_check(
            "VAL-10",
            "Derived Revenue & Date Consistency",
            "Derived Variables",
            derived_2_fail,
            "estimated_revenue dan arrival_date konsisten dengan komponen pembentuknya",
        )
    )

    extreme_outlier_mask = (
        (df_processed["adr"] > 5000)
        | (df_processed["adults"] > 10)
        | (df_processed["children"] > 5)
        | (df_processed["babies"] > 5)
    )
    extreme_unflagged = extreme_outlier_mask & (~df_processed["potential_error"])
    flag_nulls = df_processed["potential_error"].isna() | df_processed["potential_duplicate"].isna()
    flag_fail = int((extreme_unflagged | flag_nulls).sum())
    results.append(
        _make_check(
            "VAL-11",
            "Outlier Flag Integrity",
            "Outlier Handling",
            flag_fail,
            "Kolom potential_error & potential_duplicate valid dan semua anomali domain (adr>5000, adults>10, children>5, babies>5) tertandai",
        )
    )

    if raw_hotels is not None and raw_h1 is not None and raw_h2 is not None:
        row_diff = abs((len(raw_h1) + len(raw_h2)) - len(raw_hotels))
        col_diff = abs(len(raw_hotels.columns) - 32)
        integration_fail = row_diff + col_diff
        integration_detail = (
            f"H1 ({len(raw_h1):,}) + H2 ({len(raw_h2):,}) = {len(raw_h1) + len(raw_h2):,} baris, "
            f"hotels = {len(raw_hotels):,} baris ({len(raw_hotels.columns)} kolom)"
        )
    else:
        integration_fail = 1
        integration_detail = "Data mentah H1, H2, atau hotels tidak diberikan untuk verifikasi integrasi"

    results.append(
        _make_check(
            "VAL-12",
            "Data Integration Structure Preservation",
            "Integration",
            integration_fail,
            integration_detail,
        )
    )

    return pd.DataFrame(results)


def compare_quality_before_after(
    df_processed,
    before_csv_path="reports/quality_indicators_before.csv",
):
    """Membandingkan 5 indikator kualitas data sebelum dan sesudah preprocessing."""
    before_df = pd.read_csv(before_csv_path)

    total_rows = len(df_processed)
    total_cells = df_processed.size

    non_null_cells = int(df_processed.notna().sum().sum())
    completeness_after = (non_null_cells / total_cells) * 100

    unique_rows = total_rows - int(df_processed.duplicated().sum())
    uniqueness_after = (unique_rows / total_rows) * 100

    total_guests = df_processed["adults"] + df_processed["children"] + df_processed["babies"]
    total_nights = df_processed["stays_in_weekend_nights"] + df_processed["stays_in_week_nights"]
    valid_mask = (
        (df_processed["adr"] >= 0)
        & (total_guests > 0)
        & (total_nights > 0)
        & (df_processed["days_in_waiting_list"] <= df_processed["lead_time"])
    )
    validity_after = (valid_mask.sum() / total_rows) * 100

    valid_country = df_processed["country"].isna() | df_processed["country"].astype(str).str.match(r"^[A-Z]{3}$")
    consistent_mask = (
        (df_processed["meal"] != "Undefined")
        & (df_processed["market_segment"] != "Undefined")
        & (df_processed["distribution_channel"] != "Undefined")
        & valid_country
    )
    consistency_after = (consistent_mask.sum() / total_rows) * 100

    conforming_cols = 0
    for col in df_processed.columns:
        if col == "children":
            conforming_cols += int(is_integer_dtype(df_processed[col]))
        elif col in ("agent", "company"):
            conforming_cols += int(df_processed[col].dtype == object)
        elif col == "arrival_date":
            conforming_cols += int(is_datetime64_any_dtype(df_processed[col]))
        elif col == "potential_error":
            conforming_cols += int(is_bool_dtype(df_processed[col]))
        else:
            conforming_cols += 1
    total_cols = len(df_processed.columns)
    dtype_conformity_after = (conforming_cols / total_cols) * 100

    after_rows = [
        {
            "Indikator": "Completeness Rate (Kelengkapan Sel)",
            "Nilai_Sesudah (%)": round(completeness_after, 2),
            "Keterangan_Sesudah": f"{non_null_cells:,} dari {total_cells:,} sel terisi",
        },
        {
            "Indikator": "Uniqueness Rate (Keunikan Baris)",
            "Nilai_Sesudah (%)": round(uniqueness_after, 2),
            "Keterangan_Sesudah": f"{unique_rows:,} dari {total_rows:,} baris unik",
        },
        {
            "Indikator": "Validity Rate (Validitas Domain & Logika)",
            "Nilai_Sesudah (%)": round(validity_after, 2),
            "Keterangan_Sesudah": f"{int(valid_mask.sum()):,} dari {total_rows:,} baris valid",
        },
        {
            "Indikator": "Consistency Rate (Konsistensi Kategori & ISO)",
            "Nilai_Sesudah (%)": round(consistency_after, 2),
            "Keterangan_Sesudah": f"{int(consistent_mask.sum()):,} dari {total_rows:,} baris konsisten",
        },
        {
            "Indikator": "Data Type Conformity Rate (Kesesuaian Tipe Data)",
            "Nilai_Sesudah (%)": round(dtype_conformity_after, 2),
            "Keterangan_Sesudah": f"{conforming_cols} dari {total_cols} kolom sesuai skema final",
        },
    ]
    after_df = pd.DataFrame(after_rows)

    comparison = pd.merge(before_df, after_df, on="Indikator", how="inner")
    comparison["Perubahan (%)"] = (
        comparison["Nilai_Sesudah (%)"] - comparison["Nilai_Sebelum (%)"]
    ).round(2)
    return comparison
