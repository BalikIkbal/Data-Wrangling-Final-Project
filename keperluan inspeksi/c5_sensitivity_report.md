# C5 — Sensitivity Analysis Report

## Ringkasan Statistik Skenario A vs. Skenario B

| Skenario                                       |   Jumlah Baris |   Cancellation Rate (%) |   Cancel Rate City (%) |   Cancel Rate Resort (%) |   Rata-rata ADR |   Max ADR |   Rata-rata Lead Time |   Rata-rata Est. Revenue |
|:-----------------------------------------------|---------------:|------------------------:|-----------------------:|-------------------------:|----------------:|----------:|----------------------:|-------------------------:|
| A: Utama (kNN Country + Hapus Potential)       |          79898 |                   27.51 |                  29.62 |                    24.09 |          108.84 |      5400 |                 78.39 |                   404.99 |
| B: Alternatif (Modus Country + Flag Potential) |          86618 |                   27.69 |                  30.21 |                    23.72 |          107.25 |      5400 |                 80.31 |                   397.7  |

## Interpretasi & Keputusan Akhir

- **Skenario A (Utama):** kNN imputation (`country`) + drop 4 `children` + selesaikan potential duplicates (`is_canceled == 0`).
- **Skenario B (Alternatif):** Modus per `market_segment` (`country`) + kNN (`children`) + pertahankan potential duplicates dengan flag `potential_duplicate`.
