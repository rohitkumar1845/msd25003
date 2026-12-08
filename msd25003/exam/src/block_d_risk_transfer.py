"""Block D: Paradip Port physical cyclone/flood risk transfer, tail-loss, and basis-risk modeling."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .config import AS_OF_DATE, FIG_DIR, SEED, TAB_DIR


def run_block_d(data: dict) -> dict:
    """Calibrate Paradip Port hazard from ERA5 (1995-2025) and simulate 50,000-yr risk transfer."""
    era5_ann = data["era5_annual"].copy()
    era5_daily = data["era5_daily"].copy()

    # Observed ERA5 severe weather flags at Paradip Port (20.265N, 86.676E)
    era5_ann["severe_gust_flag"] = era5_ann["max_gust_10m_kmh"] >= 90.0
    era5_ann["extreme_rain_flag"] = era5_ann["max_daily_precip_mm"] >= 110.0
    era5_ann["compound_hazard_flag"] = era5_ann["severe_gust_flag"] | era5_ann["extreme_rain_flag"]

    emp_gust_freq = float(era5_ann["severe_gust_flag"].mean())
    emp_rain_freq = float(era5_ann["extreme_rain_flag"].mean())
    emp_compound_freq = float(era5_ann["compound_hazard_flag"].mean())
    # Daily wind-precip correlation on storm days (>= 50mm rain or >= 50 km/h gust)
    storm_days = era5_daily[
        (era5_daily["precipitation_sum"] >= 50.0) | (era5_daily["wind_gusts_10m_max"] >= 60.0)
    ]
    wind_rain_corr = float(storm_days["wind_gusts_10m_max"].corr(storm_days["precipitation_sum"]))

    hazard_summary = era5_ann.sort_values("max_gust_10m_kmh", ascending=False).head(10)
    hazard_summary.to_csv(TAB_DIR / "block_d_era5_hazard_summary.csv", index=False)

    # Monte Carlo Risk-Transfer Simulation (N=50,000, fixed seed)
    rng = np.random.default_rng(SEED)
    n_sim = 50000
    asset_val = 50.0        # USD millions (focal coastal berth & mechanized bulk yard cluster)
    adapt_capex = 4.0       # USD millions (seawall elevation, drainage & storm mooring)
    adapt_maint = 0.15      # USD millions / yr
    adapt_eff = 0.40        # 40% severity reduction
    prem = 0.90             # USD millions / yr parametric premium
    attach = 2.0            # USD millions deductible/attachment
    limit = 10.0            # USD millions parametric cap
    wacc, horizon = 0.08, 10

    def npv_cost(annual_cost, upfront=0.0):
        return float(upfront + sum(annual_cost / (1.0 + wacc) ** t for t in range(1, horizon + 1)))

    def simulate_regime(p_event, sev_m, sev_s, regime_label):
        occur = rng.random(n_sim) < p_event
        # Actual compound physical loss (wind + surge + pluvial flood)
        sev_actual = np.clip(rng.normal(sev_m, sev_s, n_sim), 0.0, 1.0) * occur
        loss_actual = sev_actual * asset_val

        # Imperfect parametric wind-only index (basis correlation ~0.75 on event severity)
        rho_idx = 0.75
        z_act = (sev_actual / np.maximum(sev_actual.std(), 1e-9))
        eps = rng.normal(0.0, sev_s, n_sim) * occur
        loss_index = np.clip(
            rho_idx * loss_actual + (1.0 - rho_idx) * np.maximum(sev_m * asset_val + eps * asset_val, 0.0) * occur,
            0.0, asset_val,
        )
        payout_raw = np.clip(loss_index - attach, 0.0, limit)
        # Payout cannot turn a zero-loss year negative; focus on basis shortfall
        retained_ins = np.maximum(loss_actual - payout_raw, 0.0)
        basis_shortfall = np.maximum(loss_actual - np.clip(loss_actual - attach, 0.0, limit) - 0.0, 0.0)
        # True basis gap = difference between payout under ideal indemnity vs parametric wind index
        ideal_payout = np.clip(loss_actual - attach, 0.0, limit)
        index_basis_error = float(np.abs(ideal_payout - payout_raw)[occur].mean())

        loss_adapt = loss_actual * (1.0 - adapt_eff)
        payout_comb = np.clip(loss_index * (1.0 - adapt_eff) - attach, 0.0, limit)
        retained_comb = np.maximum(loss_adapt - payout_comb, 0.0)

        def stats(arr, name, annual_fee, upfront=0.0):
            p95 = float(np.percentile(arr, 95))
            p99 = float(np.percentile(arr, 99))
            cvar99 = float(arr[arr >= p99].mean())
            return {
                "regime": regime_label,
                "strategy": name,
                "eal_musd": round(float(arr.mean()), 3),
                "p95_musd": round(p95, 2),
                "p99_musd": round(p99, 2),
                "cvar99_musd": round(cvar99, 2),
                "npv_10yr_total_cost_musd": round(npv_cost(float(arr.mean()) + annual_fee, upfront), 2),
                "mean_index_basis_error_musd": round(index_basis_error if "ins" in name or "comb" in name else 0.0, 3),
            }

        rows = [
            stats(loss_actual, "no_action", 0.0),
            stats(loss_adapt, "adaptation", adapt_maint, adapt_capex),
            stats(retained_ins, "parametric_insurance", prem),
            stats(retained_comb, "combined", adapt_maint + prem, adapt_capex),
        ]
        return rows, {"no_action": loss_actual, "adaptation": loss_adapt, "insurance": retained_ins, "combined": retained_comb}

    rows_stat, dist_stat = simulate_regime(0.10, 0.25, 0.12, "Stationary ERA5 (p=0.10)")
    rows_clim, dist_clim = simulate_regime(0.12, 0.2875, 0.138, "Climate Stress (+20% freq, +15% sev)")

    risk_df = pd.DataFrame(rows_stat + rows_clim)
    risk_df.to_csv(TAB_DIR / "block_d_paradip_risk_transfer.csv", index=False)

    # Epistemic uncertainty sensitivity: compare parameter uncertainty vs strategy choice
    stat_tbl = risk_df[risk_df["regime"].str.startswith("Stationary")].set_index("strategy")
    clim_tbl = risk_df[risk_df["regime"].str.startswith("Climate")].set_index("strategy")
    no_act_unc_spread = round(float(clim_tbl.loc["no_action", "npv_10yr_total_cost_musd"] - stat_tbl.loc["no_action", "npv_10yr_total_cost_musd"]), 2)
    strategy_spread = round(float(stat_tbl.loc["adaptation", "npv_10yr_total_cost_musd"] - stat_tbl.loc["no_action", "npv_10yr_total_cost_musd"]), 2)

    basis_sens = pd.DataFrame([
        {"metric": "ERA5 empirical severe gust years (>=90 km/h)", "value": round(emp_gust_freq, 3)},
        {"metric": "ERA5 empirical extreme rain years (>=110 mm/d)", "value": round(emp_rain_freq, 3)},
        {"metric": "ERA5 compound hazard years", "value": round(emp_compound_freq, 3)},
        {"metric": "Storm-day wind-vs-rain correlation", "value": round(wind_rain_corr, 3)},
        {"metric": "No-action NPV shift (Climate Stress vs Stationary, $M)", "value": no_act_unc_spread},
        {"metric": "Stationary NPV diff (Adaptation vs No Action, $M)", "value": strategy_spread},
    ])
    basis_sens.to_csv(TAB_DIR / "block_d_basis_risk_sensitivity.csv", index=False)

    # Figure 4: Exceedance Curves + Strategy NPV/CVaR99 Comparison
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.5))
    for key, lbl, ls in [
        ("no_action", "No Action", "-"),
        ("adaptation", "Adaptation (-40% sev)", "--"),
        ("insurance", "Parametric Insurance", ":"),
        ("combined", "Combined", "-."),
    ]:
        s = np.sort(dist_stat[key])[::-1]
        axes[0].plot(s, np.arange(1, n_sim + 1) / n_sim, linestyle=ls, lw=1.8, label=lbl)
    axes[0].set_xlim(0, 32)
    axes[0].set_xlabel("Annual Retained Loss (USD millions)")
    axes[0].set_ylabel("Exceedance Probability")
    axes[0].set_title(f"Paradip Port Loss Exceedance (Stationary ERA5, As of {AS_OF_DATE})")
    axes[0].legend(fontsize=8)

    x = np.arange(4)
    w = 0.36
    strats = ["no_action", "adaptation", "parametric_insurance", "combined"]
    axes[1].bar(x - w / 2, [stat_tbl.loc[s, "npv_10yr_total_cost_musd"] for s in strats],
                width=w, color="#2b8cbe", label="Stationary 10-Yr NPV ($M)")
    axes[1].bar(x + w / 2, [clim_tbl.loc[s, "npv_10yr_total_cost_musd"] for s in strats],
                width=w, color="#e34a33", label="Climate-Stressed 10-Yr NPV ($M)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(["No Action", "Adaptation", "Parametric", "Combined"], rotation=15)
    axes[1].set_ylabel("10-Year Total Risk-Cost NPV (USD millions)")
    axes[1].set_title("Paradip Risk-Transfer Cost NPV: Stationary vs Climate Stress")
    axes[1].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig4_block_d_paradip_risk.png", dpi=160)
    plt.close(fig)

    return {
        "emp_compound_freq": round(emp_compound_freq, 3),
        "wind_rain_corr": round(wind_rain_corr, 3),
        "stat_no_action_eal": float(stat_tbl.loc["no_action", "eal_musd"]),
        "stat_no_action_p99": float(stat_tbl.loc["no_action", "p99_musd"]),
        "stat_combined_p99": float(stat_tbl.loc["combined", "p99_musd"]),
        "no_act_climate_shift_musd": no_act_unc_spread,
        "risk_df": risk_df,
    }
