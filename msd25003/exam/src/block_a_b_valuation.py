"""Blocks A & B: Risk classification, WACI / financed emissions, and 10-year transition DCF valuation."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from .config import AS_OF_DATE, CARBON_SCENARIOS, FIG_DIR, TAB_DIR


def run_blocks_a_b(data: dict) -> dict:
    """Execute Block A framing, Block B carbon analytics, and Blocks A-B transition DCF."""
    univ = data["univ"].copy()
    owid = data["owid"].copy()

    # --- Block A: Exposure & Transmission Classification ---
    block_a = univ[[
        "ticker", "company_name", "sector", "physical_exposure",
        "transition_exposure", "primary_channel", "coastal_port_link", "transmission_note"
    ]].copy()
    block_a.to_csv(TAB_DIR / "block_a_exposure_classification.csv", index=False)

    # --- Block B: Portfolio Carbon Analytics (Market-Cap vs Equal-Weight) ---
    univ["waci_mcap_contrib"] = univ["benchmark_w_mcap"] * univ["emis_intensity_tco2_per_musd"]
    univ["waci_eq_contrib"] = univ["benchmark_w_eq"] * univ["emis_intensity_tco2_per_musd"]
    # Financed emissions per USD 1M invested (EVIC proxy = observed_ev_musd)
    univ["financed_tco2_per_musd_inv"] = univ["scope1_2_tco2e"] / univ["observed_ev_musd"]

    waci_mcap = float(univ["waci_mcap_contrib"].sum())
    waci_eq = float(univ["waci_eq_contrib"].sum())
    fe_mcap = float((univ["benchmark_w_mcap"] * univ["financed_tco2_per_musd_inv"]).sum())
    power_share_waci_mcap = float(
        univ.loc[univ["sector"] == "Power", "waci_mcap_contrib"].sum() / waci_mcap
    )

    carbon_summary = univ[[
        "ticker", "sector", "emissions_fy", "revenue_musd", "observed_ev_musd",
        "scope1_2_tco2e", "emis_intensity_tco2_per_musd", "financed_tco2_per_musd_inv",
        "benchmark_w_mcap", "waci_mcap_contrib", "waci_eq_contrib"
    ]].copy()
    carbon_summary.to_csv(TAB_DIR / "block_b_waci_and_carbon.csv", index=False)

    # --- Blocks A-B: 10-Year Multi-Scenario DCF across all 10 holdings ---
    def dcf_ev(row, scenario_prices, wacc=None, g=0.035, pass_through=0.65, tax=0.25):
        sector = row["sector"]
        if wacc is None:
            wacc = 0.085 if sector == "Power" else 0.095
        # Pure RE (Adani Green) grows faster with zero net carbon-tax penalty
        rev_growth = 0.10 if row["ticker"] == "ADANIGREEN.NS" else 0.05
        maint_capex_pct = 0.08 if sector == "Power" else 0.04
        decarb_rate = 0.035 if sector == "Power" else 0.025

        years = np.arange(1, 11)
        rev = float(row["revenue_musd"]) * (1.0 + rev_growth) ** years
        ebit = rev * float(row["ebit_margin"])
        capex = rev * maint_capex_pct
        prices = np.asarray(scenario_prices, dtype=float)
        emis_path = float(row["scope1_2_tco2e"]) * ((1.0 - decarb_rate) ** (years - 1))
        # Pure renewables / grid benefit slightly from higher carbon prices via clean-power premium
        if row["re_share_pct"] >= 80:
            carbon_cost = -0.02 * rev * (prices / 130.0)
        else:
            carbon_cost = emis_path * prices / 1e6 * (1.0 - pass_through)

        fcf = ebit * (1.0 - tax) - capex - carbon_cost
        disc = (1.0 + wacc) ** years
        term_fcf = max(fcf[-1], 0.0) if row["ticker"] != "NTPC.NS" else fcf[-1]
        ev = float((fcf / disc).sum() + (term_fcf * (1.0 + g) / (wacc - g)) / disc[-1])
        return ev

    val_rows = []
    for _, r in univ.iterrows():
        ev_curr = dcf_ev(r, CARBON_SCENARIOS["current_policies"])
        ev_ccts = dcf_ev(r, CARBON_SCENARIOS["india_ccts_orderly"])
        ev_ord = dcf_ev(r, CARBON_SCENARIOS["ngfs_orderly_nz2050"])
        ev_del = dcf_ev(r, CARBON_SCENARIOS["ngfs_delayed_transition"])
        val_rows.append({
            "ticker": r["ticker"],
            "sector": r["sector"],
            "observed_ev_musd": round(float(r["observed_ev_musd"]), 1),
            "ev_current_policies_musd": round(ev_curr, 1),
            "ev_india_ccts_musd": round(ev_ccts, 1),
            "ev_ngfs_orderly_musd": round(ev_ord, 1),
            "ev_ngfs_delayed_musd": round(ev_del, 1),
            "ccts_impact_pct": round((ev_ccts / ev_curr - 1.0) * 100, 1),
            "orderly_impact_pct": round((ev_ord / ev_curr - 1.0) * 100, 1),
            "delayed_impact_pct": round((ev_del / ev_curr - 1.0) * 100, 1),
        })
    val_df = pd.DataFrame(val_rows)
    val_df.to_csv(TAB_DIR / "block_ab_valuation_scenarios.csv", index=False)

    # Cross-check validation: rank correlation between baseline DCF EV and observed market EV
    rho, pval = spearmanr(val_df["observed_ev_musd"], val_df["ev_current_policies_musd"])

    # Sensitivity & Model-Uncertainty vs Scenario-Difference check on NTPC.NS & TATAPOWER.NS
    ntpc = univ.loc[univ["ticker"] == "NTPC.NS"].iloc[0]
    base_ord = dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"])
    base_del = dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_delayed_transition"])
    scenario_diff = abs(base_ord - base_del)

    sens_cases = [
        ("Scenario: Current Policies vs Orderly", dcf_ev(ntpc, CARBON_SCENARIOS["current_policies"]) - base_ord),
        ("Scenario: Delayed vs Orderly", base_del - base_ord),
        ("Model: Pass-through 50% (vs 65%)", dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], pass_through=0.50) - base_ord),
        ("Model: Pass-through 80% (vs 65%)", dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], pass_through=0.80) - base_ord),
        ("Model: WACC 7.5% (vs 8.5%)", dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], wacc=0.075) - base_ord),
        ("Model: WACC 10.0% (vs 8.5%)", dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], wacc=0.100) - base_ord),
        ("Model: Terminal g 4.0% (vs 3.5%)", dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], g=0.040) - base_ord),
    ]
    sens_df = pd.DataFrame([{"driver": k, "ev_delta_musd": round(v, 1)} for k, v in sens_cases])
    sens_df.to_csv(TAB_DIR / "block_ab_valuation_sensitivity.csv", index=False)

    pt_spread = abs(
        dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], pass_through=0.80)
        - dcf_ev(ntpc, CARBON_SCENARIOS["ngfs_orderly_nz2050"], pass_through=0.50)
    )

    # --- Figure 1: Portfolio Carbon & OWID India vs Peers ---
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.6))
    s_df = univ.sort_values("emis_intensity_tco2_per_musd", ascending=True)
    bar_cols = ["#d95f02" if s == "Power" else "#1b9e77" for s in s_df["sector"]]
    axes[0].barh(s_df["ticker"], s_df["emis_intensity_tco2_per_musd"], color=bar_cols)
    axes[0].set_xscale("log")
    axes[0].set_xlabel("Scope 1+2 Carbon Intensity (tCO2e / USD M revenue, log scale)")
    axes[0].set_title(f"10-Holding Carbon Intensity (Mkt-Cap WACI = {waci_mcap:,.0f} tCO2e/$M)")

    ow_sub = owid[(owid["year"] >= 2000) & (owid["iso_code"].isin(["IND", "CHN", "IDN", "BRA"]))]
    for iso, grp in ow_sub.groupby("iso_code"):
        lw = 2.6 if iso == "IND" else 1.4
        axes[1].plot(grp["year"], grp["co2_per_capita"], lw=lw, label=iso)
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("CO2 per capita (tCO2 / person)")
    axes[1].set_title(f"India vs Emerging Peers Per-Capita CO2 (OWID, As of {AS_OF_DATE})")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig1_block_ab_carbon_overview.png", dpi=160)
    plt.close(fig)

    # --- Figure 2: Valuation Tornado & Scenario Impact ---
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.6))
    v_plot = val_df.sort_values("orderly_impact_pct")
    axes[0].barh(v_plot["ticker"], v_plot["ccts_impact_pct"], height=0.38, align="edge", color="#2b8cbe", label="India CCTS Orderly")
    axes[0].barh(v_plot["ticker"], v_plot["orderly_impact_pct"], height=-0.38, align="edge", color="#e34a33", label="NGFS Orderly NZ2050")
    axes[0].axvline(0, color="black", lw=0.8)
    axes[0].set_xlabel("Modeled Enterprise Value Change vs Current Policies (%)")
    axes[0].set_title(f"10-Yr Transition DCF Impact Across Universe (As of {AS_OF_DATE})")
    axes[0].legend(fontsize=8)

    t_plot = sens_df.sort_values("ev_delta_musd", key=np.abs)
    t_cols = ["#d95f02" if "Model:" in d else "#1f78b4" for d in t_plot["driver"]]
    axes[1].barh(t_plot["driver"], t_plot["ev_delta_musd"], color=t_cols)
    axes[1].axvline(0, color="black", lw=0.8)
    axes[1].set_xlabel("Enterprise Value Delta vs NGFS Orderly Base (USD millions)")
    axes[1].set_title(f"NTPC.NS Tornado: Model Uncertainty vs Scenario Choice")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig2_block_ab_valuation_tornado.png", dpi=160)
    plt.close(fig)

    return {
        "waci_mcap": round(waci_mcap, 1),
        "waci_eq": round(waci_eq, 1),
        "financed_emissions_mcap": round(fe_mcap, 1),
        "power_share_waci_mcap_pct": round(power_share_waci_mcap * 100, 1),
        "ev_crosscheck_spearman_rho": round(float(rho), 3),
        "ev_crosscheck_pval": round(float(pval), 4),
        "ntpc_scenario_diff_ord_vs_del_musd": round(scenario_diff, 1),
        "ntpc_model_passthrough_spread_musd": round(pt_spread, 1),
        "val_df": val_df,
        "sens_df": sens_df,
    }
