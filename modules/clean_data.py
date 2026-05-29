"""
clean_data.py — merge and clean stacked PGA Tour raw CSVs into an
analysis-ready DataFrame.

This module mirrors the data-wrangling steps performed in
01-DataCheckpoint.ipynb so the pipeline can be re-run as a standalone
script without opening Jupyter.

Usage
-----
As a script (writes pga_tour_cleaned.csv to data/02-processed/):
    python modules/clean_data.py

As an import:
    from modules.clean_data import build_cleaned_dataset
    df = build_cleaned_dataset('data/00-raw', min_rounds=20)
"""

import os
import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load_stacked(raw_dir: str, filename: str, value_col: str) -> pd.DataFrame:
    """Read one stacked CSV from raw_dir and return a tidy DataFrame."""
    path = os.path.join(raw_dir, filename)
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()
    # Standardise player identifier columns
    rename = {}
    for col in df.columns:
        if col in ('player_id', 'playerid'):
            rename[col] = 'player_id'
        elif col in ('player', 'player_name', 'playername'):
            rename[col] = 'player_name'
    df = df.rename(columns=rename)
    keep = ['player_id', 'player_name', 'season', value_col]
    keep = [c for c in keep if c in df.columns]
    return df[keep].copy()


def _clean_earnings(series: pd.Series) -> pd.Series:
    """Strip dollar signs / commas and coerce earnings to float."""
    return (
        series.astype(str)
        .str.replace(r'[\$,]', '', regex=True)
        .str.strip()
        .replace('', np.nan)
        .astype(float)
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_cleaned_dataset(raw_dir: str = 'data/00-raw',
                          min_rounds: int = 20) -> pd.DataFrame:
    """
    Merge the stacked raw CSVs into a single, cleaned DataFrame.

    Parameters
    ----------
    raw_dir : str
        Path to the directory containing the stacked raw CSV files.
    min_rounds : int
        Minimum number of measured rounds required to include a
        player-season record. Default is 20.

    Returns
    -------
    pd.DataFrame
        Cleaned dataset with one row per player-season.

    Columns
    -------
    player_id, player_name, season, sg_ott, drive_dist, drive_acc,
    score_avg, earnings, sg_total, gir_pct, measured_rounds,
    total_rounds, log_earnings
    """
    file_map = {
        'sg_ott':      ('pga_sg_ott_stacked.csv',      'sg_ott'),
        'drive_dist':  ('pga_drive_dist_stacked.csv',   'drive_dist'),
        'drive_acc':   ('pga_drive_acc_stacked.csv',    'drive_acc'),
        'score_avg':   ('pga_score_avg_stacked.csv',    'score_avg'),
        'earnings':    ('pga_earnings_stacked.csv',     'earnings'),
        'sg_total':    ('pga_sg_total_stacked.csv',     'sg_total'),
        'gir_pct':     ('pga_gir_stacked.csv',          'gir_pct'),
    }

    frames = {}
    for stat, (fname, col) in file_map.items():
        frames[stat] = _load_stacked(raw_dir, fname, col)

    # Start from sg_ott as the base (it has measured_rounds column)
    base = frames['sg_ott'].copy()
    if 'measured rounds' in base.columns:
        base = base.rename(columns={'measured rounds': 'measured_rounds'})
    elif 'measured_rounds' not in base.columns:
        base['measured_rounds'] = np.nan

    merge_keys = ['player_id', 'player_name', 'season']

    for stat in ['drive_dist', 'drive_acc', 'score_avg',
                 'earnings', 'sg_total', 'gir_pct']:
        df = frames[stat]
        # score_avg may carry total_rounds
        if stat == 'score_avg' and 'total rounds' in df.columns:
            df = df.rename(columns={'total rounds': 'total_rounds'})
        base = base.merge(df, on=merge_keys, how='inner')

    # Coerce types
    for col in ['sg_ott', 'drive_dist', 'drive_acc',
                'score_avg', 'sg_total', 'gir_pct']:
        base[col] = pd.to_numeric(base[col], errors='coerce')

    base['earnings'] = _clean_earnings(base['earnings'])
    base['measured_rounds'] = pd.to_numeric(
        base.get('measured_rounds', np.nan), errors='coerce')

    # Quality filter
    if 'measured_rounds' in base.columns:
        base = base[base['measured_rounds'] >= min_rounds].copy()

    # Drop rows missing any clustering or outcome variable
    required = ['sg_ott', 'drive_dist', 'drive_acc', 'score_avg', 'earnings']
    base = base.dropna(subset=required).reset_index(drop=True)

    # Derived column
    base['log_earnings'] = np.log1p(base['earnings'])

    col_order = [
        'player_id', 'player_name', 'season',
        'sg_ott', 'drive_dist', 'drive_acc',
        'score_avg', 'earnings', 'sg_total', 'gir_pct',
        'measured_rounds',
    ]
    if 'total_rounds' in base.columns:
        col_order.append('total_rounds')
    col_order.append('log_earnings')
    col_order = [c for c in col_order if c in base.columns]

    return base[col_order]


# ---------------------------------------------------------------------------
# Script entry-point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='Build the cleaned PGA Tour dataset from raw stacked CSVs.')
    parser.add_argument('--raw-dir',  default='data/00-raw',
                        help='Path to raw CSV directory (default: data/00-raw)')
    parser.add_argument('--out-dir',  default='data/02-processed',
                        help='Output directory (default: data/02-processed)')
    parser.add_argument('--min-rounds', type=int, default=20,
                        help='Min measured rounds filter (default: 20)')
    args = parser.parse_args()

    df = build_cleaned_dataset(args.raw_dir, args.min_rounds)
    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, 'pga_tour_cleaned.csv')
    df.to_csv(out_path, index=False)
    print(f'Wrote {len(df):,} rows × {len(df.columns)} cols → {out_path}')
