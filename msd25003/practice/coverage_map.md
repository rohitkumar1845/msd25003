# Coverage Map — Practice Capstone (`msd25003`)

**Universe:** South Asia (India) · Power & Agriculture · Coastal port (Paradip Port, flood/cyclone) · Sovereign green bond (GoI SGrB)  
**As-of date:** `2026-12-03`

| Block | Covered? | Where (notebook section / figure / table) | One-line what you did |
|---|---|---|---|
| A Foundations & transmission | yes | `notebooks/practice_capstone.ipynb` §Stage 1 (`frame_df`); `outputs/tables/stage1_exposure_classification.csv` | Classified 4 Indian Power & Agriculture holdings across physical vs. transition exposure and financial transmission channels. |
| B Climate data & portfolio carbon | yes | `notebooks/practice_capstone.ipynb` §Stage 2 (`waci`, `dq_report`); `outputs/figures/fig1_portfolio_carbon_waci.png`; `outputs/tables/stage2_data_quality_and_waci.csv` | Assembled FY26 Yahoo Finance + SEBI BRSR + OWID + World Bank + ERA5 dataset, audited reporting lags/Scope 3 gaps, and computed WACI. |
| C ESG, stewardship, ratings | yes | `notebooks/practice_capstone.ipynb` §Stage 4 (`esg_scores`, `claim_check`); `outputs/figures/fig3_esg_divergence.png`; `outputs/tables/stage4_esg_and_claims.csv` | Built 2 transparent constructed scores (not proprietary ratings), reconciled divergence, verified SGrB/BRSR claims, and set an NTPC AGM action. |
| D Risk management & transfer | yes | `notebooks/practice_capstone.ipynb` §Stage 5 (`risk_cases`); `outputs/figures/fig4_paradip_exceedance.png`; `outputs/tables/stage5_paradip_risk_transfer.csv` | Calibrated Paradip Port cyclone/flood Monte Carlo losses to ERA5 (1995–2025), compared 4 risk-transfer strategies, and quantified P95/P99 & basis risk. |
| E Instruments, markets & policy | yes | `notebooks/practice_capstone.ipynb` §Stage 6 (`bond`); `outputs/tables/stage6_bond_analysis.csv` | Evaluated India Sovereign Green Bond (7.10%/7.29% UoP + step-up counterfactual) in SEBI BRSR Core, CCTS, and RBI policy context. |
| F Integration & decision | yes | `notebooks/practice_capstone.ipynb` §Stage 7 (`decision`); `outputs/figures/fig5_integration_scorecard.png`; `outputs/tables/stage7_decision_ranking.csv`; `decision_memo.pdf` | Synthesized Blocks A–E into an actionable `40%/25%/20%/15%` allocation + SGrB sleeve decision with weight sensitivity and reversal triggers. |
