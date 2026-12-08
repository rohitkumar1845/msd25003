"""Block E: India Sovereign Green Bond (SGrB) pricing, greenium sensitivity, and policy synthesis."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .config import AS_OF_DATE, FIG_DIR, TAB_DIR


def _bond_price_and_dv01(face, coupon, mat_years, yld):
    cfs = [face * coupon] * (mat_years - 1) + [face * (1.0 + coupon)]
    px = sum(cf / (1.0 + yld) ** (t + 1) for t, cf in enumerate(cfs))
    px_up = sum(cf / (1.0 + yld + 0.0001) ** (t + 1) for t, cf in enumerate(cfs))
    px_dn = sum(cf / (1.0 + yld - 0.0001) ** (t + 1) for t, cf in enumerate(cfs))
    dv01 = (px_dn - px_up) / 2.0
    return float(px), float(dv01)


def run_block_e() -> dict:
    """Analyze GoI SGrB 5Y/10Y structure, greenium, SLB step-up counterfactual, and Indian policy."""
    # Observed GoI Sovereign Green Bond issuance scale (INR crore) & inaugural coupons
    issuance_df = pd.DataFrame([
        {"fiscal_year": "FY2022-23", "issuance_inr_cr": 16000, "coupon_5y_pct": 7.10, "coupon_10y_pct": 7.29, "spo_rating": "CICERO Medium Green / Good Gov"},
        {"fiscal_year": "FY2023-24", "issuance_inr_cr": 20000, "coupon_5y_pct": 7.10, "coupon_10y_pct": 7.29, "spo_rating": "CICERO Medium Green / CAG Audited"},
        {"fiscal_year": "FY2024-25", "issuance_inr_cr": 21697, "coupon_5y_pct": 7.10, "coupon_10y_pct": 7.29, "spo_rating": "CICERO Medium Green / CAG Audited"},
    ])
    issuance_df.to_csv(TAB_DIR / "block_e_sgrb_issuance_history.csv", index=False)

    # Bond valuation & greenium / step-up counterfactual table
    cases = [
        ("GoI SGrB 5Y (Observed UoP, 4 bps greenium)", 100.0, 0.0710, 5, 0.0696),
        ("GoI SGrB 5Y (No greenium, 7.00% sovereign curve)", 100.0, 0.0710, 5, 0.0700),
        ("GoI SGrB 10Y (Observed UoP, 4 bps greenium)", 100.0, 0.0729, 10, 0.0716),
        ("GoI SGrB 10Y (No greenium, 7.20% sovereign curve)", 100.0, 0.0729, 10, 0.0720),
        ("Illustrative 5Y SLB Counterfactual (Target Met, 7.10%)", 100.0, 0.0710, 5, 0.0700),
        ("Illustrative 5Y SLB Counterfactual (+25 bps Step-Up)", 100.0, 0.0735, 5, 0.0700),
    ]
    bond_rows = []
    for label, face, cpn, mat, yld in cases:
        px, dv01 = _bond_price_and_dv01(face, cpn, mat, yld)
        bond_rows.append({
            "instrument_case": label,
            "coupon_pct": round(cpn * 100, 2),
            "yield_pct": round(yld * 100, 2),
            "maturity_yrs": mat,
            "price_per_100": round(px, 3),
            "dv01_per_100": round(dv01, 4),
        })
    bond_df = pd.DataFrame(bond_rows)
    bond_df.to_csv(TAB_DIR / "block_e_bond_and_policy.csv", index=False)

    # Policy context summary table
    policy_df = pd.DataFrame([
        {"pillar": "SEBI BRSR Core (2023)", "scope": "Top 150 (FY24), Top 250 (FY25), Top 1000 (FY27)", "portfolio_link": "Enables Block C reasonable-assurance verification & flags Scope 3 / FY lag gaps."},
        {"pillar": "India CCTS (2023)", "scope": "Compliance + offset carbon market under Energy Conservation Act", "portfolio_link": "Drives Block A-B shadow carbon price escalation for coal power (NTPC/JSW) & urea (Chambal)."},
        {"pillar": "GoI SGrB Framework (Nov 2022)", "scope": "Rs 57,697 Cr FY23-FY25 sovereign green issuance; GFWC & CAG audit", "portfolio_link": "Provides sovereign green fixed-income anchor for clean grid/transport without corporate credit spread risk."},
        {"pillar": "RBI Draft Climate Risk Disclosure", "scope": "Physical & transition risk governance for regulated lenders", "portfolio_link": "Aligns Block D Paradip coastal adaptation financing with domestic bank stress-testing expectations."},
    ])
    policy_df.to_csv(TAB_DIR / "block_e_policy_framework.csv", index=False)

    # Figure 5: SGrB Issuance Scale & Yield Sensitivity
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.3))
    axes[0].bar(issuance_df["fiscal_year"], issuance_df["issuance_inr_cr"], color="#1b9e77")
    axes[0].set_ylabel("Issuance Mobilized (INR Crore)")
    axes[0].set_title(f"India Sovereign Green Bond Issuance FY23-FY25 (As of {AS_OF_DATE})")
    for i, v in enumerate(issuance_df["issuance_inr_cr"]):
        axes[0].text(i, v + 500, f"Rs {v:,} Cr", ha="center", fontsize=8.5)
    axes[0].set_ylim(0, 26000)

    ylds = np.linspace(0.062, 0.080, 19)
    px_5y = [_bond_price_and_dv01(100.0, 0.0710, 5, y)[0] for y in ylds]
    px_10y = [_bond_price_and_dv01(100.0, 0.0729, 10, y)[0] for y in ylds]
    axes[1].plot(ylds * 100, px_5y, lw=2, label="GoI SGrB 5Y (7.10% Coupon)")
    axes[1].plot(ylds * 100, px_10y, lw=2, ls="--", label="GoI SGrB 10Y (7.29% Coupon)")
    axes[1].axhline(100.0, color="gray", lw=0.8, ls=":")
    axes[1].set_xlabel("Market Yield (%)")
    axes[1].set_ylabel("Clean Price (per 100 par)")
    axes[1].set_title("GoI SGrB Price-Yield Sensitivity (5Y vs 10Y Duration)")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig5_block_e_sgrb_and_policy.png", dpi=160)
    plt.close(fig)

    return {
        "cumulative_sgrb_inr_cr": int(issuance_df["issuance_inr_cr"].sum()),
        "sgrb_5y_price": float(bond_df.iloc[0]["price_per_100"]),
        "sgrb_10y_price": float(bond_df.iloc[2]["price_per_100"]),
        "slb_stepup_delta_pct": round((bond_df.iloc[5]["price_per_100"] / bond_df.iloc[4]["price_per_100"] - 1.0) * 100, 2),
        "bond_df": bond_df,
    }
