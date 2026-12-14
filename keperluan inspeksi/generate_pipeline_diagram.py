import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches


MODULE_COLORS = {
    "data": {"face": "#EDF2F7", "edge": "#4A5568", "text": "#1A202C"},
    "cleaning": {"face": "#EBF8FF", "edge": "#2B6CB0", "text": "#1A365D"},
    "alternative": {"face": "#FFFAF0", "edge": "#DD6B20", "text": "#7B341E"},
    "transformation": {"face": "#F0FFF4", "edge": "#2F855A", "text": "#1C4532"},
    "validation": {"face": "#FAF5FF", "edge": "#6B46C1", "text": "#322659"},
}


def draw_node(ax, x, y, w, h, title, desc, kind):
    style = MODULE_COLORS[kind]
    box = patches.FancyBboxPatch(
        (x - w / 2, y - h / 2),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        facecolor=style["face"],
        edgecolor=style["edge"],
        linewidth=1.8,
    )
    ax.add_patch(box)
    ax.text(x, y + h * 0.16, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=style["text"])
    ax.text(x, y - h * 0.22, desc, ha="center", va="center", fontsize=7.8, color="#2D3748")


def draw_arrow(ax, x1, y1, x2, y2, style="solid", color="#4A5568"):
    ls = "--" if style == "dashed" else "-"
    arrow = patches.FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>,head_length=6,head_width=3.5",
        linestyle=ls,
        linewidth=1.4,
        color=color,
    )
    ax.add_patch(arrow)


def build_pipeline_diagram(output_path="figures/pipeline_function_architecture.png"):
    fig, ax = plt.subplots(figsize=(18, 13))
    ax.set_xlim(0, 18)
    ax.set_ylim(0, 13)
    ax.axis("off")

    ax.text(
        9,
        12.55,
        "Arsitektur Alur Fungsi Preprocessing, Transformasi & Validasi (Color-Coded per Modul)",
        ha="center",
        va="center",
        fontsize=15,
        fontweight="bold",
        color="#1A202C",
    )

    legend_items = [
        ("Data / Output Artifacts", "data"),
        ("src/cleaning.py (Pipeline Utama C1–C2)", "cleaning"),
        ("Alternatif C1–C2 / C5 (kNN & Flag Potential)", "alternative"),
        ("src/transformation.py (C3–C4)", "transformation"),
        ("src/validation.py (Task D)", "validation"),
    ]
    lx = 1.1
    for label, kind in legend_items:
        st = MODULE_COLORS[kind]
        patch = patches.FancyBboxPatch(
            (lx, 11.85), 0.35, 0.28,
            boxstyle="round,pad=0.01,rounding_size=0.05",
            facecolor=st["face"], edgecolor=st["edge"], linewidth=1.5
        )
        ax.add_patch(patch)
        ax.text(lx + 0.45, 11.99, label, va="center", fontsize=9, fontweight="bold", color="#2D3748")
        lx += 3.35

    w_main, h_main = 4.3, 0.78
    x_main = 4.5
    x_alt = 10.6
    x_right = 15.2

    draw_node(ax, x_main, 11.0, w_main, h_main, "data/hotels.csv (Raw)", "119.390 baris × 32 kolom", "data")
    draw_node(ax, x_main, 9.9, w_main, h_main, "handle_missing_company(df)", "Isi missing company dengan 0", "cleaning")
    draw_node(ax, x_main, 8.8, w_main, h_main, "handle_missing_agent(df)", "Isi 0 jika company!=0, else modus", "cleaning")
    draw_node(ax, x_main, 7.7, w_main, h_main, "handle_missing_country_knn(df)", "Imputasi kNN (KNeighborsClassifier)", "cleaning")
    draw_node(ax, x_main, 6.6, w_main, h_main, "handle_missing_children_drop(df)", "Hapus 4 baris missing children", "cleaning")
    draw_node(ax, x_main, 5.5, w_main, h_main, "handle_duplicates(df)", "Hapus exact & resolve potential dups", "cleaning")
    draw_node(ax, x_main, 4.4, w_main, h_main, "handle_invalid_values(df)", "Hapus adr<0, 0-tamu, 0-malam", "cleaning")
    draw_node(ax, x_main, 3.3, w_main, h_main, "handle_inconsistent_categories(df)", "meal Undefined->SC, country CN->CHN", "cleaning")
    draw_node(ax, x_main, 2.2, w_main, h_main, "handle_incorrect_dtypes(df)", "children->Int64, agent/company->object", "cleaning")
    draw_node(ax, x_main, 1.1, w_main, h_main, "handle_outliers(df)", "Flag potential_error (ambang domain)", "cleaning")

    ys_main = [11.0, 9.9, 8.8, 7.7, 6.6, 5.5, 4.4, 3.3, 2.2, 1.1]
    for i in range(len(ys_main) - 1):
        draw_arrow(ax, x_main, ys_main[i] - h_main / 2, x_main, ys_main[i + 1] + h_main / 2)

    draw_node(ax, x_alt, 7.7, 4.0, h_main, "handle_missing_country(df)", "Alternatif C1/C5: Modus per market_segment", "alternative")
    draw_node(ax, x_alt, 6.6, 4.0, h_main, "handle_missing_children_knn(df)", "Alternatif C1/C5: KNeighborsRegressor", "alternative")
    draw_node(ax, x_alt, 5.5, 4.0, h_main, "handle_duplicates_flag_potential(df)", "Alternatif C2/C5: Flag potential_duplicate", "alternative")

    draw_arrow(ax, x_main + w_main / 2, 8.8, x_alt - 2.0, 7.7, style="dashed", color="#DD6B20")
    draw_arrow(ax, x_alt, 7.7 - h_main / 2, x_alt, 6.6 + h_main / 2, style="dashed", color="#DD6B20")
    draw_arrow(ax, x_alt, 6.6 - h_main / 2, x_alt, 5.5 + h_main / 2, style="dashed", color="#DD6B20")
    draw_arrow(ax, x_alt - 2.0, 5.5, x_main + w_main / 2, 4.4, style="dashed", color="#DD6B20")

    draw_node(ax, x_right, 10.6, 4.3, h_main, "data/H1.csv + data/H2.csv", "Resort (40.060) & City (79.330)", "data")
    draw_node(ax, x_right, 9.3, 4.3, h_main, "integrate_h1_h2(h1, h2, cols)", "Samakan skema & gabungkan H1+H2", "transformation")
    draw_arrow(ax, x_right, 10.6 - h_main / 2, x_right, 9.3 + h_main / 2, color="#2F855A")

    draw_node(ax, x_right, 7.4, 4.3, h_main, "feature_construction(df)", "total_guests, total_nights, est_revenue", "transformation")
    draw_node(ax, x_right, 6.1, 4.3, h_main, "date_time_transformation(df)", "arrival_date, quarter, month, day_name", "transformation")
    draw_node(ax, x_right, 4.8, 4.3, h_main, "hotels_processed.csv", "79.898 baris × 42 kolom siap EDA", "data")

    draw_arrow(ax, x_main + w_main / 2, 1.1, x_right - 2.15, 7.4, color="#2F855A")
    draw_arrow(ax, x_right, 7.4 - h_main / 2, x_right, 6.1 + h_main / 2, color="#2F855A")
    draw_arrow(ax, x_right, 6.1 - h_main / 2, x_right, 4.8 + h_main / 2, color="#2F855A")

    draw_node(ax, x_right, 3.2, 4.3, h_main, "run_all_validations(...)", "12 cek PASS/FAIL -> validation_results.csv", "validation")
    draw_node(ax, x_right, 1.9, 4.3, h_main, "compare_quality_before_after(...)", "5 indikator -> quality_comparison.csv", "validation")

    draw_arrow(ax, x_right, 4.8 - h_main / 2, x_right, 3.2 + h_main / 2, color="#6B46C1")
    draw_arrow(ax, x_right, 3.2 - h_main / 2, x_right, 1.9 + h_main / 2, color="#6B46C1")
    draw_arrow(ax, x_right - 2.15, 9.3, x_right - 2.15, 3.2, style="dashed", color="#6B46C1")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    build_pipeline_diagram()
