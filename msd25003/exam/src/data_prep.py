"""Stage B ingestion, standardization, and data-quality auditing."""
import numpy as np
import pandas as pd
from .config import SAMPLE_DIR, PROC_DIR, TAB_DIR


def load_and_clean_data():
    """Load frozen sample datasets, standardize units/returns, and export processed tables."""
    univ = pd.read_csv(SAMPLE_DIR / "exam_universe_msd25003.csv")
    prices = pd.read_csv(SAMPLE_DIR / "equity_prices_3y.csv", index_col=0, parse_dates=True).sort_index()
    owid = pd.read_csv(SAMPLE_DIR / "owid_india_peers_co2.csv")
    wb = pd.read_csv(SAMPLE_DIR / "worldbank_india_indicators.csv")
    era5_daily = pd.read_csv(SAMPLE_DIR / "era5_paradip_daily_1995_2025.csv", parse_dates=["time"])
    era5_annual = pd.read_csv(SAMPLE_DIR / "era5_paradip_annual_1995_2025.csv")

    # Compute daily simple returns aligned across all 10 equities + Nifty 50 (^NSEI)
    tickers = univ["ticker"].tolist()
    px_sub = prices[tickers + ["^NSEI"]].ffill().dropna()
    rets = px_sub.pct_change().dropna()

    # Observed market EV = Market Cap + Total Debt
    univ["observed_ev_musd"] = (univ["market_cap_musd"] + univ["total_debt_musd"]).round(2)
    univ["ebit_margin"] = (univ["ebit_musd"] / univ["revenue_musd"]).round(4)
    univ["net_debt_to_ebit"] = (univ["total_debt_musd"] / univ["ebit_musd"]).round(2)
    univ["s3_disclosed_flag"] = univ["scope3_tco2e"].notna()
    univ["fy_lag_years"] = univ["emissions_fy"].map({"FY26": 0, "FY25": 1, "FY24": 2})

    # Data quality audit table
    dq = univ[[
        "ticker", "sector", "fy_period_end", "emissions_fy", "fy_lag_years",
        "s3_disclosed_flag", "brsr_assurance", "source_brsr"
    ]].copy()
    dq["price_obs_days"] = len(rets)
    dq["price_missing_pct"] = [round(float(prices[t].isna().mean() * 100), 2) for t in tickers]

    univ.to_csv(PROC_DIR / "universe_clean.csv", index=False)
    rets.to_csv(PROC_DIR / "daily_returns.csv")
    dq.to_csv(TAB_DIR / "block_b_data_quality_report.csv", index=False)

    return {
        "univ": univ,
        "prices": px_sub,
        "rets": rets,
        "owid": owid,
        "wb": wb,
        "era5_daily": era5_daily,
        "era5_annual": era5_annual,
        "dq": dq,
    }
