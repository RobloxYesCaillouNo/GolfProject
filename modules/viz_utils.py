"""
viz_utils.py — reusable plotting helpers for the PGA Tour Driving
Archetypes project.

All functions return the Axes object so callers can further customise
or save the figure.

Example
-------
>>> import pandas as pd
>>> import matplotlib.pyplot as plt
>>> from modules.viz_utils import plot_cluster_scatter, plot_archetype_boxplots
>>> df = pd.read_csv('data/02-processed/pga_clusters.csv')
>>> fig, ax = plt.subplots()
>>> plot_cluster_scatter(df, ax=ax)
>>> plt.show()
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Colour palette — consistent across all plots
# ---------------------------------------------------------------------------

ARCHETYPE_COLORS = {
    'Distance-Dominant': '#E07B39',
    'Accuracy-Dominant': '#4A90D9',
    'Balanced':          '#6BAE6E',
}


# ---------------------------------------------------------------------------
# EDA plots
# ---------------------------------------------------------------------------

def plot_earnings_distribution(df: pd.DataFrame,
                               ax: plt.Axes = None) -> plt.Axes:
    """
    Side-by-side histograms of raw earnings and log-transformed earnings.

    Parameters
    ----------
    df : DataFrame containing 'earnings' and 'log_earnings' columns.
    ax : unused (kept for API consistency); a new figure is created.

    Returns
    -------
    fig : the Figure object (two Axes)
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    axes[0].hist(df['earnings'].dropna() / 1e6, bins=40,
                 color='#4A90D9', edgecolor='white', linewidth=0.4)
    axes[0].set_xlabel('Season Earnings (USD millions)')
    axes[0].set_ylabel('Player-seasons')
    axes[0].set_title('Raw Earnings Distribution')

    axes[1].hist(df['log_earnings'].dropna(), bins=40,
                 color='#E07B39', edgecolor='white', linewidth=0.4)
    axes[1].set_xlabel('Log(Earnings + 1)')
    axes[1].set_ylabel('Player-seasons')
    axes[1].set_title('Log-Transformed Earnings')

    fig.suptitle('PGA Tour Earnings — Raw vs. Log Scale', fontweight='bold')
    fig.tight_layout()
    return fig


def plot_correlation_heatmap(df: pd.DataFrame,
                             cols: list = None,
                             ax: plt.Axes = None) -> plt.Axes:
    """
    Pearson correlation heatmap for the selected columns.

    Parameters
    ----------
    df   : DataFrame with numeric columns.
    cols : list of column names to include.
           Defaults to the six key analysis variables.
    ax   : Axes to draw on; created if None.

    Returns
    -------
    ax
    """
    if cols is None:
        cols = ['drive_dist', 'drive_acc', 'sg_ott',
                'score_avg', 'log_earnings', 'sg_total']
    cols = [c for c in cols if c in df.columns]

    if ax is None:
        _, ax = plt.subplots(figsize=(7, 6))

    corr = df[cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r',
                center=0, vmin=-1, vmax=1,
                linewidths=0.5, ax=ax, mask=mask)
    ax.set_title('Correlation Matrix — Key Variables', fontweight='bold')
    return ax


# ---------------------------------------------------------------------------
# Elbow / silhouette
# ---------------------------------------------------------------------------

def plot_elbow_silhouette(k_range: range,
                          inertias: list,
                          silhouettes: list) -> plt.Figure:
    """
    Side-by-side elbow curve and silhouette score plot.

    Parameters
    ----------
    k_range    : range of k values tested, e.g. range(2, 9).
    inertias   : list of within-cluster SSE for each k.
    silhouettes: list of mean silhouette scores for each k.

    Returns
    -------
    fig
    """
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    axes[0].plot(list(k_range), inertias, 'o-', color='#4A90D9', linewidth=2)
    axes[0].set_xlabel('Number of Clusters (k)')
    axes[0].set_ylabel('Within-Cluster SSE')
    axes[0].set_title('Elbow Method')
    axes[0].set_xticks(list(k_range))

    axes[1].plot(list(k_range), silhouettes, 's-', color='#E07B39', linewidth=2)
    axes[1].set_xlabel('Number of Clusters (k)')
    axes[1].set_ylabel('Mean Silhouette Score')
    axes[1].set_title('Silhouette Scores')
    axes[1].set_xticks(list(k_range))

    fig.suptitle('K-Selection Diagnostics', fontweight='bold')
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Cluster / archetype plots
# ---------------------------------------------------------------------------

def plot_cluster_scatter(df: pd.DataFrame,
                         x: str = 'drive_dist',
                         y: str = 'sg_ott',
                         hue: str = 'archetype',
                         ax: plt.Axes = None) -> plt.Axes:
    """
    Scatter plot of two clustering variables coloured by archetype.

    Parameters
    ----------
    df  : DataFrame with archetype column.
    x   : column for x-axis (default 'drive_dist').
    y   : column for y-axis (default 'sg_ott').
    hue : grouping column (default 'archetype').
    ax  : Axes to draw on; created if None.

    Returns
    -------
    ax
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 5))

    groups = df[hue].unique() if hue in df.columns else [None]
    colors = ARCHETYPE_COLORS

    for grp in sorted(groups):
        subset = df[df[hue] == grp] if grp is not None else df
        color = colors.get(str(grp), '#999999')
        ax.scatter(subset[x], subset[y], label=grp, color=color,
                   alpha=0.55, s=22, linewidths=0)

    ax.axhline(0, color='grey', linewidth=0.8, linestyle='--')
    ax.set_xlabel(_pretty_label(x))
    ax.set_ylabel(_pretty_label(y))
    ax.set_title(f'{_pretty_label(y)} vs {_pretty_label(x)} by Archetype',
                 fontweight='bold')
    ax.legend(title='Archetype', framealpha=0.8)
    return ax


def plot_archetype_boxplots(df: pd.DataFrame,
                            outcome: str = 'score_avg') -> plt.Figure:
    """
    Side-by-side box plots comparing archetypes on an outcome variable.

    Parameters
    ----------
    df      : DataFrame with 'archetype' and the outcome column.
    outcome : column to plot (default 'score_avg').

    Returns
    -------
    fig
    """
    order = ['Distance-Dominant', 'Accuracy-Dominant', 'Balanced']
    order = [o for o in order if o in df['archetype'].unique()]
    palette = {k: v for k, v in ARCHETYPE_COLORS.items() if k in order}

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=df, x='archetype', y=outcome, order=order,
                palette=palette, width=0.45, linewidth=1.2,
                flierprops=dict(marker='o', markersize=3, alpha=0.4), ax=ax)
    ax.set_xlabel('Driving Archetype')
    ax.set_ylabel(_pretty_label(outcome))
    ax.set_title(f'{_pretty_label(outcome)} by Archetype', fontweight='bold')
    fig.tight_layout()
    return fig


def plot_archetype_profiles(profile: pd.DataFrame) -> plt.Figure:
    """
    Grouped bar chart of mean cluster profiles for key variables.

    Parameters
    ----------
    profile : DataFrame indexed by archetype with numeric columns.

    Returns
    -------
    fig
    """
    cols = [c for c in ['drive_dist', 'drive_acc', 'sg_ott',
                         'score_avg', 'log_earnings']
            if c in profile.columns]

    # Normalise to [0,1] per column for comparability
    norm = (profile[cols] - profile[cols].min()) / (
        profile[cols].max() - profile[cols].min() + 1e-9)

    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(cols))
    width = 0.25
    archetypes = list(profile.index)

    for i, arch in enumerate(archetypes):
        color = ARCHETYPE_COLORS.get(arch, '#999999')
        ax.bar(x + i * width, norm.loc[arch], width,
               label=arch, color=color, alpha=0.85)

    ax.set_xticks(x + width)
    ax.set_xticklabels([_pretty_label(c) for c in cols], rotation=15, ha='right')
    ax.set_ylabel('Normalised Mean (0 = lowest, 1 = highest)')
    ax.set_title('Archetype Profiles — Normalised Comparison', fontweight='bold')
    ax.legend(title='Archetype')
    ax.set_ylim(0, 1.15)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

_LABEL_MAP = {
    'drive_dist':    'Driving Distance (yds)',
    'drive_acc':     'Driving Accuracy (%)',
    'sg_ott':        'SG: Off-the-Tee',
    'score_avg':     'Scoring Average',
    'log_earnings':  'Log(Earnings)',
    'earnings':      'Earnings (USD)',
    'sg_total':      'SG: Total',
    'gir_pct':       'GIR (%)',
}


def _pretty_label(col: str) -> str:
    return _LABEL_MAP.get(col, col.replace('_', ' ').title())
