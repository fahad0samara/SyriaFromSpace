# CHIRPS v3 extreme monthly pixel recurrence (2001-10 to 2025-04)

A pixelwise recurrence screen was run over the 168 monthly CHIRPS v3 rasters clipped to Syria's COD-AB analytical footprint. The screen identifies grid cells whose monthly totals exceed chosen high-value thresholds; it is a diagnostic, not a gauge validation, physical plausibility judgement, or data correction.

| Monthly threshold | Cells ever crossing | Cells crossing in >=2 months | >=3 months | >=5 months | >=10 months | pixel-months |
|---:|---:|---:|---:|---:|---:|---:|
| 300 mm | 531 | 341 | 314 | 267 | 193 | 4,565 |
| 400 mm | 324 | 219 | 194 | 153 | 53 | 1,667 |
| 500 mm | 206 | 122 | 82 | 48 | 6 | 633 |
| 600 mm | 131 | 38 | 13 | 6 | 2 | 209 |
| 700 mm | 82 | 8 | 2 | 1 | 0 | 95 |
| 800 mm | 17 | 0 | 0 | 0 | 0 | 17 |
| 900 mm | 4 | 0 | 0 | 0 | 0 | 4 |
| 1,000 mm | 1 | 0 | 0 | 0 | 0 | 1 |

At >=500 mm, 206 cells were identified, contributing 633 pixel-months; 122 cells crossed the threshold at least twice, 48 at least five times, and six at least ten times. The highest cell (36.2250 E, 35.3250 N) reached 1,027.5 mm and crossed 500 mm in 16 monthly rasters. Its neighboring grid cell also showed a high maximum (987.6 mm) and 16 threshold crossings. Other maxima are concentrated in the western/coastal portion of the study footprint, but recurrence is not proof that estimates are accurate: the pattern may reflect precipitation gradients, algorithm behavior, grid characteristics, or combinations thereof.

Spatial map: `outputs/figures/chirps_extreme_pixel_recurrence_500mm.png`. Tables: `chirps_extreme_pixel_recurrence_thresholds.csv`, `chirps_extreme_pixel_recurrence_top30.csv`, and `chirps_extreme_pixel_spatial_records.csv`; the latter list pixel coordinates and recurrence. Raw monthly values were not altered. Thresholds are screening choices and should not be treated as climatological return levels.
