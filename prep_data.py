"""
prep_data.py — stack per-season PGA Tour CSVs into repo-ready files.

This script reads raw season-by-season CSV files downloaded from the
PGA Tour / DataGolf, pivots them into long format (one row per
player-season), and writes the results to data/00-raw/.

Usage
-----
    python prep_data.py --source /path/to/golf_data --out data/00-raw

Arguments
---------
--source   Path to the directory containing sub-folders named after each
           stat category (sg_ott, drive_dist, drive_acc, score_avg,
           earnings, sg_total, GIR, fedex_pts).
           Defaults to ~/Downloads/golf_data.
--out      Output directory for stacked CSVs.
           Defaults to data/00-raw (relative to the repo root).
"""

import argparse
import os
import glob

import pandas as pd


# ---------------------------------------------------------------------------
# Core helper
# ---------------------------------------------------------------------------

def stack_stat_folder(base_path: str,
                      folder_name: str,
                      value_col_raw: str,
                      new_col_name: str,
                      extra_cols: list = None) -> pd.DataFrame:
    """
    Read all season CSVs inside base_path/folder_name and concatenate them.

    Each file is expected to have columns PLAYER_ID, PLAYER, and the
    target stat column.  A 'season' column is derived from the filename
    (last underscore-delimited token before the .csv extension).

    Parameters
    ----------
    base_path     : root directory containing stat sub-folders.
    folder_name   : name of the sub-folder for this stat.
    value_col_raw : column name as it appears in the raw CSV.
    new_col_name  : desired column name in the output DataFrame.
    extra_cols    : additional columns to retain (e.g. measured rounds).

    Returns
    -------
    pd.DataFrame  : stacked long-format DataFrame.
    """
    folder_path = os.path.join(base_path, folder_name)
    all_files = sorted(glob.glob(os.path.join(folder_path, '*.csv')))

    if not all_files:
        print(f'  [WARN] No CSVs found in {folder_path} — skipping.')
        return pd.DataFrame()

    dfs = []
    for filepath in all_files:
        filename = os.path.basename(filepath)
        season = filename.replace('.csv', '').split('_')[-1]
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        df['season'] = season

        cols_to_keep = ['PLAYER_ID', 'PLAYER', 'season', value_col_raw]
        if extra_cols:
            cols_to_keep += [c for c in extra_cols if c in df.columns]
        cols_to_keep = [c for c in cols_to_keep if c in df.columns]

        df = df[cols_to_keep].rename(columns={value_col_raw: new_col_name})
        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)


# ---------------------------------------------------------------------------
# Stat definitions
# ---------------------------------------------------------------------------

# Each tuple: (folder_name, raw_col, new_col, extra_cols)
STATS = [
    ('sg_ott',     'AVG',   'sg_ott',     ['MEASURED ROUNDS']),
    ('drive_dist', 'AVG',   'drive_dist', None),
    ('drive_acc',  '%',     'drive_acc',  None),
    ('score_avg',  'AVG',   'score_avg',  ['TOTAL ROUNDS']),
    ('earnings',   'MONEY', 'earnings',   None),
    ('sg_total',   'AVG',   'sg_total',   None),
    ('GIR',        '%',     'gir_pct',    None),
]


def stack_fedex(base_path: str) -> pd.DataFrame:
    """Stack FedEx Cup points/rank CSVs from base_path/fedex_pts/."""
    fedex_folder = os.path.join(base_path, 'fedex_pts')
    fedex_files = sorted(glob.glob(os.path.join(fedex_folder, '*.csv')))

    if not fedex_files:
        print(f'  [WARN] No FedEx CSVs found in {fedex_folder} — skipping.')
        return pd.DataFrame()

    fedex_dfs = []
    for filepath in fedex_files:
        filename = os.path.basename(filepath)
        season = filename.replace('.csv', '').split('_')[-1]
        df = pd.read_csv(filepath, on_bad_lines='skip')
        df.columns = df.columns.str.strip()
        df['season'] = season

        if 'POINTS' in df.columns:
            df = df.rename(columns={'POINTS': 'fedex_rank'})
        elif 'FINISH POSITION' in df.columns:
            df = df.rename(columns={'FINISH POSITION': 'fedex_rank'})

        keep = ['PLAYER_ID', 'PLAYER', 'season', 'fedex_rank']
        for col in ['# OF WINS', '# OF TOP-10S']:
            if col in df.columns:
                keep.append(col)
        df = df[[c for c in keep if c in df.columns]].copy()
        fedex_dfs.append(df)

    return pd.concat(fedex_dfs, ignore_index=True)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(source: str, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    print(f'Source : {source}')
    print(f'Output : {out_dir}')
    print()

    for folder, raw_col, new_col, extra in STATS:
        print(f'  Stacking {folder} …')
        df = stack_stat_folder(source, folder, raw_col, new_col, extra)
        if df.empty:
            continue
        out_name = f'pga_{folder.lower()}_stacked.csv'
        out_path = os.path.join(out_dir, out_name)
        df.to_csv(out_path, index=False)
        print(f'    → {out_path}  ({len(df):,} rows)')

    print('  Stacking fedex_pts …')
    df_fedex = stack_fedex(source)
    if not df_fedex.empty:
        out_path = os.path.join(out_dir, 'pga_fedex_pts_stacked.csv')
        df_fedex.to_csv(out_path, index=False)
        print(f'    → {out_path}  ({len(df_fedex):,} rows)')

    print('\nDone.')


if __name__ == '__main__':
    default_source = os.path.join(os.path.expanduser('~'), 'Downloads', 'golf_data')
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--source', default=default_source,
                        help='Root folder containing per-stat sub-folders '
                             f'(default: {default_source})')
    parser.add_argument('--out', default='data/00-raw',
                        help='Output directory (default: data/00-raw)')
    args = parser.parse_args()
    main(args.source, args.out)
