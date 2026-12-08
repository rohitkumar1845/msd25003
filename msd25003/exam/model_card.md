# Model Card — Integrated Climate-Investment Decision Framework (`msd25003`)

**Model Version:** Exam Capstone V1.0 · **As-of Date:** `2026-12-03` · **Roll Number:** `msd25003`

## 1. Intended Use & Target Decision
This analytical pipeline supports an **educational multi-asset institutional portfolio allocation and stewardship review** across 10 NSE-listed Indian Power & Agriculture equities, Paradip Port coastal resilience structuring, and Government of India Sovereign Green Bond (SGrB) positioning. It translates corporate GHG disclosures, transition carbon-price pathways, physical storm-surge reanalysis, and policy instruments into a constrained portfolio tilt (`<=15%` issuer cap, `<=35%` turnover) and risk-transfer recommendation.

## 2. Inputs & Data Provenance
- **Observed Market & Financial Inputs:** 3-year daily NSE adjusted prices (2023-12-04 to 2026-12-03, `741` days), FY26 audited Revenue/EBIT/Debt/Capex, and `INR=X` (`92.874` INR/USD) from Yahoo Finance.
- **Observed Emissions & Disclosures:** Statutory SEBI BRSR & Integrated Annual Reports (`FY26` for 5 names, `FY25` for 4 names, `FY24` for `PIIND.NS`); GoI SGrB Framework (Nov 2022) & CICERO SPO; Paradip Port Authority FY25–26 operational metrics (`156.45 MMT`, `Rs 2,530.14 Cr`).
- **Observed Climate & Macro Series:** Copernicus ERA5 daily archive at Paradip Port (`20.265°N, 86.676°E`, 1995–2025, `11,323` days); Our World in Data CO₂ & World Bank WDI (`1990–2025`).
- **Provenance Tracking:** All source URLs, licences, units, and SHA-256 checksums reside in `data/download_manifest.json` and `data/data_dictionary.csv`.

## 3. Method Summary & Key Assumptions
- **Blocks A–B (Transition DCF):** 10-year firm-level DCF (`25%` tax, `3.5%` terminal growth, `8.5%` Power / `9.5%` Agri WACC, `65%` carbon-cost pass-through) under NGFS Phase V-inspired carbon paths (`$5`, `$12->$62` India CCTS, `$25->$130` Orderly NZ2050, `$5->$180` Delayed Transition).
- **Block C (Constructed ESG):** Transparent 0–9 rubrics for Disclosure/Assurance Quality (`score_A`) and Transition Readiness (`score_B`). **Scores are constructed academic indicators, not proprietary ESG ratings.**
- **Block D (Risk Transfer):** 50,000-year Monte Carlo (`SEED=42`) on a `$50M` coastal terminal cluster (`p=0.10`, mean severity `25%`) comparing No Action, Adaptation (`$4.0M` capex, `-40%` severity), Parametric Cover (`$2M` attach / `$10M` limit / `$0.90M` premium, `rho=0.75` index correlation), and Combined, under stationary and `+20% freq / +15% sev` climate-stress regimes.
- **Block F (Integration):** Composite score (`0.35` ESG readiness + `0.35` inverse log carbon intensity + `0.30` inverse physical risk), exponential active tilt subject to `15%` cap, Underweight caps (`< 0.42` score), and `35%` max one-way turnover.

## 4. Validation Performed
1. **Cross-Sectional Valuation Check:** Baseline DCF EV vs. observed Market EV across 10 firms achieves Spearman `rho = 0.964` (`p < 0.001`).
2. **Out-of-Sample VaR & Volatility Backtest:** Calibrated on days 1–500 and tested on days 501–740 (`240` OOS days): Active portfolio 1-day 95% VaR breach rate = `4.17%` vs. `5.0%` nominal; predicted vol `22.24%` vs. realized `18.98%`.
3. **Rank & Bootstrap Sensitivity:** Composite rankings stay robust under Transition-Heavy (`rho = 0.988`) and Physical-Heavy (`rho = 0.976`) weightings; 252-day bootstrap active Sharpe 90% CI = `[-1.46, 1.90]`.
4. **Model Uncertainty Dominance:** For `NTPC.NS`, regulatory pass-through assumption uncertainty (`50%` vs `80%`, `ΔEV = $115,631M`) dominates the NGFS Orderly vs. Delayed timing gap (`$23,475M`).

## 5. Limitations & Prohibited Uses
- **Limitations:** 7 of 10 firms lack audited consolidated Scope 3 totals; `PIIND.NS` (`FY24`) and four `FY25` firms carry 1–2 year BRSR reporting lags; Paradip terminal replacement value (`$50M`) and insurance pricing are stylized; corporate financials are consolidated rather than plant-geolocated.
- **Prohibited Uses:** **Not investment advice.** **Scores are constructed, not proprietary ratings.** Do not cite outputs as verified climate impact, certified carbon credits, production trading signals, or official CFA Institute assessments.
