"""
stats_utils.py — clustering pipeline and statistical testing helpers
for the PGA Tour Driving Archetypes project.

Functions
---------
run_kmeans_pipeline   : standardise → k-means → label archetypes
compute_cluster_profile : mean stats per archetype
run_anova             : one-way ANOVA for an outcome across archetypes
run_tukey             : Tukey HSD post-hoc test
print_anova_summary   : formatted print of ANOVA + Tukey results

Example
-------
>>> import pandas as pd
>>> from modules.stats_utils import run_kmeans_pipeline, run_anova
>>> df = pd.read_csv('data/02-processed/pga_tour_cleaned.csv')
>>> df_c, profile = run_kmeans_pipeline(df)
>>> f_stat, p_val = run_anova(df_c, 'score_avg')
"""

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd


# ---------------------------------------------------------------------------
# Clustering
# ---------------------------------------------------------------------------

CLUSTER_FEATURES = ['drive_dist', 'drive_acc', 'sg_ott']


def run_kmeans_pipeline(df: pd.DataFrame,
                        features: list = None,
                        k: int = 3,
                        random_state: int = 42,
                        n_init: int = 10) -> tuple:
    """
    Standardise clustering features, fit k-means, and assign archetype labels.

    Archetype assignment rules (applied to cluster centroid means):
    - Distance-Dominant → cluster with highest mean drive_dist
    - Accuracy-Dominant → cluster with highest mean drive_acc
    - Balanced          → remaining cluster

    Parameters
    ----------
    df           : cleaned DataFrame (output of clean_data.build_cleaned_dataset).
    features     : columns to cluster on. Defaults to CLUSTER_FEATURES.
    k            : number of clusters (default 3).
    random_state : random seed for reproducibility (default 42).
    n_init       : number of k-means initialisations (default 10).

    Returns
    -------
    df_clustered : copy of df (rows with no missing features) with
                   'cluster' (int) and 'archetype' (str) columns added.
    profile      : DataFrame of mean values per archetype.
    """
    if features is None:
        features = CLUSTER_FEATURES

    # Drop rows missing any clustering feature
    valid = df.dropna(subset=features).copy()
    X = valid[features]

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    km = KMeans(n_clusters=k, random_state=random_state, n_init=n_init)
    valid['cluster'] = km.fit_predict(X_scaled)

    # Build profile on original scale
    outcome_cols = [c for c in
                    ['drive_dist', 'drive_acc', 'sg_ott',
                     'score_avg', 'log_earnings', 'earnings']
                    if c in valid.columns]
    profile = valid.groupby('cluster')[outcome_cols].mean()

    # Assign archetype names
    archetype_map: dict = {}
    if 'drive_dist' in profile.columns:
        archetype_map[int(profile['drive_dist'].idxmax())] = 'Distance-Dominant'
    if 'drive_acc' in profile.columns:
        remaining = [c for c in range(k) if c not in archetype_map]
        archetype_map[int(profile.loc[remaining, 'drive_acc'].idxmax())] = 'Accuracy-Dominant'
    for c in range(k):
        if c not in archetype_map:
            archetype_map[c] = 'Balanced'

    valid['archetype'] = valid['cluster'].map(archetype_map)
    profile.index = profile.index.map(archetype_map)

    return valid.reset_index(drop=True), profile


def compute_silhouettes(df: pd.DataFrame,
                        features: list = None,
                        k_range: range = range(2, 9),
                        random_state: int = 42) -> tuple:
    """
    Compute within-cluster SSE and silhouette scores over a range of k.

    Parameters
    ----------
    df           : DataFrame with clustering feature columns.
    features     : columns to cluster on. Defaults to CLUSTER_FEATURES.
    k_range      : k values to evaluate (default range(2, 9)).
    random_state : random seed.

    Returns
    -------
    inertias    : list of within-cluster SSE, one per k.
    silhouettes : list of mean silhouette scores, one per k.
    """
    if features is None:
        features = CLUSTER_FEATURES

    X = df.dropna(subset=features)[features]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    inertias, silhouettes = [], []
    for k in k_range:
        km = KMeans(n_clusters=k, random_state=random_state, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertias.append(km.inertia_)
        silhouettes.append(silhouette_score(X_scaled, labels))

    return inertias, silhouettes


# ---------------------------------------------------------------------------
# Statistical tests
# ---------------------------------------------------------------------------

def run_anova(df: pd.DataFrame,
              outcome: str,
              group_col: str = 'archetype') -> tuple:
    """
    One-way ANOVA testing whether the outcome differs across groups.

    Parameters
    ----------
    df        : DataFrame with outcome and group_col columns.
    outcome   : name of the numeric outcome column.
    group_col : grouping variable column (default 'archetype').

    Returns
    -------
    f_stat : F-statistic (float)
    p_val  : p-value (float)
    """
    groups = [
        grp[outcome].dropna().values
        for _, grp in df.groupby(group_col)
    ]
    f_stat, p_val = stats.f_oneway(*groups)
    return float(f_stat), float(p_val)


def run_tukey(df: pd.DataFrame,
              outcome: str,
              group_col: str = 'archetype'):
    """
    Tukey HSD post-hoc test for pairwise group comparisons.

    Parameters
    ----------
    df        : DataFrame with outcome and group_col columns.
    outcome   : name of the numeric outcome column.
    group_col : grouping variable column (default 'archetype').

    Returns
    -------
    tukey_result : statsmodels TukeyHSDResults object.
                   Call print(tukey_result) or tukey_result.summary() to display.
    """
    valid = df[[outcome, group_col]].dropna()
    return pairwise_tukeyhsd(valid[outcome], valid[group_col])


def print_anova_summary(df: pd.DataFrame,
                        outcome: str,
                        group_col: str = 'archetype',
                        label: str = None) -> None:
    """
    Print a formatted one-way ANOVA + Tukey HSD summary.

    Parameters
    ----------
    df        : DataFrame with outcome and group_col columns.
    outcome   : column name to test.
    group_col : grouping variable (default 'archetype').
    label     : human-readable label for the outcome (optional).
    """
    if label is None:
        label = outcome.replace('_', ' ').title()

    f_stat, p_val = run_anova(df, outcome, group_col)
    tukey = run_tukey(df, outcome, group_col)

    print(f'{"=" * 55}')
    print(f'  One-way ANOVA: {label}')
    print(f'{"=" * 55}')
    print(f'  F-statistic : {f_stat:.4f}')
    print(f'  p-value     : {p_val:.4e}')
    sig = 'YES (p < 0.001)' if p_val < 0.001 else ('YES' if p_val < 0.05 else 'NO')
    print(f'  Significant : {sig}')
    print()
    print('  Tukey HSD pairwise comparisons:')
    print(tukey.summary())
    print()


# ---------------------------------------------------------------------------
# Cluster profile helpers
# ---------------------------------------------------------------------------

def compute_cluster_profile(df: pd.DataFrame,
                             group_col: str = 'archetype') -> pd.DataFrame:
    """
    Return mean and standard deviation of key variables per archetype.

    Parameters
    ----------
    df        : DataFrame containing archetype labels and numeric columns.
    group_col : grouping column (default 'archetype').

    Returns
    -------
    DataFrame with MultiIndex columns (variable, stat).
    """
    cols = [c for c in ['drive_dist', 'drive_acc', 'sg_ott',
                         'score_avg', 'log_earnings', 'earnings']
            if c in df.columns]
    agg = df.groupby(group_col)[cols].agg(['mean', 'std', 'count'])
    return agg.round(3)
