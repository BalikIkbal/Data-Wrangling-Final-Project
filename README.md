# Hotel Bookings Data Wrangling — Final Project TSDW

**Mata Kuliah:** Teknik Sampling dan Data Wrangling (ITS)  
**Anggota Kelompok:**
- **Iqbal Muhammad Rasyad** (`5052251023`)
- **Muhamad Zulfikar Ali B.A.S** (`5052251008`)

**Publikasi Kaggle:** `[Link Kaggle Notebook — tambahkan URL publik setelah diunggah dari notebooks/05_kaggle_publication.ipynb]`  
**Repositori GitHub:** [BalikIkbal/Data-Wrangling-Final-Project](https://github.com/BalikIkbal/Data-Wrangling-Final-Project)

---

## 1. Project Objectives

Proyek ini membangun pipeline *data wrangling* end-to-end yang terstruktur, terdokumentasi, dan *reproducible* untuk mengaudit, membersihkan, mentransformasi, memvalidasi, serta menganalisis dataset pemesanan hotel (**Hotel Bookings**).

### Pertanyaan Analitik
1. **Q1 (Pembatalan & Lead Time):** Bagaimana perbedaan tingkat pembatalan (`is_canceled`) dan `lead_time` antara `City Hotel` dan `Resort Hotel` di setiap `market_segment` dan `deposit_type`?
2. **Q2 (Musiman, Lama Menginap & Pendapatan):** Bagaimana pola bulanan/kuartalan (`arrival_month_number`, `arrival_quarter`), `total_nights`, dan estimasi pendapatan terealisasi (`estimated_revenue` saat `is_canceled == 0`) berbeda antar tipe hotel?
3. **Q3 (Negara Asal & Tipe Pelanggan):** Negara asal (`country`) dan kelompok `customer_type` mana yang menyumbang pemesanan dan pendapatan tertinggi, serta bagaimana tingkat pembatalannya?

---

## 2. Dataset Description

Dataset berasal dari catatan pemesanan dua properti hotel di Portugal:
- `data/H1.csv`: **Resort Hotel** (`40.060` baris × `31` kolom)
- `data/H2.csv`: **City Hotel** (`79.330` baris × `31` kolom)
- `data/hotels.csv`: Dataset gabungan (`119.390` baris × `32` kolom, dengan tambahan kolom `hotel`)

Setiap baris merepresentasikan satu catatan reservasi beserta informasi waktu pemesanan (`lead_time`), tanggal kedatangan, durasi menginap (`stays_in_weekend_nights`, `stays_in_week_nights`), jumlah tamu (`adults`, `children`, `babies`), kanal pemesanan (`market_segment`, `distribution_channel`, `agent`, `company`), tarif harian rata-rata (`adr`), dan status reservasi (`is_canceled`, `reservation_status`).

---

## 3. Methodology (Task A → Task E)

1. **Task A — Data Understanding (`notebooks/01_data_understanding.ipynb`):**  
   Eksplorasi skema `H1.csv`, `H2.csv`, dan `hotels.csv`, penyusunan kamus data (`Hotel_Data_Dictionary.xlsx`), serta perumusan 3 pertanyaan analitik (`Q1`–`Q3`).
2. **Task B — Data Quality Assessment (`notebooks/02_quality_assessment.ipynb`):**  
   Audit kualitas data pada 6 kategori masalah (`16` temuan di `reports/quality_issue_log.csv`), pemisahan outlier error vs. observasi alami yang valid, dan pengukuran 5 indikator kualitas awal (`reports/quality_indicators_before.csv`).
3. **Task C — Cleaning, Transformation, Integration & Sensitivity Analysis (`notebooks/03_cleaning_transformation.ipynb`):**  
   - **Missing Values:** `company` diisi `0`; `agent` diisi `0` jika `company != 0` selainnya modus; `country` (`488` missing) diimputasi dengan **kNN (`KNeighborsClassifier`, 9 fitur)** (`handle_missing_country_knn`); `children` (`4` missing) dihapus (`handle_missing_children_drop`, identik dengan hasil kNN).
   - **Standarisasi & Kategori:** `meal = 'Undefined'` → `'SC'`, `country = 'CN'` → `'CHN'` (`handle_inconsistent_categories` dijalankan sebelum deduplikasi), `children` → `Int64`, `agent`/`company` → `object`.
   - **Duplicates:** `31.994` exact duplicates dihapus; `4.887` potential duplicates diselesaikan dengan memprioritaskan `is_canceled == 0` lalu `booking_changes` tertinggi (`handle_duplicates`).
   - **Invalid & Outliers:** Baris `adr < 0`, `total_guests == 0`, dan `total_nights == 0` dihapus; `adults == 0` dengan anak/bayi (`223` baris) dipertahankan; outlier domain (`adr > 5000`, `adults > 10`, `children > 5`, `babies > 5`) ditandai dengan flag `potential_error` tanpa menghapus baris.
   - **Feature Construction & Integration:** Penambahan 8 fitur turunan (`total_guests`, `total_nights`, `total_stay_days`, `estimated_revenue`, `arrival_month_number`, `arrival_date`, `arrival_quarter`, `arrival_day_name`) serta verifikasi integrasi `H1 + H2 == hotels.csv`.
   - **Sensitivity Analysis (C5):** Membandingkan **Skenario A (Pipeline Utama)** vs. **Skenario B (Pipeline Alternatif: modus `country`, kNN `children`, flag potential duplicates)**.
4. **Task D — Automated Validation (`notebooks/04_validation_eda.ipynb`, `src/validation.py`):**  
   Menjalankan 12 pemeriksaan otomatis (`VAL-01` s.d. `VAL-12`) dan perbandingan kualitas data sebelum vs. sesudah preprocessing (`reports/quality_comparison.csv`).
5. **Task E — Exploratory Data Analysis & Kaggle Publication (`notebooks/04_validation_eda.ipynb`, `notebooks/05_kaggle_publication.ipynb`):**  
   Menjawab `Q1`–`Q3` menggunakan data bersih, mengevaluasi dampak preprocessing, dan mendokumentasikan keterbatasan serta bias.

---

## 4. Key Findings

- **Validasi Otomatis (`12/12 PASS`):** Seluruh 12 aturan validasi (`VAL-01` s.d. `VAL-12`) berstatus **`PASS`** (`0` exact duplicates, `0` subset duplicates) setelah `handle_inconsistent_categories` diposisikan sebelum `handle_duplicates`.
- **Peningkatan Kualitas Data (`reports/quality_comparison.csv`):**
  - Completeness: `96,61%` → **`100,0%`** (`+3,39%`)
  - Uniqueness: `73,20%` → **`100,0%`** (`+26,80%`)
  - Validity: `99,31%` → **`100,0%`** (`+0,69%`)
  - Consistency: `97,95%` → **`100,0%`** (`79.897/79.898` baris, `+2,05%`)
  - Data Type Conformity: `50,00%` → **`100,0%`** (`42/42` kolom, `+50,00%`)
- **Sensitivitas Preprocessing (`keperluan inspeksi/c5_sensitivity_summary.csv`):**  
  Penghapusan exact duplicates menurunkan tingkat pembatalan dari `37,04%` (`119.390` baris mentah) menjadi **`27,51%`** pada Skenario A (`79.898` baris) dan **`27,69%`** pada Skenario B (`86.618` baris).
- **Temuan Analitik (`Q1`–`Q3`):**
  - **Q1:** `Online TA` mendominasi volume dan pembatalan; pemesanan yang dibatalkan memiliki `lead_time` jauh lebih panjang dibanding yang terealisasi.
  - **Q2:** Volume dan pendapatan terealisasi mencapai puncak pada **Q3 (Juli–Agustus)**, dengan `Resort Hotel` memiliki rata-rata lama menginap lebih panjang.
  - **Q3:** `PRT` dan negara Eropa Barat (`GBR`, `FRA`, `ESP`, `DEU`) serta segmen `Transient` merupakan kontributor terbesar pemesanan dan pendapatan.
- **Keterbatasan:** Ketiadaan `booking_id` berisiko menghapus sebagian *multi-room group booking* saat deduplikasi; prioritas `is_canceled == 0` sedikit menurunkan angka pembatalan; imputasi kNN `country` sedikit menguatkan kelas mayoritas (`PRT`).

---

## 5. Repository Structure

```text
Data-Wrangling-Final-Project/
├── data/
│   ├── H1.csv
│   ├── H2.csv
│   ├── hotels.csv
│   ├── readme.md
│   ├── hotel_bookings.png
│   └── processed/
│       ├── hotel_cleaned.csv
│       └── hotels_processed.csv
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_quality_assessment.ipynb
│   ├── 03_cleaning_transformation.ipynb
│   ├── 04_validation_eda.ipynb
│   └── 05_kaggle_publication.ipynb
├── raw_notebooks/                    # Notebook kerja awal per Task (A–E)
│   ├── Task A.ipynb
│   ├── Task B.ipynb
│   ├── Task C.ipynb
│   ├── Task D.ipynb
│   ├── Task E.ipynb
│   ├── Hotel_Data_Dictionary.xlsx
│   ├── data/processed/
│   ├── figures/
│   └── reports/
├── src/
│   ├── __init__.py
│   ├── cleaning.py
│   ├── transformation.py
│   └── validation.py
├── reports/
│   ├── quality_issue_log.csv
│   ├── quality_indicators_before.csv
│   ├── quality_comparison.csv
│   ├── validation_results.csv
│   └── final_report.md
├── figures/
│   ├── eda_1_cancel_rate_by_segment.png
│   ├── eda_2_lead_time_vs_cancellation.png
│   ├── eda_3_monthly_seasonality_revenue.png
│   └── eda_4_top_countries.png
├── keperluan inspeksi/               # File analisis tambahan, diagram, skrip generator, & arsip backup
├── Final_Project_Instructions.md
├── Hotel_Data_Dictionary.xlsx
├── requirements.txt
└── README.md
```

---

## 6. Reproducibility Instructions

1. **Clone repositori:**
   ```bash
   git clone https://github.com/BalikIkbal/Data-Wrangling-Final-Project.git
   cd Data-Wrangling-Final-Project
   ```
2. **Pasang dependensi:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Jalankan pipeline Python secara langsung:**
   ```python
   from src.transformation import run_full_pipeline
   from src.validation import run_all_validations

   df_clean = run_full_pipeline(
       raw_hotels_path="data/hotels.csv",
       output_path="data/processed/hotels_processed.csv",
       resolve_potential_duplicates=True,
   )
   validation_df = run_all_validations(df_clean)
   print(validation_df[["Check_ID", "Status", "Failed_Count"]])
   ```
4. **Atau jalankan notebook secara berurutan:**  
   `notebooks/01_data_understanding.ipynb` → `02_quality_assessment.ipynb` → `03_cleaning_transformation.ipynb` → `04_validation_eda.ipynb` → `05_kaggle_publication.ipynb`.

---

## 7. Member Contributions

- **Iqbal Muhammad Rasyad (`5052251023`):**  
  Mengerjakan **Task B** (audit kualitas data & penyusunan issue log), **Task C1** (penanganan *missing values*), dan **Task D** (*automated validation* & pengujian *reproducibility*).
- **Muhamad Zulfikar Ali B.A.S (`5052251008`):**  
  Mengerjakan **Task A** (eksplorasi awal & kamus data), **Task C2–C4** (pembersihan lanjutan, konstruksi fitur, integrasi data), dan **Task C5** (analisis sensitivitas).
- **Kontribusi Bersama:**  
  Perancangan ide dan keputusan preprocessing pada **Task C** dirumuskan bersama sebelum dibagi eksekusinya. **Task E** (EDA & analisis akhir) serta penyusunan materi presentasi (PPT/slideshow) dan perekaman video presentasi dikerjakan bersama-sama.

---

## 8. Disclosure of AI-Assisted Tools

Sesuai ketentuan integritas akademik, kami mengungkapkan penggunaan alat bantu AI dalam pengerjaan proyek ini:
- Membantu menstrukturkan folder dan file proyek agar sesuai dengan struktur repositori pada instruksi tugas akhir.
- Membantu memperbaiki ketidakkonsistenan penulisan kode serta merapikan dokumentasi.
- Membantu mengekstrak dan menggabungkan fungsi-fungsi dari notebook (`.ipynb`) ke dalam modul Python terpisah di folder `src/` (`cleaning.py`, `transformation.py`, `validation.py`).
- Membantu menggabungkan seluruh tahapan kerja menjadi satu notebook publikasi siap jalan untuk Kaggle (`notebooks/05_kaggle_publication.ipynb`).

Seluruh keputusan analitik, asumsi preprocessing, interpretasi hasil, dan validasi dipahami serta diverifikasi sepenuhnya oleh kedua anggota kelompok.
