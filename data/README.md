# Data Directory

> **Golden rule:** never edit raw data. The pipeline is `00-raw → 01-interim → 02-processed`.

## Directory layout

| Path | Contents |
|---|---|
| `00-raw/` | Immutable stacked CSVs, one per stat category, produced by `prep_data.py` |
| `01-interim/` | Intermediate merge outputs (currently unused — all merging done in one pass) |
| `02-processed/` | Final analysis-ready files loaded by the notebooks |

## Raw files (`00-raw/`)

Each file covers seasons **2013-14 through 2022-23** and has the
same three base columns plus the stat-specific value column.

| File | Stat | Value column |
|---|---|---|
| `pga_sg_ott_stacked.csv` | Strokes Gained: Off-the-Tee | `sg_ott` (strokes vs. field) |
| `pga_drive_dist_stacked.csv` | Driving Distance | `drive_dist` (yards) |
| `pga_drive_acc_stacked.csv` | Driving Accuracy | `drive_acc` (% fairways hit) |
| `pga_score_avg_stacked.csv` | Scoring Average | `score_avg` (adjusted avg) |
| `pga_earnings_stacked.csv` | Season Earnings | `earnings` (USD) |
| `pga_sg_total_stacked.csv` | Strokes Gained: Total | `sg_total` (strokes vs. field) |
| `pga_gir_stacked.csv` | Greens in Regulation | `gir_pct` (%) |
| `pga_fedex_pts_stacked.csv` | FedEx Cup | `fedex_rank` (points or rank) |

Base columns in every file: `PLAYER_ID`, `PLAYER`, `season` (e.g. `2022-23`).

## Processed files (`02-processed/`)

### `pga_tour_cleaned.csv`

1,882 player-season records after inner-merging all stats and applying
a 20-round minimum filter.

| Column | Type | Description |
|---|---|---|
| `player_id` | int | PGA Tour numeric player identifier |
| `player_name` | str | Full player name |
| `season` | str | Season label, e.g. `2022-23` |
| `sg_ott` | float | Strokes Gained: Off-the-Tee (+ = better than field avg) |
| `drive_dist` | float | Average driving distance (yards) |
| `drive_acc` | float | Driving accuracy — % of fairways hit |
| `score_avg` | float | Adjusted scoring average (lower is better) |
| `earnings` | float | Season prize money (USD) |
| `sg_total` | float | Strokes Gained: Total |
| `gir_pct` | float | Greens in Regulation percentage |
| `measured_rounds` | int | Number of measured rounds (from ShotLink) |
| `total_rounds` | int | Total rounds played that season |
| `log_earnings` | float | `log1p(earnings)` — derived, used to reduce right skew |

### `pga_clusters.csv`

Same rows as `pga_tour_cleaned.csv` with two additional columns:

| Column | Type | Description |
|---|---|---|
| `cluster` | int | Raw k-means cluster label (0, 1, or 2) |
| `archetype` | str | Human-readable label: `Distance-Dominant`, `Accuracy-Dominant`, or `Balanced` |

## Reproducing the data

```bash
# 1. Stack raw season files (requires original per-season CSVs)
python prep_data.py --source ~/Downloads/golf_data --out data/00-raw

# 2. Merge and clean
python modules/clean_data.py --raw-dir data/00-raw --out-dir data/02-processed

# 3. Cluster assignments are written by 03-FinalProject.ipynb cell 28
jupyter lab 03-FinalProject.ipynb
```
