"""
Advanced data analysis for the INFORMS Case Competition dataset.

This script extends the preliminary analysis by performing Empirical Bayes (EB)
smoothing of ALICE and poverty rates, transforming household category counts
using the centred log‐ratio (CLR) composition transform, applying a principal
component analysis (PCA) to capture key variance, and clustering counties
based on their compositional profiles.  The outputs include smoothed rates,
principal component scores and cluster assignments, along with summary
statistics that can feed into a BrainSoup agent's context.

Usage:
    python analysis_advanced.py

Outputs:
    - context/ALICE_advanced_summary.json: JSON summary of cluster statistics,
      explained variance and example counties per cluster.

Dependencies:
    pandas, numpy, scikit-learn
"""

import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans


# Paths relative to this file
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "raw_data" / "INFORMS_Case_Competition_Data_2025_26.xlsx"
OUTPUT_PATH = ROOT / "context" / "ALICE_advanced_summary.json"


def load_data() -> pd.DataFrame:
    """Load the county sheet from the Excel dataset."""
    return pd.read_excel(DATA_PATH, sheet_name="County")


def estimate_beta_prior(successes: pd.Series, totals: pd.Series) -> Tuple[float, float]:
    """Estimate alpha and beta parameters of a Beta prior using method of moments.

    Args:
        successes: observed counts of successes (e.g. ALICE households).
        totals: total trials (e.g. total households).

    Returns:
        (alpha, beta) parameters for the Beta distribution.
    """
    # compute rates and their sample statistics
    rates = successes / totals
    m = rates.mean()
    var = rates.var()
    # avoid division by zero
    if var == 0 or np.isnan(var):
        # default to a near‐uninformative prior
        return 1.0, 1.0
    k = m * (1 - m) / var - 1
    alpha = m * k
    beta = (1 - m) * k
    # ensure positivity
    alpha = max(alpha, 1e-3)
    beta = max(beta, 1e-3)
    return alpha, beta


def compute_smoothed_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Empirical Bayes smoothed rates for ALICE and poverty.

    Adds columns 'EB_ALICE' and 'EB_Poverty' to the DataFrame.
    """
    totals = df["Households"].astype(float)
    # ALICE
    alice = df["ALICE Households"].astype(float)
    alpha_a, beta_a = estimate_beta_prior(alice, totals)
    df["EB_ALICE"] = (alpha_a + alice) / (alpha_a + beta_a + totals)
    # Poverty
    poverty = df["Poverty Households"].astype(float)
    alpha_p, beta_p = estimate_beta_prior(poverty, totals)
    df["EB_Poverty"] = (alpha_p + poverty) / (alpha_p + beta_p + totals)
    return df


def clr_transform(comp_df: pd.DataFrame) -> pd.DataFrame:
    """Apply centred log‐ratio transform to a composition DataFrame.

    Args:
        comp_df: DataFrame with strictly positive compositions summing to 1 for each row.

    Returns:
        DataFrame of CLR‐transformed values.
    """
    # fill zeros with small value to avoid log issues
    comp_filled = comp_df.replace(0, np.nan).fillna(1e-6)
    # compute geometric mean per row
    geom = np.exp(np.log(comp_filled).mean(axis=1))
    clr_values = np.log(comp_filled.div(geom, axis=0))
    return clr_values


def perform_pca_clustering(clr_df: pd.DataFrame, n_components: int = 2, n_clusters: int = 4) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Perform PCA and k‑means clustering on CLR transformed data.

    Args:
        clr_df: DataFrame of CLR features.
        n_components: number of principal components to retain.
        n_clusters: number of clusters for k‑means.

    Returns:
        components: array of principal component scores.
        explained_var: array of explained variance ratios.
        clusters: cluster assignment labels.
    """
    # standardize features (zero mean, unit variance)
    X = clr_df.to_numpy()
    X = (X - X.mean(axis=0)) / X.std(axis=0)
    pca = PCA(n_components=n_components)
    components = pca.fit_transform(X)
    explained_var = pca.explained_variance_ratio_
    # cluster
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    clusters = kmeans.fit_predict(components)
    return components, explained_var, clusters


def summarise_clusters(df: pd.DataFrame) -> Dict:
    """Summarise cluster statistics for smoothed rates and PCA scores.

    Returns a dictionary keyed by cluster label with mean values.
    """
    summary = {}
    for cluster, grp in df.groupby("Cluster"):
        summary[int(cluster)] = {
            "mean_EB_ALICE": grp["EB_ALICE"].mean(),
            "mean_EB_Poverty": grp["EB_Poverty"].mean(),
            "mean_ALICE_rate": grp["ALICE_rate"].mean(),
            "mean_Poverty_rate": grp["Poverty_rate"].mean(),
            "n_samples": int(len(grp)),
        }
    return summary


def generate_advanced_summary(df: pd.DataFrame, components: np.ndarray, explained_var: np.ndarray, clusters: np.ndarray) -> Dict:
    """Assemble a dictionary summarising advanced analysis results."""
    # build result DataFrame for summarisation
    res_df = df[["County", "Year"]].copy()
    res_df["ALICE_rate"] = df["ALICE Households"] / df["Households"]
    res_df["Poverty_rate"] = df["Poverty Households"] / df["Households"]
    res_df["EB_ALICE"] = df["EB_ALICE"]
    res_df["EB_Poverty"] = df["EB_Poverty"]
    # PCA components
    for i in range(components.shape[1]):
        res_df[f"PCA{i+1}"] = components[:, i]
    res_df["Cluster"] = clusters
    # cluster summary
    cluster_summary = summarise_clusters(res_df)
    # find top counties per cluster by EB_ALICE gap
    examples = {}
    for cluster, grp in res_df.groupby("Cluster"):
        # sort by difference between EB_ALICE and EB_Poverty (largest gaps first)
        grp = grp.copy()
        grp["Gap"] = grp["EB_ALICE"] - grp["EB_Poverty"]
        top = grp.sort_values("Gap", ascending=False).head(3)[["County", "Year", "EB_ALICE", "EB_Poverty", "Gap"]]
        examples[int(cluster)] = top.to_dict(orient="records")
    summary = {
        "explained_variance_ratio": explained_var.tolist(),
        "cluster_summary": cluster_summary,
        "cluster_examples": examples,
    }
    return summary


def save_summary(summary: Dict) -> None:
    """Persist the summary dictionary to JSON at OUTPUT_PATH."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump(summary, f, indent=2)


def main():
    df = load_data()
    # compute smoothed rates
    df = compute_smoothed_rates(df)
    # compute CLR transform of the household composition
    categories = ["Poverty Households", "ALICE Households", "Above ALICE Households"]
    comp = df[categories].replace(0, np.nan)
    comp = comp.div(comp.sum(axis=1), axis=0)
    clr = clr_transform(comp)
    # perform PCA and clustering
    components, explained_var, clusters = perform_pca_clustering(clr, n_components=2, n_clusters=4)
    # generate and save summary
    summary = generate_advanced_summary(df, components, explained_var, clusters)
    save_summary(summary)
    print(f"Advanced summary saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()