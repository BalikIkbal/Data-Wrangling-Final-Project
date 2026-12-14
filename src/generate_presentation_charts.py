import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

from src.cleaning import (
    handle_duplicates,
    handle_inconsistent_categories,
    handle_incorrect_dtypes,
    handle_invalid_values,
    handle_missing_agent,
    handle_missing_children_drop,
    handle_missing_company,
    handle_missing_country_knn,
    handle_outliers,
)
from src.transformation import run_full_pipeline


def build_task_b_chart(hotels, before_df, output_path="figures/task_b_findings_and_proof.png"):
    """Membuat diagram ringkasan temuan Task B beserta bukti kuantitatifnya."""
    plt.rcParams["axes.edgecolor"] = "#CCCCCC"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle(
        "Task B — Temuan Kualitas Data & Bukti Kuantitatif (hotels.csv: 119.390 Baris × 32 Kolom)",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )

    ax1 = axes[0, 0]
    miss_cols = ["company", "agent", "country", "children"]
    miss_pct = [(hotels[c].isna().sum() / len(hotels)) * 100 for c in miss_cols]
    miss_cnt = [int(hotels[c].isna().sum()) for c in miss_cols]
    miss_types = ["MAR (94,31%)", "MAR (13,69%)", "MCAR (0,41%)", "MCAR (0,003%)"]
    colors_1 = ["#2B6CB0", "#2B6CB0", "#DD6B20", "#DD6B20"]

    y_pos1 = np.arange(len(miss_cols))
    ax1.barh(y_pos1, miss_pct, color=colors_1, height=0.55)
    ax1.set_yticks(y_pos1)
    ax1.set_yticklabels(miss_cols, fontsize=10, fontweight="bold")
    ax1.invert_yaxis()
    ax1.set_xlim(0, 118)
    ax1.set_xlabel("Persentase Missing (%)")
    ax1.set_title("1. Missing Values & Pola (MAR vs MCAR)", fontweight="bold", loc="left")
    for i, (pct, cnt, mtype) in enumerate(zip(miss_pct, miss_cnt, miss_types)):
        ax1.text(pct + 1.5, i, f"{cnt:,} baris — {mtype}", va="center", fontsize=9)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)

    ax2 = axes[0, 1]
    dup_df = (
        hotels.assign(is_dup=hotels.duplicated(keep="first"))
        .groupby("customer_type")["is_dup"]
        .agg(total="count", dups="sum")
    )
    dup_df["pct"] = (dup_df["dups"] / dup_df["total"]) * 100
    dup_df = dup_df.sort_values("pct", ascending=True)

    colors_2 = ["#718096", "#4A5568", "#3182CE", "#E53E3E"]
    y_pos2 = np.arange(len(dup_df))
    ax2.barh(y_pos2, dup_df["pct"], color=colors_2, height=0.55)
    ax2.set_yticks(y_pos2)
    ax2.set_yticklabels(dup_df.index, fontsize=10, fontweight="bold")
    ax2.set_xlim(0, 72)
    ax2.set_xlabel("Exact Duplicates (%)")
    ax2.set_title("2. Bukti Duplikat: 31.994 Exact + 4.887 Potential", fontweight="bold", loc="left")
    for i, (pct, dups) in enumerate(zip(dup_df["pct"], dup_df["dups"])):
        ax2.text(pct + 1.2, i, f"{pct:.2f}% ({int(dups):,} baris)", va="center", fontsize=9)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)

    ax3 = axes[1, 0]
    total_guests = hotels["adults"] + hotels["children"].fillna(0) + hotels["babies"]
    total_nights = hotels["stays_in_weekend_nights"] + hotels["stays_in_week_nights"]

    anomalies = [
        ("country = 'CN' (non ISO-3)", int((hotels["country"] == "CN").sum()), "Inconsistent"),
        ("meal = 'Undefined'", int((hotels["meal"] == "Undefined").sum()), "Inconsistent"),
        ("Total malam = 0", int((total_nights == 0).sum()), "Invalid"),
        ("adults = 0 dgn anak/bayi", int(((hotels["adults"] == 0) & ((hotels["children"].fillna(0) + hotels["babies"]) > 0)).sum()), "Logical"),
        ("Total tamu = 0", int((total_guests == 0).sum()), "Invalid"),
        ("adr < 0 (-6,38) & adr = 5400", int(((hotels["adr"] < 0) | (hotels["adr"] > 5000)).sum()), "Error/Outlier"),
    ]
    labels_3 = [a[0] for a in anomalies]
    counts_3 = [a[1] for a in anomalies]
    cat_colors = {
        "Inconsistent": "#D69E2E",
        "Invalid": "#E53E3E",
        "Logical": "#805AD5",
        "Error/Outlier": "#9B2C2C",
    }
    colors_3 = [cat_colors[a[2]] for a in anomalies]

    y_pos3 = np.arange(len(labels_3))
    ax3.barh(y_pos3, counts_3, color=colors_3, height=0.55)
    ax3.set_yticks(y_pos3)
    ax3.set_yticklabels(labels_3, fontsize=9.5)
    ax3.invert_yaxis()
    ax3.set_xlim(0, 1550)
    ax3.set_xlabel("Jumlah Baris Terdampak")
    ax3.set_title("3. Anomali Domain, Kategori & Logika", fontweight="bold", loc="left")
    for i, cnt in enumerate(counts_3):
        ax3.text(cnt + 25, i, f"{cnt:,} baris", va="center", fontsize=9)
    legend_patches = [mpatches.Patch(color=v, label=k) for k, v in cat_colors.items()]
    ax3.legend(handles=legend_patches, loc="lower right", fontsize=8.5, frameon=True)
    ax3.grid(axis="x", linestyle="--", alpha=0.4)

    ax4 = axes[1, 1]
    short_names = [
        "Completeness\n(Sel Terisi)",
        "Uniqueness\n(Baris Unik)",
        "Validity\n(Domain & Logika)",
        "Consistency\n(Kategori & ISO)",
        "Dtype Conformity\n(Tipe Kolom)",
    ]
    scores_4 = before_df["Nilai_Sebelum (%)"].tolist()
    colors_4 = ["#38A169" if s >= 95 else ("#DD6B20" if s >= 70 else "#E53E3E") for s in scores_4]

    x_pos4 = np.arange(len(short_names))
    ax4.bar(x_pos4, scores_4, color=colors_4, width=0.55)
    ax4.set_xticks(x_pos4)
    ax4.set_xticklabels(short_names, fontsize=9)
    ax4.set_ylim(0, 112)
    ax4.set_ylabel("Skor (%)")
    ax4.set_title("4. Skor Indikator Kualitas Data (Sebelum Cleaning)", fontweight="bold", loc="left")
    for i, s in enumerate(scores_4):
        ax4.text(i, s + 2.5, f"{s:.2f}%", ha="center", fontsize=9.5, fontweight="bold")
    ax4.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output_path}")


def build_task_c_chart(hotels, output_path="figures/task_c_decisions_and_impact.png"):
    """Membuat diagram keputusan preprocessing Task C beserta dampak kuantitatifnya."""
    df = handle_missing_company(hotels)
    df = handle_missing_agent(df)
    df = handle_missing_country_knn(df)
    df = handle_missing_children_drop(df)
    after_c1 = len(df)

    df = handle_duplicates(df)
    after_dup = len(df)

    df = handle_invalid_values(df)
    after_inv = len(df)

    df = handle_inconsistent_categories(df)
    df = handle_incorrect_dtypes(df)
    df = handle_outliers(df)
    flagged_outliers = int(df["potential_error"].sum())

    df_sken_a = run_full_pipeline("data/hotels.csv", output_path=None, resolve_potential_duplicates=True)
    df_sken_b = run_full_pipeline("data/hotels.csv", output_path=None, resolve_potential_duplicates=False)

    fig, axes = plt.subplots(1, 2, figsize=(16, 6.5))
    fig.suptitle(
        "Task C — Keputusan Preprocessing & Dampaknya terhadap Dataset",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )

    ax1 = axes[0]
    stages = [
        "0. Raw Dataset (hotels.csv)",
        "1. C1: Missing Values\n(company/agent=0, country=kNN, drop 4 children)",
        "2. C2: Duplicates\n(drop exact & resolve potential dups)",
        "3. C2: Invalid Values\n(drop adr<0, 0-guests, 0-nights)",
        "4. C2: Standarisasi & Outliers\n(meal->SC, CN->CHN, flag potential_error)",
    ]
    counts = [len(hotels), after_c1, after_dup, after_inv, after_inv]
    colors = ["#4A5568", "#3182CE", "#DD6B20", "#E53E3E", "#38A169"]

    y_pos = np.arange(len(stages))
    ax1.barh(y_pos, counts, color=colors, height=0.55)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(stages, fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 148000)
    ax1.set_xlabel("Jumlah Baris Tersisa")
    ax1.set_title("Alur Keputusan C1–C2 & Perubahan Jumlah Baris", fontweight="bold", loc="left")

    notes = [
        f"{len(hotels):,} baris awal",
        f"{after_c1:,} baris (-{len(hotels) - after_c1:,})",
        f"{after_dup:,} baris (-{after_c1 - after_dup:,})",
        f"{after_inv:,} baris (-{after_dup - after_inv:,})",
        f"{after_inv:,} baris ({flagged_outliers:,} di-flag)",
    ]
    for i, (cnt, note) in enumerate(zip(counts, notes)):
        ax1.text(cnt + 1800, i, note, va="center", fontsize=9, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.4)

    ax2 = axes[1]
    groups = ["Keseluruhan", "City Hotel", "Resort Hotel"]
    rates_a = [
        df_sken_a["is_canceled"].mean() * 100,
        df_sken_a.loc[df_sken_a["hotel"] == "City Hotel", "is_canceled"].mean() * 100,
        df_sken_a.loc[df_sken_a["hotel"] == "Resort Hotel", "is_canceled"].mean() * 100,
    ]
    rates_b = [
        df_sken_b["is_canceled"].mean() * 100,
        df_sken_b.loc[df_sken_b["hotel"] == "City Hotel", "is_canceled"].mean() * 100,
        df_sken_b.loc[df_sken_b["hotel"] == "Resort Hotel", "is_canceled"].mean() * 100,
    ]

    x = np.arange(len(groups))
    width = 0.35
    bars_a = ax2.bar(x - width / 2, rates_a, width, label=f"Skenario A: Hapus Potential Dups ({len(df_sken_a):,} baris)", color="#2B6CB0")
    bars_b = ax2.bar(x + width / 2, rates_b, width, label=f"Skenario B: Flag Potential Dups ({len(df_sken_b):,} baris)", color="#A0AEC0")

    ax2.set_xticks(x)
    ax2.set_xticklabels(groups, fontsize=10, fontweight="bold")
    ax2.set_ylim(0, 52)
    ax2.set_ylabel("Cancellation Rate (%)")
    ax2.set_title("C5 Sensitivity Analysis: Hapus vs Flag Potential Duplicates", fontweight="bold", loc="left")
    ax2.legend(loc="upper right", fontsize=8.5, frameon=True)

    for bar in bars_a:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1, f"{h:.2f}%", ha="center", fontsize=9, fontweight="bold", color="#2B6CB0")
    for bar in bars_b:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 1, f"{h:.2f}%", ha="center", fontsize=9, fontweight="bold", color="#4A5568")

    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    hotels_raw = pd.read_csv("data/hotels.csv")
    before_indicators = pd.read_csv("reports/quality_indicators_before.csv")
    build_task_b_chart(hotels_raw, before_indicators)
    build_task_c_chart(hotels_raw)
