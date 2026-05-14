import pandas as pd
import os
import glob

BASE_PATH = '/Users/prithvikochhar/Downloads/golf_data'
OUTPUT_PATH = '/Users/prithvikochhar/Documents/GitHub/Group-SP26-016/data/00-raw'
os.makedirs(OUTPUT_PATH, exist_ok=True)

def stack_stat_folder(folder_name, value_col_raw, new_col_name, extra_cols=None):
    folder_path = os.path.join(BASE_PATH, folder_name)
    all_files = glob.glob(os.path.join(folder_path, '*.csv'))
    dfs = []
    for filepath in sorted(all_files):
        filename = os.path.basename(filepath)
        season = filename.replace('.csv', '').split('_')[-1]
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        df['season'] = season
        cols_to_keep = ['PLAYER_ID', 'PLAYER', 'season', value_col_raw]
        if extra_cols:
            cols_to_keep += [c for c in extra_cols if c in df.columns]
        cols_to_keep = [c for c in cols_to_keep if c in df.columns]
        df = df[cols_to_keep].copy()
        df = df.rename(columns={value_col_raw: new_col_name})
        dfs.append(df)
    combined = pd.concat(dfs, ignore_index=True)
    print(f'{folder_name}: {len(combined)} rows across {len(all_files)} seasons')
    return combined

# Stack all 8 stat folders
# Replace the entire stats loop and add this custom fedex loader at the bottom of prep_data.py

# Stack all 8 stat folders (everything except fedex)
stats = [
    ('sg_ott',     'AVG',             'sg_ott',      ['MEASURED ROUNDS']),
    ('drive_dist', 'AVG',             'drive_dist',  None),
    ('drive_acc',  '%',               'drive_acc',   None),
    ('score_avg',  'AVG',             'score_avg',   ['TOTAL ROUNDS']),
    ('earnings',   'MONEY',           'earnings',    None),
    ('sg_total',   'AVG',             'sg_total',    None),
    ('GIR',        '%',               'gir_pct',     None),
]

for folder, raw_col, new_col, extra in stats:
    df = stack_stat_folder(folder, raw_col, new_col, extra)
    out_name = f'pga_{folder.lower()}_stacked.csv'
    df.to_csv(os.path.join(OUTPUT_PATH, out_name), index=False)
    print(f'Saved {out_name}')

# --- Custom loader for fedex_pts (inconsistent columns across seasons) ---
fedex_folder = os.path.join(BASE_PATH, 'fedex_pts')
fedex_files = sorted(glob.glob(os.path.join(fedex_folder, '*.csv')))
fedex_dfs = []

for filepath in fedex_files:
    filename = os.path.basename(filepath)
    season = filename.replace('.csv', '').split('_')[-1]
    
    # Read with on_bad_lines='skip' to handle extra fields in some rows
    df = pd.read_csv(filepath, on_bad_lines='skip')
    df.columns = df.columns.str.strip()
    df['season'] = season
    
    # Normalize the points/position column — different names across seasons
    if 'POINTS' in df.columns:
        df = df.rename(columns={'POINTS': 'fedex_rank'})
    elif 'FINISH POSITION' in df.columns:
        df = df.rename(columns={'FINISH POSITION': 'fedex_rank'})
    
    # Keep only consistent columns
    keep = ['PLAYER_ID', 'PLAYER', 'season', 'fedex_rank']
    for col in ['# OF WINS', '# OF TOP-10S']:
        if col in df.columns:
            keep.append(col)
    
    df = df[[c for c in keep if c in df.columns]].copy()
    fedex_dfs.append(df)

df_fedex = pd.concat(fedex_dfs, ignore_index=True)
print(f'fedex_pts: {len(df_fedex)} rows across {len(fedex_files)} seasons')
df_fedex.to_csv(os.path.join(OUTPUT_PATH, 'pga_fedex_pts_stacked.csv'), index=False)
print('Saved pga_fedex_pts_stacked.csv')