from pathlib import Path
import json
import pandas as pd

EXAM_DIR = Path(__file__).resolve().parents[1]


def test_exam_deliverables_and_tables_exist():
    required = [
        "README.md",
        "requirements.txt",
        "scope_card.pdf",
        "coverage_map.md",
        "model_card.md",
        "decision_memo.pdf",
        "presentation.pptx",
        "data/download_manifest.json",
        "data/data_dictionary.csv",
        "data/provenance_and_data_status.md",
        "data/sample/exam_universe_msd25003.csv",
        "data/processed/universe_clean.csv",
        "data/processed/daily_returns.csv",
        "outputs/dashboard/climate_capstone_dashboard.html",
        "outputs/tables/block_a_exposure_classification.csv",
        "outputs/tables/block_b_waci_and_carbon.csv",
        "outputs/tables/block_ab_valuation_scenarios.csv",
        "outputs/tables/block_c_esg_reconciliation.csv",
        "outputs/tables/block_d_paradip_risk_transfer.csv",
        "outputs/tables/block_e_bond_and_policy.csv",
        "outputs/tables/block_f_portfolio_allocation.csv",
        "outputs/tables/block_f_validation_uncertainty.csv",
        "outputs/figures/fig1_block_ab_carbon_overview.png",
        "outputs/figures/fig2_block_ab_valuation_tornado.png",
        "outputs/figures/fig3_block_c_esg_divergence.png",
        "outputs/figures/fig4_block_d_paradip_risk.png",
        "outputs/figures/fig5_block_e_sgrb_and_policy.png",
        "outputs/figures/fig6_block_f_allocation_and_backtest.png",
    ]
    for rel in required:
        assert (EXAM_DIR / rel).exists(), f"Missing Exam deliverable/output: {rel}"


def test_universe_and_constraints():
    alloc = pd.read_csv(EXAM_DIR / "outputs/tables/block_f_portfolio_allocation.csv")
    assert len(alloc) == 10
    assert set(alloc["sector"]) == {"Power", "Agriculture"}
    assert abs(alloc["benchmark_w"].sum() - 1.0) < 1e-3
    assert abs(alloc["climate_aware_w"].sum() - 1.0) < 1e-3
    assert alloc["climate_aware_w"].max() <= 0.15 + 1e-6

    comp = pd.read_csv(EXAM_DIR / "outputs/tables/block_f_portfolio_comparison.csv").set_index("portfolio")
    assert comp.loc["Climate-Aware Active (Capped)", "waci_tco2_per_musd"] < comp.loc["Market-Cap Benchmark", "waci_tco2_per_musd"]
    assert comp.loc["Climate-Aware Active (Capped)", "one_way_turnover_pct"] <= 35.0 + 1e-6


def test_risk_transfer_and_valuation_physics():
    risk = pd.read_csv(EXAM_DIR / "outputs/tables/block_d_paradip_risk_transfer.csv")
    stat = risk[risk["regime"].str.startswith("Stationary")].set_index("strategy")
    assert stat.loc["adaptation", "eal_musd"] < stat.loc["no_action", "eal_musd"]
    assert stat.loc["combined", "p99_musd"] < stat.loc["no_action", "p99_musd"]

    val = pd.read_csv(EXAM_DIR / "outputs/tables/block_ab_valuation_scenarios.csv").set_index("ticker")
    assert val.loc["NTPC.NS", "ev_current_policies_musd"] > val.loc["NTPC.NS", "ev_ngfs_orderly_musd"]
    assert val.loc["ADANIGREEN.NS", "ev_ngfs_orderly_musd"] > val.loc["ADANIGREEN.NS", "ev_current_policies_musd"]

    manifest = json.loads((EXAM_DIR / "data/download_manifest.json").read_text())
    assert manifest["roll_number"] == "msd25003"
    assert len(manifest["sources"]) >= 5
