"""Generate standalone interactive static HTML dashboard (marked educational)."""
import base64
from pathlib import Path
import pandas as pd
from .config import AS_OF_DATE, DASH_DIR, FIG_DIR, TAB_DIR


def _b64_img(name: str) -> str:
    data = (FIG_DIR / name).read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")


def build_dashboard(ab_res: dict, c_res: dict, d_res: dict, e_res: dict, f_res: dict) -> Path:
    """Build single-file interactive HTML dashboard under outputs/dashboard/."""
    alloc = f_res["alloc_df"]
    val = ab_res["val_df"]
    risk = d_res["risk_df"]
    bond = e_res["bond_df"]
    claims = c_res["claims_df"]

    alloc_rows = "\n".join(
        f"<tr><td><strong>{r.ticker}</strong></td><td>{r.sector}</td>"
        f"<td>{r.emis_intensity_tco2_per_musd:,.1f}</td><td>{r.esg_transition_B}/9</td>"
        f"<td>{r.composite_score:.3f}</td><td><span class='pill'>{r.stance}</span></td>"
        f"<td>{r.benchmark_w*100:.1f}%</td><td><strong>{r.climate_aware_w*100:.1f}%</strong></td>"
        f"<td>{r.active_tilt_pp:+.2f} pp</td></tr>"
        for r in alloc.itertuples()
    )

    risk_rows = "\n".join(
        f"<tr><td>{r.regime}</td><td><strong>{r.strategy}</strong></td>"
        f"<td>${r.eal_musd:.2f}M</td><td>${r.p95_musd:.2f}M</td>"
        f"<td>${r.p99_musd:.2f}M</td><td>${r.cvar99_musd:.2f}M</td>"
        f"<td><strong>${r.npv_10yr_total_cost_musd:.2f}M</strong></td></tr>"
        for r in risk.itertuples()
    )

    p99_cut_pct = (d_res["stat_combined_p99"] / d_res["stat_no_action_p99"] - 1.0) * 100
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Exam Capstone Dashboard — msd25003 (Educational)</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; background: #f4f7f9; color: #1a202c; }}
  header {{ background: #0f4c5c; color: #fff; padding: 18px 28px; }}
  header h1 {{ margin: 0 0 4px 0; font-size: 20px; }}
  header p {{ margin: 0; font-size: 13px; opacity: 0.9; }}
  .banner {{ background: #fff3cd; color: #664d03; padding: 8px 28px; font-size: 12.5px; border-bottom: 1px solid #ffecb5; font-weight: 600; }}
  .container {{ max-width: 1220px; margin: 18px auto; padding: 0 20px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin-bottom: 18px; }}
  .kpi {{ background: #fff; border-radius: 8px; padding: 12px 14px; box-shadow: 0 1px 4px rgba(0,0,0,0.07); border-top: 3px solid #0f4c5c; }}
  .kpi .lbl {{ font-size: 11px; color: #4a5568; text-transform: uppercase; }}
  .kpi .val {{ font-size: 19px; font-weight: 700; color: #0f4c5c; margin: 4px 0 2px 0; }}
  .kpi .sub {{ font-size: 11px; color: #718096; }}
  .tabs {{ display: flex; gap: 8px; margin-bottom: 14px; flex-wrap: wrap; }}
  .tab-btn {{ border: 1px solid #cbd5e0; background: #fff; padding: 8px 14px; border-radius: 6px; cursor: pointer; font-weight: 600; color: #2d3748; }}
  .tab-btn.active {{ background: #0f4c5c; color: #fff; border-color: #0f4c5c; }}
  .panel {{ display: none; background: #fff; border-radius: 8px; padding: 18px; box-shadow: 0 1px 4px rgba(0,0,0,0.07); }}
  .panel.active {{ display: block; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; margin: 10px 0; }}
  th {{ background: #0f4c5c; color: #fff; text-align: left; padding: 7px 8px; }}
  td {{ border-bottom: 1px solid #e2e8f0; padding: 6px 8px; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .pill {{ background: #e6fffa; color: #234e52; padding: 2px 7px; border-radius: 10px; font-size: 11px; font-weight: 600; }}
  img {{ max-width: 100%; border: 1px solid #e2e8f0; border-radius: 6px; margin-top: 8px; }}
</style>
</head>
<body>
<header>
  <h1>Climate Risk, Value, and Investing — Integrated Exam Capstone Dashboard (msd25003)</h1>
  <p>Universe: India Power &amp; Agriculture (10 NSE names) · Paradip Port (Flood/Cyclone) · GoI Sovereign Green Bond · As of {AS_OF_DATE}</p>
</header>
<div class="banner">
  EDUCATIONAL CAPSTONE ARTIFACT — Not investment advice, not proprietary ESG ratings, and not verified impact or certified carbon credits.
</div>
<div class="container">
  <div class="kpis">
    <div class="kpi"><div class="lbl">Benchmark WACI</div><div class="val">{f_res['stats_bench']['waci_tco2_per_musd']:,.0f}</div><div class="sub">tCO2e / $M rev (Mkt-Cap)</div></div>
    <div class="kpi"><div class="lbl">Active WACI Reduction</div><div class="val">{f_res['waci_reduction_pct']:+.1f}%</div><div class="sub">To {f_res['stats_active']['waci_tco2_per_musd']:,.0f} (Turnover {f_res['turnover_pct']}%)</div></div>
    <div class="kpi"><div class="lbl">ESG Divergence</div><div class="val">{c_res['mean_divergence']} / 9</div><div class="sub">Peak gap: {c_res['max_divergence_ticker']}</div></div>
    <div class="kpi"><div class="lbl">Paradip P99 Tail Cut</div><div class="val">{p99_cut_pct:.1f}%</div><div class="sub">${d_res['stat_no_action_p99']}M &rarr; ${d_res['stat_combined_p99']}M (Combined)</div></div>
    <div class="kpi"><div class="lbl">GoI SGrB Mobilized</div><div class="val">Rs {e_res['cumulative_sgrb_inr_cr']:,} Cr</div><div class="sub">FY23–FY25 (5Y 7.10% / 10Y 7.29%)</div></div>
  </div>

  <div class="tabs">
    <button class="tab-btn active" onclick="showTab('tabF', this)">Block F: Portfolio Decision</button>
    <button class="tab-btn" onclick="showTab('tabAB', this)">Blocks A–B: Carbon &amp; Valuation</button>
    <button class="tab-btn" onclick="showTab('tabC', this)">Block C: ESG &amp; Claims</button>
    <button class="tab-btn" onclick="showTab('tabD', this)">Block D: Paradip Port Risk</button>
    <button class="tab-btn" onclick="showTab('tabE', this)">Block E: GoI SGrB &amp; Policy</button>
  </div>

  <div id="tabF" class="panel active">
    <h2>Constrained Climate-Aware Portfolio Allocation (15% Cap, &le;35% Turnover)</h2>
    <table>
      <thead><tr><th>Ticker</th><th>Sector</th><th>S1+S2 Int.</th><th>ESG B</th><th>Score</th><th>Stance</th><th>Mkt-Cap W</th><th>Active W</th><th>Tilt</th></tr></thead>
      <tbody>{alloc_rows}</tbody>
    </table>
    <img src="{_b64_img('fig6_block_f_allocation_and_backtest.png')}" alt="Block F Allocation">
  </div>

  <div id="tabAB" class="panel">
    <h2>Portfolio Carbon &amp; 10-Year Transition DCF Scenarios</h2>
    <p>Cross-check Spearman correlation between baseline DCF EV and observed market EV across all 10 holdings: <strong>&rho; = {ab_res['ev_crosscheck_spearman_rho']}</strong> (p = {ab_res['ev_crosscheck_pval']}). For NTPC.NS, tariff pass-through model uncertainty (50% vs 80%, &Delta;EV = ${ab_res['ntpc_model_passthrough_spread_musd']:,.0f}M) dominates the Orderly vs Delayed scenario timing gap (${ab_res['ntpc_scenario_diff_ord_vs_del_musd']:,.0f}M).</p>
    <img src="{_b64_img('fig1_block_ab_carbon_overview.png')}" alt="Block AB Carbon">
    <img src="{_b64_img('fig2_block_ab_valuation_tornado.png')}" alt="Block AB Valuation">
  </div>

  <div id="tabC" class="panel">
    <h2>Constructed ESG Reconciliation (Not Proprietary Ratings) &amp; Stewardship</h2>
    <img src="{_b64_img('fig3_block_c_esg_divergence.png')}" alt="Block C ESG">
  </div>

  <div id="tabD" class="panel">
    <h2>Paradip Port Coastal Cyclone &amp; Flood Risk Transfer (50,000-Yr Simulation)</h2>
    <table>
      <thead><tr><th>Climate Regime</th><th>Strategy</th><th>EAL</th><th>P95</th><th>P99</th><th>CVaR99</th><th>10-Yr Cost NPV</th></tr></thead>
      <tbody>{risk_rows}</tbody>
    </table>
    <img src="{_b64_img('fig4_block_d_paradip_risk.png')}" alt="Block D Paradip Risk">
  </div>

  <div id="tabE" class="panel">
    <h2>Government of India Sovereign Green Bond (SGrB) &amp; Policy Context</h2>
    <p>5Y 7.10% clean price (4 bps greenium): <strong>{e_res['sgrb_5y_price']:.2f}</strong>; 10Y 7.29% clean price: <strong>{e_res['sgrb_10y_price']:.2f}</strong>; Illustrative 25 bps SLB step-up upside: <strong>+{e_res['slb_stepup_delta_pct']:.2f}%</strong>.</p>
    <img src="{_b64_img('fig5_block_e_sgrb_and_policy.png')}" alt="Block E SGrB">
  </div>
</div>
<script>
function showTab(id, btn) {{
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
}}
</script>
</body>
</html>
"""
    out_path = DASH_DIR / "climate_capstone_dashboard.html"
    out_path.write_text(html)
    return out_path
