from pathlib import Path
import json
import pandas as pd

PRAC_DIR = Path(__file__).resolve().parents[1]


def test_required_files_exist():
    for rel in [
        "README.md",
        "coverage_map.md",
        "requirements.txt",
        "data/download_manifest.json",
        "data/data_dictionary.csv",
        "data/sample/practice_universe_msd25003.csv",
        "notebooks/practice_capstone.ipynb",
        "outputs/tables/stage1_exposure_classification.csv",
        "outputs/tables/stage2_data_quality_and_waci.csv",
        "outputs/tables/stage3_transition_valuation.csv",
        "outputs/tables/stage4_esg_and_claims.csv",
        "outputs/tables/stage5_paradip_risk_transfer.csv",
        "outputs/tables/stage6_bond_analysis.csv",
        "outputs/tables/stage7_decision_ranking.csv",
        "outputs/figures/fig1_portfolio_carbon_waci.png",
        "outputs/figures/fig2_valuation_sensitivity.png",
        "outputs/figures/fig3_esg_divergence.png",
        "outputs/figures/fig4_paradip_exceedance.png",
        "outputs/figures/fig5_integration_scorecard.png",
    ]:
        assert (PRAC_DIR / rel).exists(), f"Missing artifact: {rel}"


def test_manifest_and_universe():
    manifest = json.loads((PRAC_DIR / "data/download_manifest.json").read_text())
    assert manifest["roll_number"] == "msd25003"
    assert len(manifest["sources"]) >= 4
    df = pd.read_csv(PRAC_DIR / "data/sample/practice_universe_msd25003.csv")
    assert len(df) == 4
    assert set(df["sector"]) == {"Power", "Agriculture"}
    assert abs(df["weight"].sum() - 1.0) < 1e-9


def test_outputs_consistency():
    val = pd.read_csv(PRAC_DIR / "outputs/tables/stage3_transition_valuation.csv")
    evs = val["ev_musd"].tolist()
    assert evs[0] > evs[2], "NGFS $120 carbon price must reduce EV vs $5 no-action"

    risk = pd.read_csv(PRAC_DIR / "outputs/tables/stage5_paradip_risk_transfer.csv").set_index("case")
    assert risk.loc["adaptation", "eal_musd"] < risk.loc["no_action", "eal_musd"]
    assert risk.loc["combined", "eal_musd"] <= risk.loc["adaptation", "eal_musd"]

    dec = pd.read_csv(PRAC_DIR / "outputs/tables/stage7_decision_ranking.csv")
    assert abs(dec["recommended_weight"].sum() - 1.0) < 1e-9
