"""
Preliminary data analysis for the INFORMS Case Competition dataset.

This script loads the raw Excel file, computes ALICE and poverty rates, and 
calculates summary statistics.  It outputs a context summary JSON for use 
inside BrainSoup and prints key metrics to the console.
"""

import pandas as pd
import json
from pathlib import Path

# Paths
DATA_PATH = Path(__file__).resolve().parents[1] / 'raw_data' / 'INFORMS_Case_Competition_Data_2025_26.xlsx'
CONTEXT_PATH = Path(__file__).resolve().parents[1] / 'context' / 'ALICE_summary.json'


def load_data():
    """Load the county-level sheet from the Excel file."""
    df = pd.read_excel(DATA_PATH, sheet_name='County')
    return df


def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Compute ALICE and poverty rates and rate gap."""
    df = df.copy()
    df['ALICE_rate'] = df['ALICE Households'] / df['Households']
    df['Poverty_rate'] = df['Poverty Households'] / df['Households']
    df['Rate_gap'] = df['ALICE_rate'] - df['Poverty_rate']
    return df


def generate_summary(df: pd.DataFrame) -> dict:
    """Generate a dictionary summarising key statistics."""
    summary = {}
    summary['overall'] = {
        'mean_ALICE_rate': df['ALICE_rate'].mean(),
        'mean_Poverty_rate': df['Poverty_rate'].mean(),
        'mean_Rate_gap': df['Rate_gap'].mean(),
        'correlation_ALICE_vs_Poverty': df['ALICE_rate'].corr(df['Poverty_rate'])
    }

    for year in sorted(df['Year'].dropna().unique()):
        subset = df[df['Year'] == year]
        summary[f'year_{year}'] = {
            'mean_ALICE_rate': subset['ALICE_rate'].mean(),
            'mean_Poverty_rate': subset['Poverty_rate'].mean(),
            'mean_Rate_gap': subset['Rate_gap'].mean(),
        }

    # Example: Bulloch trends
    bulloch = df[df['County']=='Bulloch']
    summary['Bulloch'] = bulloch[['Year','ALICE_rate','Poverty_rate','Rate_gap']].to_dict(orient='records')
    return summary


def save_summary(summary: dict):
    CONTEXT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONTEXT_PATH, 'w') as f:
        json.dump(summary, f, indent=2)


def main():
    df = load_data()
    df = compute_metrics(df)
    summary = generate_summary(df)
    save_summary(summary)
    print("Generated summary context at", CONTEXT_PATH)

if __name__ == '__main__':
    main()
