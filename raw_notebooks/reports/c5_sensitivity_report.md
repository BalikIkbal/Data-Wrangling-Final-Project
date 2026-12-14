# C5 — Sensitivity Analysis Report

## Ringkasan Statistik Skenario A vs. Skenario B

| Skenario                                       |   Jumlah Baris |   Cancellation Rate (%) |   Cancel Rate City (%) |   Cancel Rate Resort (%) |   Rata-rata ADR |   Max ADR |   Rata-rata Lead Time |   Rata-rata Est. Revenue |
|:-----------------------------------------------|---------------:|------------------------:|-----------------------:|-------------------------:|----------------:|----------:|----------------------:|-------------------------:|
| A: Utama (kNN Country + Hapus Potential)       |          79902 |                   27.51 |                  29.63 |                    24.09 |          108.84 |      5400 |                 78.38 |                   404.97 |
| B: Alternatif (Modus Country + Flag Potential) |          86614 |                   27.69 |                  30.2  |                    23.72 |          107.26 |      5400 |                 80.31 |                   397.71 |

## Interpretasi & Keputusan Akhir

- **Skenario A (Utama):** kNN imputation (`country`) + drop 4 `children` + selesaikan potential duplicates (`is_canceled == 0`).
- **Skenario B (Alternatif):** Modus per `market_segment` (`country`) + kNN (`children`) + pertahankan potential duplicates dengan flag `potential_duplicate`.
