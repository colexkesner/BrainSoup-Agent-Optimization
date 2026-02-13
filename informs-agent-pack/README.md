# INFORMS Agent Pack

This repository supports the development of a BrainSoup agent pack for the **INFORMS Case Competition 2025–26**.  It contains raw data, cleaning scripts, context files, documentation and analysis outputs to build a high‑insight agent that analyses ALICE (Asset Limited, Income Constrained, Employed) and poverty metrics across Georgia counties.

## Structure

- `raw_data/` – Raw datasets provided by the competition.  The primary file is `INFORMS_Case_Competition_Data_2025_26.xlsx` containing two sheets: `Meta` (metadata and sources) and `County` (county‑level metrics).
- `scripts/` – Python scripts for data cleaning and analysis.  See `analysis.py` for preliminary exploration and summary computation.
- `context/` – Custom context JSON files for BrainSoup.  `ALICE_summary.json` summarises high‑level metrics (mean rates, top counties, Bulloch trends) for injection into an agent’s working memory.
- `docs/` – Documentation files.  Includes the BrainSoup AgentOps audit report.
- `notebooks/` – Jupyter notebooks for more detailed analysis (optional).
- `outputs/` – Results from cleaning and modelling, e.g., cleaned CSVs, cluster assignments, trend analyses.

## Getting Started

1. Install Python and required libraries: `pandas`, `numpy`, and `jupyter` (for notebooks).
2. Run `python scripts/analysis.py` to load the raw data, compute ALICE and poverty rates, and generate summary statistics.  Additional modelling functions will be added as the project evolves.
3. Review `context/ALICE_summary.json` to understand the key metrics that will be loaded into the BrainSoup agent.
4. Read the audit report in `docs/BrainSoup_AgentOps_Audit.md` for a comprehensive overview of BrainSoup capabilities and recommendations.

The repository will be expanded with cleaned data, modelling outputs, and updated context files as the project progresses.
