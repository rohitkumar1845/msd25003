# Practice Capstone — Integrated Climate-Investment Workflow (`msd25003`)

**Course:** Climate Risk, Value, and Investing · **Component:** Practice Capstone (10%, 20 marks)  
**Roll Number:** `msd25003` · **As-of Date:** `2026-12-03`  
**Assigned Universe:** South Asia (India) · Power & Agriculture · Coastal Port (`Paradip Port, Odisha` — flood/cyclone) · Sovereign Green Bond (`Government of India SGrB`)

> **Claim Boundary:** This is an **educational capstone model** — **not investment advice**, **not proprietary ESG ratings**, and **not verified impact or certified credits**.

## One-Line Decision
Overweight **Coromandel International (`40%`, composite score `0.557`)**, hold neutral **Chambal Fertilisers (`25%`, `0.467`)** and **Tata Power (`20%`, `0.429`)**, underweight/engage **NTPC (`15%`, `0.314`)**, anchor the resilient fixed-income sleeve in **Government of India Sovereign Green Bonds (`7.10%–7.29%`)**, and require **physical adaptation capex (`$4.0M/terminal`)** alongside parametric transfer for coastal port/terminal assets.

## Repository Layout (`practice/`)
- `notebooks/practice_capstone.ipynb` — End-to-end 7-stage notebook covering Blocks A–F (runs top-to-bottom offline on committed sample data, seed `7`).
- `coverage_map.md` — Block-by-block evidence mapping (Blocks A–F).
- `data/download_manifest.json` — Source URLs, retrieval date (`2026-12-03`), licences, units, coverage, and SHA-256 checksums.
- `data/data_dictionary.csv` — Field definitions, units, sources, and derived formulas.
- `data/sample/` — Committed real public subsets (Yahoo Finance FY26 financials & 3Y NSE prices, SEBI BRSR disclosures, OWID India CO2, World Bank WDI, Open-Meteo ERA5 Paradip annual data).
- `tests/test_practice_pipeline.py` — Automated `pytest` verification suite.
- `outputs/{figures,tables}/` — Reproducible charts and CSV tables.
- `decision_memo.pdf` — 2–3 page integrated practice decision memo.

## How to Run (Offline & Reproducible)
```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/practice_capstone.ipynb
pytest tests/test_practice_pipeline.py -v
```

## AI-Use Statement (Academic Integrity Disclosure)
- **Tools & Purposes:** Antigravity AI assistant was used to structure data-retrieval scripts (Yahoo Finance, OWID, World Bank, Open-Meteo ERA5), build the notebook scaffold, write `pytest` assertions, and format HTML/PDF deliverables.
- **Material Prompts:** Prompts requested sequential completion of the `msd25003` Practice Capstone using real verified public disclosures for Indian Power & Agriculture issuers, Paradip Port cyclone/flood data, and India Sovereign Green Bonds.
- **Verification & Corrections:** All financial numbers (`92.874 INR/USD`, FY26 revenue/EBIT/debt/capex), BRSR Scope 1+2 emissions, and ERA5 extreme wind/rainfall statistics were cross-checked directly against downloaded CSVs and published corporate/government disclosures. Initial negative baseline DCF enterprise values caused by including growth capex in steady-state FCF were identified and corrected by separating sustaining maintenance capex (`8.5%` of revenue) from expansion capex, and active portfolio weights were aligned monotonically with the composite score.
