# PGA Tour Driving Archetypes and Player Performance Outcomes

**COGS 108 — Group SP26-016 | UC San Diego**

## Project Overview

This project investigates whether PGA Tour players can be meaningfully clustered into distinct driving-style archetypes based on Strokes Gained: Off-the-Tee (SG: OTT), driving distance, and driving accuracy. It then tests whether those archetypes differ significantly in scoring average and season earnings.

Using 10 seasons of PGA Tour data (2013–14 through 2022–23), we apply k-means clustering (k = 3) to identify three player groups:

| Archetype | Description |
|---|---|
| **Distance-Dominant** | Long hitters, highest SG: OTT, best scoring and earnings |
| **Accuracy-Dominant** | Shorter but straighter, middle-tier performance |
| **Balanced** | Neither long nor accurate — lowest SG: OTT and worst outcomes |

One-way ANOVA and Tukey HSD post-hoc tests confirm statistically significant differences in scoring average (p < 0.001) and log-transformed earnings (p < 0.001) across archetypes.

## Repository Structure

```
.
├── 00-ProjectProposal.ipynb      # Initial proposal
├── 01-DataCheckpoint.ipynb       # Data wrangling checkpoint
├── 02-EDACheckpoint.ipynb        # EDA checkpoint
├── 03-FinalProject.ipynb         # Final analysis (primary deliverable)
├── prep_data.py                  # Raw-data stacking pipeline
├── requirements.txt              # Python dependencies
├── modules/
│   ├── __init__.py
│   ├── get_data.py               # Download helper for raw CSVs
│   ├── clean_data.py             # Cleaning and merging pipeline
│   ├── viz_utils.py              # Reusable plot functions
│   └── stats_utils.py            # Clustering and ANOVA helpers
├── data/
│   ├── 00-raw/                   # Immutable raw CSVs (one file per stat per season)
│   ├── 01-interim/               # Intermediate wrangling outputs
│   └── 02-processed/
│       ├── pga_tour_cleaned.csv  # Final analysis dataset
│       └── pga_clusters.csv      # Dataset with archetype labels appended
└── results/
    └── cluster_summary.csv       # Mean cluster profiles
```

## Data

| Column | Description |
|---|---|
| `player_id` | PGA Tour player ID |
| `player_name` | Player full name |
| `season` | Season label, e.g. `2022-23` |
| `sg_ott` | Strokes Gained: Off-the-Tee (strokes vs. field avg) |
| `drive_dist` | Average driving distance (yards) |
| `drive_acc` | Driving accuracy (% of fairways hit) |
| `score_avg` | Scoring average (adjusted) |
| `earnings` | Season earnings (USD) |
| `sg_total` | Strokes Gained: Total |
| `gir_pct` | Greens in Regulation percentage |
| `log_earnings` | Natural-log of earnings (derived column) |

Source: PGA Tour official statistics (ShotLink / DataGolf), 2013-14 to 2022-23. Minimum 20 measured rounds per season applied as a quality filter.

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/COGS108/Group-SP26-016.git
cd Group-SP26-016

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch JupyterLab
jupyter lab
```

The processed data files are committed to `data/02-processed/`, so no additional download step is required to run the final notebook.

## Running the Analysis

Open and run **`03-FinalProject.ipynb`** top to bottom. All cells are self-contained given the processed CSV. Key outputs:

- Elbow and silhouette plots (k-selection)
- Cluster scatter plots colored by archetype
- OLS regression summary (R² ≈ 0.71)
- ANOVA F-statistics and Tukey HSD tables
- `data/02-processed/pga_clusters.csv` (written by the notebook)

## Authors

| Name | Role |
|---|---|
| Aryen Palkar | Conceptualization, Software, Formal Analysis |
| Prithvi Kochhar | Project Administration, Data Curation, Software |
| Ashutosh Madhu | Project Administration, Visualization, Writing — Original Draft |
| Siqi Hou | Investigation, Formal Analysis |
| Jayden Kudo | Project Administration, Data Curation, Writing — Original draft, Review & Editing |
| **Please note: All members contributed to each aspect of the project in some way** |

## AI NOTE

A portion of the code and most of the README was generated using Claude AI. All code and information has been revised by the authors.

