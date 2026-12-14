# Final Project Report — Hotel Bookings Data Wrangling (Task A–E)

**Mata Kuliah:** Teknik Sampling dan Data Wrangling (ITS)  
**Anggota:** Iqbal Muhammad Rasyad (`5052251023`) & Muhamad Zulfikar Ali B.A.S (`5052251008`)  
**Dataset:** Hotel Bookings (`data/hotels.csv` — `119.390` baris × `32` kolom, gabungan `H1.csv` Resort Hotel `40.060` baris dan `H2.csv` City Hotel `79.330` baris)

---

## 1. Ringkasan Alur Kerja (Task A → Task E)

| Tahap | Notebook Utama | Tujuan Utama | Output Kunci |
|---|---|---|---|
| **Task A** | `notebooks/01_data_understanding.ipynb` | Memahami struktur `H1`, `H2`, `hotels`, kamus data, dan merumuskan 3 pertanyaan analitik | `Hotel_Data_Dictionary.xlsx`, 3 pertanyaan analitik |
| **Task B** | `notebooks/02_quality_assessment.ipynb` | Mengaudit 6+ kategori kualitas data, membedakan error vs. observasi valid, dan menghitung 5 indikator awal | `reports/quality_issue_log.csv`, `reports/quality_indicators_before.csv` |
| **Task C** | `notebooks/03_cleaning_transformation.ipynb` | Membersihkan data (C1–C2), membuat fitur turunan (C3), mengintegrasikan `H1+H2` (C4), dan uji sensitivitas (C5) | `src/cleaning.py`, `src/transformation.py`, `data/processed/hotels_processed.csv`, `reports/c5_sensitivity_summary.csv` |
| **Task D** | `notebooks/04_validation_eda.ipynb` | Menjalankan 12 pemeriksaan validasi otomatis (`PASS/FAIL`) dan membandingkan kualitas data sebelum vs. sesudah | `src/validation.py`, `reports/validation_results.csv`, `reports/quality_comparison.csv` |
| **Task E** | `notebooks/04_validation_eda.ipynb` | Menjawab 3 pertanyaan analitik dari data bersih, mengevaluasi dampak preprocessing, dan mencatat keterbatasan | 4 grafik EDA (`figures/eda_*.png`), 2 tabel ringkasan, temuan & bias |

---

## 2. Task A — Pertanyaan Analitik & Pendekatan
Kami merumuskan 3 pertanyaan analitik berbasis kebutuhan bisnis perhotelan:
1. **Q1 (Pembatalan & Lead Time):** Bagaimana perbedaan tingkat pembatalan (`is_canceled`) dan `lead_time` antara `City Hotel` dan `Resort Hotel` di setiap `market_segment` dan `deposit_type`?
2. **Q2 (Musiman, Lama Menginap & Pendapatan):** Bagaimana pola bulanan/kuartalan (`arrival_month_number`, `arrival_quarter`), `total_nights`, dan estimasi pendapatan terealisasi (`estimated_revenue` saat `is_canceled == 0`) berbeda antar tipe hotel?
3. **Q3 (Negara Asal & Tipe Pelanggan):** Negara asal (`country`) dan kelompok `customer_type` mana yang menyumbang pemesanan dan pendapatan tertinggi, serta bagaimana tingkat pembatalannya?

---

## 3. Task B — Temuan Kualitas Data & Bukti
Audit pada `119.390` baris menghasilkan skor awal: **Completeness `96,61%`**, **Uniqueness `73,20%`**, **Validity `99,31%`**, **Consistency `97,95%`**, dan **Data Type Conformity `50,00%`** (`16/32` kolom).

- **Missing Values:** `company` (`112.593` / `94,31%`) dan `agent` (`16.340` / `13,69%`) berpola **MAR** (berkorelasi negatif—booking lewat company tidak memakai agent dan sebaliknya). `country` (`488` / `0,41%`) dan `children` (`4` / `0,003%`) berpola **MCAR**.
- **Duplicates:** `31.994` baris exact duplicates (`26,80%`), paling tinggi di `Transient-Party` (`53,32%`) dan `Contract` (`22,99%`) karena tidak ada `booking_id` unik. Terdapat juga `4.887` baris potential duplicates.
- **Invalid & Logical Issues:** `1` baris `adr = -6,38`, `180` baris total tamu `= 0`, `715` baris total malam `= 0`, dan `223` baris `adults = 0` saat `children + babies > 0`.
- **Inconsistent Categories & Types:** `meal = 'Undefined'` (`1.169`), `market_segment = 'Undefined'` (`2`), `distribution_channel = 'Undefined'` (`5`), dan kode negara 2 huruf `'CN'` (`1.279`).
- **Outliers (Error vs. Valid):** `adr = 5400,0` dan tamu ekstrem (`adults = 55`, `children = 10`, `babies = 10`) terindikasi error; sedangkan `stays_in_week_nights` (maks `50`), `lead_time` (maks `737`), dan `days_in_waiting_list` (maks `391`, selalu `<= lead_time`) merupakan observasi alami yang valid.

---

## 4. Task C — Keputusan Akhir, Alasan, dan Dampak ke Data

### Ringkasan Keputusan & Justifikasi
1. **`company` & `agent` (`handle_missing_company`, `handle_missing_agent`):** `company` diisi `0`; `agent` diisi `0` jika memakai `company != 0`, selainnya diisi modus `agent`. Alasannya: missing pada keduanya menunjukkan jalur pemesanan yang saling menggantikan.
2. **`country` (`handle_missing_country_knn` vs. `handle_missing_country`):** Dipilih imputasi **kNN (`KNeighborsClassifier`)** menggunakan 9 fitur pemesanan agar prediksi negara lebih kontekstual dibanding hanya mengisi modus per `market_segment` (yang tetap disimpan sebagai pembanding).
3. **`children` (`handle_missing_children_drop` vs. `_knn`):** Setelah dibandingkan dengan kNN, keduanya memberi hasil identik; `4` baris missing dihapus agar tidak membuat asumsi tanpa bukti.
4. **Duplicates (`handle_duplicates` vs. `handle_duplicates_flag_potential`):** Exact duplicates **selalu dihapus** (`drop_duplicates(keep='first')`). Pada pipeline utama, potential duplicates diselesaikan dengan memprioritaskan `is_canceled == 0` lalu `booking_changes` tertinggi (mengasumsikan baris ganda adalah pembaruan reservasi).
5. **Invalid Values (`handle_invalid_values`):** Baris `adr < 0`, total tamu `= 0`, dan total malam `= 0` dihapus karena jumlahnya sangat kecil dan tidak ada dasar asumsi untuk imputasi. Baris `adults = 0` dengan anak/bayi (`223` baris) dipertahankan karena belum ada bukti aturan operasional hotel.
6. **Kategori & Tipe Data (`handle_inconsistent_categories`, `handle_incorrect_dtypes`):** `meal = 'Undefined'` diubah ke `'SC'` (setara menurut metadata), `'CN'` diubah ke `'CHN'`, sedangkan `'Undefined'` di `market_segment`/`distribution_channel` dibiarkan. `children` diubah ke `Int64`; `agent` dan `company` ke `object`.
7. **Outliers (`handle_outliers`):** Semua baris dipertahankan dan diberi flag `potential_error` menggunakan ambang batas domain (`adr > 5000`, `adults > 10`, `children > 5`, `babies > 5`), **bukan IQR**, karena kolom diskrit `adults`/`children`/`babies` memiliki `IQR = 0` yang sebelumnya menandai booking normal (seperti `1` dewasa atau `1` anak) sebagai error.
8. **Transformasi & Integrasi (`feature_construction`, `date_time_transformation`, `integrate_h1_h2`):** Menambah 8 fitur (`total_guests`, `total_nights`, `total_stay_days`, `estimated_revenue`, `arrival_month_number`, `arrival_date`, `arrival_quarter`, `arrival_day_name`) dan memverifikasi bahwa `H1` + `H2` identik secara struktur dengan `hotels.csv`.

### Dampak Keputusan di C5 (Sensitivity Analysis — `reports/c5_sensitivity_summary.csv`)
| Skenario | Jumlah Baris | Cancel Rate (%) | City (%) | Resort (%) | Mean ADR | Mean Lead Time | Mean Est. Revenue |
|---|---:|---:|---:|---:|---:|---:|---:|
| **A: Utama (kNN Country + Hapus Potential)** | `79.898` | `27,51%` | `29,62%` | `24,09%` | `108,85` | `78,39` | `404,99` |
| **B: Alternatif (Modus Country + Flag Potential)** | `86.618` | `27,69%` | `30,21%` | `23,72%` | `107,25` | `80,30` | `397,70` |

**Insight Penting:** Karena kedua skenario sama-sama menghapus exact duplicates, perbedaan antara Skenario A dan B pada tingkat pembatalan relatif kecil (`27,51%` vs. `27,69%`), sedangkan pada data mentah (sebelum penghapusan exact duplicates) tingkat pembatalan jauh lebih tinggi (`~37,26%`).

---

## 5. Task D — Validasi Otomatis & Peningkatan Kualitas Data

Dari 12 pemeriksaan di `src/validation.py` (`reports/validation_results.csv`):
- **11 `PASS`**, **1 `FAIL` (`VAL-08`: 1 baris subset duplicate)**.
  - *Mengapa muncul 1 baris pada `VAL-08`?* Karena `handle_inconsistent_categories` mengubah `country = 'CN'` → `'CHN'` **setelah** `handle_duplicates` dijalankan, sehingga ada 1 baris `'CN'` yang setelah menjadi `'CHN'` cocok dengan baris `'CHN'` lain pada 13 kolom kunci. Ini merupakan temuan validasi yang berguna jika urutan `handle_inconsistent_categories` ingin dipindah sebelum `handle_duplicates` di iterasi berikutnya.
- **Perbandingan Sebelum vs. Sesudah (`reports/quality_comparison.csv`):**
  - Completeness: `96,61%` → **`100,0%`** (`+3,39%`)
  - Uniqueness: `73,20%` → **`100,0%`** (`+26,80%`)
  - Validity: `99,31%` → **`100,0%`** (`+0,69%`)
  - Consistency: `97,95%` → **`100,0%`** (`79.897/79.898` baris, `+2,05%`)
  - Data Type Conformity: `50,00%` → **`100,0%`** (`42/42` kolom, `+50,00%`)

---

## 6. Task E — Ringkasan Jawaban Analitik & Keterbatasan
- **Q1:** `Online TA` mendominasi volume dan tingkat pembatalan; pemesanan yang batal (`is_canceled == 1`) memiliki `lead_time` jauh lebih panjang dibanding yang terealisasi.
- **Q2:** Volume dan pendapatan terealisasi mencapai puncak pada Q3 (Juli–Agustus), dengan `Resort Hotel` memiliki durasi menginap rata-rata lebih panjang.
- **Q3:** `PRT` dan negara Eropa Barat (`GBR`, `FRA`, `ESP`, `DEU`) serta segmen `Transient` menjadi kontributor utama pemesanan dan pendapatan.
- **Keterbatasan & Bias:** (1) Ketiadaan `booking_id` berisiko mengurangi sebagian multi-room booking saat exact duplicates dihapus, serta prioritas `is_canceled == 0` sedikit menurunkan angka pembatalan; (2) imputasi `country` dengan kNN bergantung pada kemiripan fitur pemesanan dan sedikit menguatkan negara mayoritas (`PRT`); (3) `estimated_revenue` wajib difilter ke `is_canceled == 0` untuk menghitung pendapatan aktual.
