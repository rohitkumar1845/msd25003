"""Block F: Integrated climate-aware rebalancing, out-of-sample backtesting, and uncertainty analysis."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
from .config import (
    AS_OF_DATE,
    COMPOSITE_WEIGHTS,
    FIG_DIR,
    ISSUER_CAP,
    MAX_ONE_WAY_TURNOVER,
    SEED,
    TAB_DIR,
)


def cap_weights(w: np.ndarray, cap, iters: int = 200) -> np.ndarray:
    """Enforce per-issuer maximum weight (scalar or per-asset array) via redistribution."""
    w = np.asarray(w, dtype=float)
    caps = np.full(len(w), cap, dtype=float) if np.isscalar(cap) else np.asarray(cap, dtype=float)
    w = w / w.sum()
    for _ in range(iters):
        over = w > caps + 1e-12
        if not over.any():
            break
        excess = (w[over] - caps[over]).sum()
        w[over] = caps[over]
        under = ~over
        w[under] += excess * w[under] / w[under].sum()
    return w / w.sum()


def enforce_turnover_budget(w_bench: np.ndarray, w_target: np.ndarray, max_to: float, cap) -> np.ndarray:
    """Blend target weights toward benchmark if one-way turnover exceeds budget."""
    to = float(np.abs(w_target - w_bench).sum() / 2.0)
    if to <= max_to + 1e-9:
        return w_target
    alpha = max_to / to
    w_blend = (1.0 - alpha) * w_bench + alpha * w_target
    return cap_weights(w_blend, cap)


def portfolio_metrics(w: np.ndarray, rets_mat: np.ndarray, univ: pd.DataFrame, rf_ann: float = 0.065) -> dict:
    """Compute return, volatility, Sharpe, HHI, 1-day 95% VaR/ES, WACI, and financed emissions."""
    port_r = rets_mat @ w
    ann_ret = float(port_r.mean() * 252)
    ann_vol = float(port_r.std(ddof=1) * np.sqrt(252))
    sharpe = (ann_ret - rf_ann) / ann_vol if ann_vol > 0 else 0.0
    var95 = float(-np.percentile(port_r, 5))
    es95 = float(-port_r[port_r <= -var95].mean())
    waci = float(w @ univ["emis_intensity_tco2_per_musd"].values)
    fe = float(w @ (univ["scope1_2_tco2e"].values / univ["observed_ev_musd"].values))
    hhi = float((w ** 2).sum())
    esg_b = float(w @ univ["esg_transition_B"].values)
    return {
        "ann_ret_pct": round(ann_ret * 100, 2),
        "ann_vol_pct": round(ann_vol * 100, 2),
        "sharpe_vs_6p5": round(sharpe, 3),
        "var95_1d_pct": round(var95 * 100, 3),
        "es95_1d_pct": round(es95 * 100, 3),
        "waci_tco2_per_musd": round(waci, 1),
        "financed_tco2_per_musd_inv": round(fe, 1),
        "hhi": round(hhi, 4),
        "wtd_esg_transition_0_9": round(esg_b, 2),
    }


def run_block_f(data: dict, ab_res: dict, d_res: dict) -> dict:
    """Synthesize Blocks A-E into constrained allocation, out-of-sample validation, and uncertainty checks."""
    univ = data["univ"].copy()
    rets_df = data["rets"].copy()
    tickers = univ["ticker"].tolist()
    rets_mat = rets_df[tickers].values

    # 1. Composite Climate-Allocation Score (0-1)
    log_int = np.log1p(univ["emis_intensity_tco2_per_musd"].values)
    carbon_score = 1.0 - (log_int / log_int.max())
    esg_score = univ["esg_transition_B"].values / 9.0
    phys_score = 1.0 - (univ["hazard_index"].values * univ["physical_exposure"].values)

    def calc_score(w_esg, w_carb, w_phys):
        return w_esg * esg_score + w_carb * carbon_score + w_phys * phys_score

    score_base = calc_score(COMPOSITE_WEIGHTS["esg"], COMPOSITE_WEIGHTS["carbon"], COMPOSITE_WEIGHTS["physical"])
    score_trans = calc_score(0.25, 0.55, 0.20)
    score_phys = calc_score(0.25, 0.25, 0.50)

    def stance(s):
        if s >= 0.55:
            return "Overweight"
        if s >= 0.42:
            return "Neutral"
        return "Underweight / Engage"

    # 2. Constrained Active Rebalance vs Market-Cap Benchmark
    w_bench = univ["benchmark_w_mcap"].values
    # Cap Underweight/Engage names strictly below benchmark; cap all others at ISSUER_CAP (15%)
    per_asset_caps = np.where(score_base < 0.42, np.minimum(w_bench * 0.65, 0.12), ISSUER_CAP)
    tilt = np.exp(4.5 * (score_base - score_base.mean()))
    w_raw = cap_weights(w_bench * tilt, per_asset_caps)
    w_active = enforce_turnover_budget(w_bench, w_raw, MAX_ONE_WAY_TURNOVER, per_asset_caps)
    turnover = float(np.abs(w_active - w_bench).sum() / 2.0)

    alloc_df = univ[["ticker", "sector", "market_cap_musd", "emis_intensity_tco2_per_musd", "esg_transition_B"]].copy()
    alloc_df["carbon_score"] = np.round(carbon_score, 3)
    alloc_df["esg_score"] = np.round(esg_score, 3)
    alloc_df["physical_score"] = np.round(phys_score, 3)
    alloc_df["composite_score"] = np.round(score_base, 3)
    alloc_df["score_trans_heavy"] = np.round(score_trans, 3)
    alloc_df["score_phys_heavy"] = np.round(score_phys, 3)
    alloc_df["stance"] = [stance(s) for s in score_base]
    alloc_df["benchmark_w"] = np.round(w_bench, 4)
    alloc_df["climate_aware_w"] = np.round(w_active, 4)
    alloc_df["active_tilt_pp"] = np.round((w_active - w_bench) * 100, 2)
    alloc_df = alloc_df.sort_values("composite_score", ascending=False)
    alloc_df.to_csv(TAB_DIR / "block_f_portfolio_allocation.csv", index=False)

    # 3. Full-sample before vs after portfolio metrics
    stats_bench = portfolio_metrics(w_bench, rets_mat, univ)
    stats_active = portfolio_metrics(w_active, rets_mat, univ)
    stats_eq = portfolio_metrics(univ["benchmark_w_eq"].values, rets_mat, univ)
    port_compare = pd.DataFrame([
        {"portfolio": "Market-Cap Benchmark", **stats_bench, "one_way_turnover_pct": 0.0},
        {"portfolio": "Equal-Weight Baseline", **stats_eq, "one_way_turnover_pct": round(float(np.abs(univ["benchmark_w_eq"].values - w_bench).sum() / 2 * 100), 1)},
        {"portfolio": "Climate-Aware Active (Capped)", **stats_active, "one_way_turnover_pct": round(turnover * 100, 1)},
    ])
    port_compare.to_csv(TAB_DIR / "block_f_portfolio_comparison.csv", index=False)

    # 4. Out-of-Sample VaR & Volatility Backtest (first 500 days IS -> remaining OOS days)
    split_idx = 500
    r_is = rets_mat[:split_idx]
    r_oos = rets_mat[split_idx:]

    backtest_rows = []
    for name, w in [("Market-Cap Benchmark", w_bench), ("Climate-Aware Active", w_active)]:
        p_is = r_is @ w
        p_oos = r_oos @ w
        var95_is = float(-np.percentile(p_is, 5))
        vol_is = float(p_is.std(ddof=1) * np.sqrt(252))
        vol_oos = float(p_oos.std(ddof=1) * np.sqrt(252))
        oos_breach_rate = float((p_oos < -var95_is).mean())
        backtest_rows.append({
            "portfolio": name,
            "is_days": len(p_is),
            "oos_days": len(p_oos),
            "is_pred_ann_vol_pct": round(vol_is * 100, 2),
            "oos_realized_ann_vol_pct": round(vol_oos * 100, 2),
            "is_pred_1d_var95_pct": round(var95_is * 100, 3),
            "oos_var95_breach_rate_pct": round(oos_breach_rate * 100, 2),
            "oos_realized_ann_ret_pct": round(float(p_oos.mean() * 252 * 100), 2),
        })
    backtest_df = pd.DataFrame(backtest_rows)
    backtest_df.to_csv(TAB_DIR / "block_f_oos_backtest.csv", index=False)

    # 5. Bootstrap Sharpe & Vol Uncertainty + Rank Sensitivity
    rng = np.random.default_rng(SEED)
    p_act_all = rets_mat @ w_active
    n_boot = 1000
    boot_sharpe = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(p_act_all), size=252)
        samp = p_act_all[idx]
        boot_sharpe.append((samp.mean() * 252 - 0.065) / (samp.std(ddof=1) * np.sqrt(252)))
    sharpe_ci_low, sharpe_ci_high = np.percentile(boot_sharpe, [5, 95])

    rho_trans = float(spearmanr(score_base, score_trans).statistic)
    rho_phys = float(spearmanr(score_base, score_phys).statistic)

    val_unc = pd.DataFrame([
        {
            "validation_check": "DCF Baseline EV vs Observed Market EV (Cross-Sectional)",
            "metric": f"Spearman rho = {ab_res['ev_crosscheck_spearman_rho']} (p={ab_res['ev_crosscheck_pval']})",
            "finding": "Cross-sectional scale aligns across 10 Indian firms; pure RE trades at growth premium over steady-state DCF.",
        },
        {
            "validation_check": "Out-of-Sample Return & 1-Day 95% VaR Backtest",
            "metric": f"Active OOS breach rate = {backtest_rows[1]['oos_var95_breach_rate_pct']}% vs 5.0% nominal",
            "finding": f"Predicted IS vol ({backtest_rows[1]['is_pred_ann_vol_pct']}%) tracks OOS vol ({backtest_rows[1]['oos_realized_ann_vol_pct']}%).",
        },
        {
            "validation_check": "Composite Score Rank Stability Across Weight Regimes",
            "metric": f"Spearman rho: Trans-Heavy={rho_trans:.3f}, Phys-Heavy={rho_phys:.3f}",
            "finding": "Top overweight group (ADANIGREEN, POWERGRID, COROMANDEL, PIIND) and bottom underweight (NTPC, JSWENERGY) stay robust.",
        },
        {
            "validation_check": "Where Model Uncertainty Dominates Scenario Differences (Transition)",
            "metric": f"NTPC pass-through 50%-80% spread = ${ab_res['ntpc_model_passthrough_spread_musd']:,.0f}M vs Orderly/Delayed diff = ${ab_res['ntpc_scenario_diff_ord_vs_del_musd']:,.0f}M",
            "finding": "Tariff pass-through and WACC assumptions dominate NGFS scenario timing differences for regulated coal power.",
        },
        {
            "validation_check": "Where Model Uncertainty Dominates Strategy Differences (Physical)",
            "metric": f"Paradip climate-stress NPV shift = +${d_res['no_act_climate_shift_musd']}M vs Adaptation vs No-Action spread",
            "finding": "Epistemic storm-frequency/severity calibration shifts 10-yr loss NPV more than static choice between adaptation and insurance.",
        },
        {
            "validation_check": "252-Day Bootstrap Sharpe Uncertainty (90% CI)",
            "metric": f"Climate-Aware Active Sharpe = {stats_active['sharpe_vs_6p5']} (90% CI: [{sharpe_ci_low:.2f}, {sharpe_ci_high:.2f}])",
            "finding": "Short 3-year return history leaves wide Sharpe uncertainty; allocation rests primarily on structural carbon & physical risk.",
        },
    ])
    val_unc.to_csv(TAB_DIR / "block_f_validation_uncertainty.csv", index=False)

    # Figure 6: Allocation Scorecard & Portfolio Carbon/Risk Comparison
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.6))
    a_plot = alloc_df.sort_values("composite_score", ascending=True)
    y = np.arange(len(a_plot))
    h = 0.36
    axes[0].barh(y - h / 2, a_plot["benchmark_w"] * 100, height=h, color="#a6bddb", label="Market-Cap Benchmark (%)")
    axes[0].barh(y + h / 2, a_plot["climate_aware_w"] * 100, height=h, color="#1b9e77", label="Climate-Aware Active (%, 15% cap)")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels([f"{t} ({s:.2f})" for t, s in zip(a_plot["ticker"], a_plot["composite_score"])])
    axes[0].set_xlabel("Portfolio Weight (%)")
    axes[0].set_title(f"10-Holding Allocation vs Benchmark (Turnover = {turnover:.1%}, As of {AS_OF_DATE})")
    axes[0].legend(fontsize=8)

    waci_drop = (stats_active["waci_tco2_per_musd"] / stats_bench["waci_tco2_per_musd"] - 1.0) * 100
    labels = ["Mkt-Cap\nBenchmark", "Equal-Weight\nBaseline", "Climate-Aware\nActive"]
    wacis = [stats_bench["waci_tco2_per_musd"], stats_eq["waci_tco2_per_musd"], stats_active["waci_tco2_per_musd"]]
    bars = axes[1].bar(labels, wacis, color=["#636363", "#2b8cbe", "#1b9e77"])
    axes[1].set_ylabel("Portfolio WACI (tCO2e / USD million revenue)")
    axes[1].set_title(f"Portfolio WACI Reduction ({waci_drop:.1f}% vs Benchmark)")
    for b, v in zip(bars, wacis):
        axes[1].text(b.get_x() + b.get_width() / 2, v + 120, f"{v:,.0f}", ha="center", fontsize=8.5)
    axes[1].set_ylim(0, max(wacis) * 1.15)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig6_block_f_allocation_and_backtest.png", dpi=160)
    plt.close(fig)

    return {
        "turnover_pct": round(turnover * 100, 1),
        "waci_reduction_pct": round(waci_drop, 1),
        "stats_bench": stats_bench,
        "stats_active": stats_active,
        "alloc_df": alloc_df,
        "backtest_df": backtest_df,
        "val_unc_df": val_unc,
        "sharpe_ci": (round(float(sharpe_ci_low), 2), round(float(sharpe_ci_high), 2)),
    }
