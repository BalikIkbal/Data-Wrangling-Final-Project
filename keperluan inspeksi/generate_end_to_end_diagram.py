import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches


STAGE_COLORS = {
    "raw": {"face": "#EDF2F7", "edge": "#4A5568", "badge": "#4A5568", "text": "#1A202C"},
    "task_a": {"face": "#EBF8FF", "edge": "#2B6CB0", "badge": "#2B6CB0", "text": "#1A365D"},
    "task_b": {"face": "#FFFBEB", "edge": "#D69E2E", "badge": "#B7791F", "text": "#744210"},
    "task_c": {"face": "#F0FFF4", "edge": "#2F855A", "badge": "#2F855A", "text": "#1C4532"},
    "task_c5": {"face": "#FFFAF0", "edge": "#DD6B20", "badge": "#C05621", "text": "#7B341E"},
    "task_d": {"face": "#FAF5FF", "edge": "#6B46C1", "badge": "#6B46C1", "text": "#322659"},
    "task_e": {"face": "#FFF5F5", "edge": "#C53030", "badge": "#C53030", "text": "#742A2A"},
}


def draw_stage_box(ax, x, y, w, h, title, body_lines, output_text, kind):
    st = STAGE_COLORS[kind]
    box = patches.FancyBboxPatch(
        (x - w / 2, y - h / 2),
        w,
        h,
        boxstyle="round,pad=0.03,rounding_size=0.14",
        facecolor=st["face"],
        edgecolor=st["edge"],
        linewidth=2.0,
    )
    ax.add_patch(box)

    header_h = 0.52
    header = patches.FancyBboxPatch(
        (x - w / 2, y + h / 2 - header_h),
        w,
        header_h,
        boxstyle="round,pad=0.03,rounding_size=0.14",
        facecolor=st["badge"],
        edgecolor=st["edge"],
        linewidth=1.5,
    )
    ax.add_patch(header)
    ax.text(
        x,
        y + h / 2 - header_h / 2,
        title,
        ha="center",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color="white",
    )

    body_text = "\n".join(body_lines)
    ax.text(
        x,
        y + 0.1,
        body_text,
        ha="center",
        va="center",
        fontsize=8.2,
        linespacing=1.4,
        color=st["text"],
    )

    ax.text(
        x,
        y - h / 2 + 0.34,
        f"Output: {output_text}",
        ha="center",
        va="center",
        fontsize=7.8,
        fontweight="bold",
        color=st["edge"],
    )


def draw_arrow(ax, x1, y1, x2, y2, style="solid", color="#4A5568", rad=0.0):
    ls = "--" if style == "dashed" else "-"
    conn = f"arc3,rad={rad}" if rad != 0.0 else "arc3,rad=0.0"
    arrow = patches.FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4",
        connectionstyle=conn,
        linestyle=ls,
        linewidth=1.6,
        color=color,
    )
    ax.add_patch(arrow)


def build_end_to_end_diagram(output_path="figures/project_end_to_end_pipeline.png"):
    fig, ax = plt.subplots(figsize=(20, 10))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 10)
    ax.axis("off")

    ax.text(
        10,
        9.45,
        "Alur Pipeline End-to-End Proyek Data Wrangling (Task A → Task E)",
        ha="center",
        va="center",
        fontsize=16,
        fontweight="bold",
        color="#1A202C",
    )
    ax.text(
        10,
        9.02,
        "Menunjukkan proses utama setiap tahap, interaksi antar-tahap, serta artefak data/laporan yang dihasilkan",
        ha="center",
        va="center",
        fontsize=10.5,
        color="#4A5568",
    )

    y_top = 6.55
    y_bot = 2.35
    w_box = 3.25
    h_box = 2.55

    xs_top = [2.0, 5.9, 9.8, 13.7, 17.6]

    draw_stage_box(
        ax, xs_top[0], y_top, w_box, h_box,
        "0. Data Mentah",
        [
            "• data/H1.csv (40.060 baris)",
            "• data/H2.csv (79.330 baris)",
            "• data/hotels.csv (119.390 × 32)",
            "• Sumber asli dijaga utuh",
        ],
        "Dataset mentah siap audit",
        "raw",
    )

    draw_stage_box(
        ax, xs_top[1], y_top, w_box, h_box,
        "Task A: Data Understanding",
        [
            "• Profil dimensi, tipe & relasi",
            "• Cek kesesuaian H1, H2, hotels",
            "• Rumuskan 3 pertanyaan analitik",
            "• Susun kamus data variabel",
        ],
        "Hotel_Data_Dictionary.xlsx",
        "task_a",
    )

    draw_stage_box(
        ax, xs_top[2], y_top, w_box, h_box,
        "Task B: Quality Assessment",
        [
            "• Audit missing (MAR vs MCAR)",
            "• Cek exact & potential dups",
            "• Audit invalid, kategori & outlier",
            "• Hitung 5 indikator awal",
        ],
        "quality_issue_log.csv\n& quality_indicators_before.csv",
        "task_b",
    )

    draw_stage_box(
        ax, xs_top[3], y_top, w_box, h_box,
        "Task C1–C2: Cleaning",
        [
            "• Isi company/agent=0, country=kNN",
            "• Drop 4 children, invalid & exact dups",
            "• Standarisasi meal->SC, CN->CHN",
            "• Flag outlier (potential_error)",
        ],
        "hotel_cleaned.csv\n(src/cleaning.py)",
        "task_c",
    )

    draw_stage_box(
        ax, xs_top[4], y_top, w_box, h_box,
        "Task C3–C4: Transformasi",
        [
            "• 8 fitur baru (total_nights, dll.)",
            "• Transformasi tanggal kedatangan",
            "• Agregasi & ranking segmen",
            "• Verifikasi integrasi H1 + H2",
        ],
        "hotels_processed.csv\n(79.898 × 42, src/transformation.py)",
        "task_c",
    )

    x_c5, x_d, x_e = 6.2, 11.4, 16.6
    draw_stage_box(
        ax, x_c5, y_bot, 3.6, h_box,
        "Task C5: Sensitivity Analysis",
        [
            "• Bandingkan Utama (kNN Country +",
            "  Hapus Potential) vs Alternatif",
            "  (Modus Country + Flag Potential)",
            "• Ukur efek ke Cancel Rate & ADR",
        ],
        "c5_sensitivity_summary.csv\n& c5_sensitivity_report.md",
        "task_c5",
    )

    draw_stage_box(
        ax, x_d, y_bot, 3.6, h_box,
        "Task D: Validation & Quality",
        [
            "• Jalankan 12 cek otomatis",
            "  (PASS/FAIL via src/validation.py)",
            "• Bandingkan 5 skor kualitas",
            "  sebelum vs sesudah cleaning",
        ],
        "validation_results.csv\n& quality_comparison.csv",
        "task_d",
    )

    draw_stage_box(
        ax, x_e, y_bot, 3.6, h_box,
        "Task E: EDA & Interpretasi",
        [
            "• Jawab 3 pertanyaan Task A",
            "• Buat 4 grafik & 2 tabel ringkasan",
            "• Evaluasi dampak preprocessing",
            "• Dokumentasi limitasi & bias",
        ],
        "figures/eda_1..4.png\n& reports/final_report.md",
        "task_e",
    )

    for i in range(len(xs_top) - 1):
        draw_arrow(
            ax,
            xs_top[i] + w_box / 2,
            y_top,
            xs_top[i + 1] - w_box / 2,
            y_top,
            color="#2D3748",
        )

    draw_arrow(ax, xs_top[3], y_top - h_box / 2, x_c5 + 0.6, y_bot + h_box / 2, style="dashed", color="#C05621", rad=0.15)
    draw_arrow(ax, xs_top[4] - 0.5, y_top - h_box / 2, x_d + 0.4, y_bot + h_box / 2, color="#2F855A")
    draw_arrow(ax, xs_top[2], y_top - h_box / 2, x_d - 0.6, y_bot + h_box / 2, style="dashed", color="#B7791F", rad=-0.12)
    draw_arrow(ax, x_c5 + 1.8, y_bot - 0.3, x_e - 1.8, y_bot - 0.3, style="dashed", color="#C05621", rad=0.18)
    draw_arrow(ax, x_d + 1.8, y_bot, x_e - 1.8, y_bot, color="#6B46C1")
    draw_arrow(ax, xs_top[4] + 0.4, y_top - h_box / 2, x_e + 0.3, y_bot + h_box / 2, color="#2F855A")

    ax.text(
        10,
        0.55,
        "Garis solid = aliran utama data/pipeline   |   Garis putus-putus = umpan balik/referensi (issue_log, baseline kualitas, & hasil C5)",
        ha="center",
        va="center",
        fontsize=9,
        style="italic",
        color="#4A5568",
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    build_end_to_end_diagram()
