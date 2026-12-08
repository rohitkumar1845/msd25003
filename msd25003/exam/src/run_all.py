"""Master entry point to reproduce the entire msd25003 Exam Capstone pipeline."""
import json
import time
from .config import AS_OF_DATE, ROLL_NUMBER, TAB_DIR
from .data_prep import load_and_clean_data
from .block_a_b_valuation import run_blocks_a_b
from .block_c_esg import run_block_c
from .block_d_risk_transfer import run_block_d
from .block_e_instruments import run_block_e
from .block_f_integration import run_block_f
from .dashboard_builder import build_dashboard


def run_pipeline() -> dict:
    """Execute ingestion, Blocks A-F modeling, validation, and dashboard export."""
    t0 = time.time()
    data = load_and_clean_data()
    ab_res = run_blocks_a_b(data)
    c_res = run_block_c(data)
    d_res = run_block_d(data)
    e_res = run_block_e()
    f_res = run_block_f(data, ab_res, d_res)
    dash_path = build_dashboard(ab_res, c_res, d_res, e_res, f_res)

    summary = {
        "roll_number": ROLL_NUMBER,
        "as_of_date": AS_OF_DATE,
        "runtime_sec": round(time.time() - t0, 2),
        "waci_mcap": ab_res["waci_mcap"],
        "waci_active": f_res["stats_active"]["waci_tco2_per_musd"],
        "waci_reduction_pct": f_res["waci_reduction_pct"],
        "turnover_pct": f_res["turnover_pct"],
        "ev_crosscheck_spearman_rho": ab_res["ev_crosscheck_spearman_rho"],
        "mean_esg_divergence": c_res["mean_divergence"],
        "paradip_no_action_eal_musd": d_res["stat_no_action_eal"],
        "paradip_no_action_p99_musd": d_res["stat_no_action_p99"],
        "paradip_combined_p99_musd": d_res["stat_combined_p99"],
        "sgrb_cumulative_inr_cr": e_res["cumulative_sgrb_inr_cr"],
        "dashboard_path": str(dash_path),
    }
    (TAB_DIR / "pipeline_headline_summary.json").write_text(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    res = run_pipeline()
    print(json.dumps(res, indent=2))
