# Exam Capstone — Integrated Climate-Investment Decision (`msd25003`)

**Course:** Climate Risk, Value, and Investing · **Component:** Exam Capstone (40%, 100 marks)  
**Roll Number:** `msd25003` · **As-of Date:** `2026-12-03`  
**Universe:** South Asia (India) · Power & Agriculture (10 NSE names) · Paradip Port (flood/cyclone) · GoI Sovereign Green Bond (SGrB)

> **Claim Boundary:** Educational coursework repository — **not investment advice**, **scores are constructed (not proprietary ratings)**, and **no verified impact, certified credits, or production deployment is claimed**.

## Decision in One Line
Rebalance from the market-cap benchmark (`WACI = 5,715.6 tCO2e/$M`) to the constrained **Climate-Aware Active Equity Sleeve (`WACI = 3,091.8`, `-45.9%`, `29.3%` turnover, `15%` max cap)**—overweighting `ADANIGREEN.NS`, `POWERGRID.NS`, `COROMANDEL.NS`, `PIIND.NS`, `UPL.NS`, and `GODREJAGRO.NS` while underweighting/engaging `NTPC.NS` (`12.0%`, `-16.32 pp`) and `JSWENERGY.NS` (`5.3%`, `-2.88 pp`)—paired with **GoI Sovereign Green Bonds (`7.10%–7.29%`)** and **Combined Physical Adaptation + Parametric Cover** on coastal port assets (`-81.2%` P99 tail loss).

## How to Reproduce (< 15 Seconds, Offline)
```bash
pip install -r requirements.txt
python3 -m src.run_all            # generates processed data, tables, figures, & HTML dashboard
pytest tests/ -v                  # verifies constraints, risk-transfer physics & deliverables
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
```

## Deliverable Index
- `scope_card.pdf` — Approved 1-page scope card
- `coverage_map.md` — Six-block syllabus evidence matrix (Blocks A–F)
- `src/` & `notebooks/` — Modular Python pipeline (`src/run_all.py`) & 4 ordered notebooks (`01`–`04`)
- `data/` — `download_manifest.json` (SHA-256 checksums), `data_dictionary.csv`, `provenance_and_data_status.md`, `sample/`, `processed/`
- `outputs/` — Publication figures (`figures/`), CSV tables (`tables/`), interactive HTML dashboard (`dashboard/climate_capstone_dashboard.html`)
- `model_card.md` — 1-page model governance, validation & prohibited-uses card
- `decision_memo.pdf` — 2,500–3,500-word executive decision memo
- `presentation.pptx` — 12-slide defense presentation

## Actual Workload Log (vs. 40-Hour Benchmark)
| Activity | Benchmark | Actual Hours | Notes / Deviations |
|---|---:|---:|---|
| Scoping & public sources | 5h | 5.0h | Froze 10 NSE names, ERA5 daily archive, OWID, WDI, GoI SGrB & Paradip disclosures |
| Data assembly & QA (Block B) | 9h | 8.5h | Harmonized FY26 financials (`92.874 INR/USD`) with FY24–FY26 BRSR; audited Scope 3 gaps |
| Valuation & ESG (Blocks A–C) | 8h | 8.5h | Built 10-firm, 4-scenario DCF + pass-through/WACC tornado + 11-claim ESG audit |
| Risk transfer & SGrB policy (D–E) | 8h | 8.0h | 50,000-yr ERA5-calibrated Monte Carlo + empirical `-0.249` wind-rain basis risk + SGrB curve |
| Integration, validation & sensitivity (F) | 5h + 3h | 8.0h | Constrained optimizer, 240-day OOS VaR backtest, EV Spearman cross-check & bootstrap CI |
| Memo, deck, dashboard & QA | 2h | 3.5h | Static interactive HTML dashboard, 3,000-word PDF memo, 12-slide PPTX, `pytest` suite |
| **Total** | **40h** | **41.5h** | Extra 1.5h invested in OOS VaR backtesting and interactive HTML dashboard verification |

## AI-Use Statement (Academic Integrity Disclosure)
- **Tools & Purposes:** Antigravity AI coding assistant was used to build the modular `src/` pipeline, fetch/validate public datasets (`yfinance`, OWID, World Bank, Open-Meteo ERA5), generate notebooks/tests, and format HTML/PDF/PPTX deliverables.
- **Material Prompts:** Prompts instructed sequential completion of the `msd25003` Exam Capstone across all six course blocks using verified Indian public disclosures, reproducible seeds, and explicit uncertainty validation.
- **Verification & Errors Corrected:** All inputs were cross-verified against downloaded raw CSVs and published BRSR/GoI documents. Errors caught and corrected during verification included: (1) replacing an initial single-scalar `cap_weights` redistribution that accidentally increased `JSWENERGY.NS` weight above benchmark with stance-consistent underweight caps (`<0.42` composite score), (2) explaining sign inversion on negative-FCF WACC sensitivity for `NTPC.NS` under `$130/tCO2`, and (3) replacing a hardcoded dashboard P99 percentage (`-90%`) with dynamic computation (`-81.2%`).
