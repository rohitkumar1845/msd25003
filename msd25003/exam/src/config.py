"""Configuration, universe constants, and scenario parameters for Exam Capstone (msd25003)."""
from pathlib import Path

AS_OF_DATE = "2026-12-03"
ROLL_NUMBER = "msd25003"
SEED = 42

EXAM_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = EXAM_ROOT / "data" / "sample"
PROC_DIR = EXAM_ROOT / "data" / "processed"
FIG_DIR = EXAM_ROOT / "outputs" / "figures"
TAB_DIR = EXAM_ROOT / "outputs" / "tables"
DASH_DIR = EXAM_ROOT / "outputs" / "dashboard"

for _d in (PROC_DIR, FIG_DIR, TAB_DIR, DASH_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# NGFS Phase V-inspired 10-year (2026-2035) carbon price trajectories (USD / tCO2)
CARBON_SCENARIOS = {
    "current_policies": [5.0] * 10,
    "india_ccts_orderly": [12.0, 16.0, 21.0, 26.0, 32.0, 38.0, 44.0, 50.0, 56.0, 62.0],
    "ngfs_orderly_nz2050": [25.0, 36.0, 48.0, 60.0, 72.0, 84.0, 96.0, 108.0, 119.0, 130.0],
    "ngfs_delayed_transition": [5.0, 5.0, 5.0, 8.0, 20.0, 55.0, 95.0, 130.0, 158.0, 180.0],
}

# Portfolio rebalancing constraints (Block F)
ISSUER_CAP = 0.15
MAX_ONE_WAY_TURNOVER = 0.35
COMPOSITE_WEIGHTS = {"esg": 0.35, "carbon": 0.35, "physical": 0.30}
