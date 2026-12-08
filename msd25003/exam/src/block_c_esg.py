"""Block C: Transparent constructed ESG scores, ratings reconciliation, claim audit, and stewardship."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .config import AS_OF_DATE, FIG_DIR, TAB_DIR


def run_block_c(data: dict) -> dict:
    """Reconcile constructed Disclosure (A) vs Transition Readiness (B) scores and audit claims."""
    univ = data["univ"].copy()

    esg = univ[[
        "ticker", "sector", "emissions_fy", "brsr_assurance",
        "esg_disclosure_A", "esg_transition_B"
    ]].copy()
    esg = esg.rename(columns={
        "esg_disclosure_A": "constructed_disclosure_A_0_9",
        "esg_transition_B": "constructed_transition_B_0_9",
    })
    esg["divergence_abs"] = (
        esg["constructed_disclosure_A_0_9"] - esg["constructed_transition_B_0_9"]
    ).abs()
    esg["constructed_note"] = "Constructed academic rubric (0-9); NOT a proprietary ESG rating."
    esg.to_csv(TAB_DIR / "block_c_esg_reconciliation.csv", index=False)

    # Evidence-linked disclosure / greenwashing check matrix (10 corporate + 1 SGrB)
    claims = univ[["ticker", "claim_text", "claim_source", "claim_status"]].copy()
    sgrb_row = pd.DataFrame([{
        "ticker": "GoI SGrB (Sovereign)",
        "claim_text": "Proceeds exclusively finance green projects aligned with Paris NDCs & zero fossil lock-in",
        "claim_source": "GoI SGrB Framework (Nov 2022), CICERO SPO ('Medium Green', Governance 'Good'), CAG Audit Reports",
        "claim_status": "Supported (Medium Green; nuclear & large hydro excluded; indirect grid emissions not tracked)",
    }])
    claims = pd.concat([claims, sgrb_row], ignore_index=True)
    claims.to_csv(TAB_DIR / "block_c_claim_audit.csv", index=False)

    # Concrete stewardship / engagement asks for bottom transition/divergence names
    stewardship = pd.DataFrame([
        {
            "ticker": "NTPC.NS",
            "trigger": "Highest divergence (4) & 91.5% of universe Scope 1+2 emissions (309.08 MtCO2e)",
            "engagement_ask": "Publish unit-level coal retirement schedule aligned with India CCTS, assure full Scope 3 Cat. 3/11, and ring-fence >=60% capex to RE/storage.",
            "escalation_milestone": "AGM FY27 vote against capex committee if un-abated thermal capex exceeds 35%.",
        },
        {
            "ticker": "JSWENERGY.NS",
            "trigger": "FY26 Scope 1 drift (+56% to 32.09 MtCO2e vs FY25 20.52 MtCO2e) during thermal M&A",
            "engagement_ask": "Reconcile FY26 Scope 1+2 consolidated boundary under Bureau Veritas assurance and publish net-intensity bridge to FY30 target (0.39 tCO2e/MWh).",
            "escalation_milestone": "Hold underweight unless FY27 intensity drops below 0.50 tCO2e/MWh.",
        },
        {
            "ticker": "CHAMBLFERT.NS",
            "trigger": "1-yr BRSR lag (FY25) + 1.48 MtCO2e Scope 1 natural-gas urea lock-in",
            "engagement_ask": "Harmonize BRSR release with FY27 financial close and disclose green-ammonia pilot capex & CCTS compliance sensitivity.",
            "escalation_milestone": "Require quarterly energy-intensity reporting against PAT/CCTS baselines.",
        },
        {
            "ticker": "PIIND.NS",
            "trigger": "2-yr BRSR disclosure lag (FY24 data) & lack of BRSR Core reasonable assurance",
            "engagement_ask": "Adopt SEBI BRSR Core reasonable assurance and publish Scope 3 chemical-feedstock inventory in FY27 report.",
            "escalation_milestone": "Cap weight at neutral until third-party reasonable assurance is filed.",
        },
    ])
    stewardship.to_csv(TAB_DIR / "block_c_stewardship_plan.csv", index=False)

    # Figure 3: Constructed ESG Divergence
    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    x = np.arange(len(esg))
    w = 0.36
    ax.bar(x - w / 2, esg["constructed_disclosure_A_0_9"], width=w, color="#2b8cbe",
           label="Constructed Score A: Disclosure & Assurance (0-9)")
    ax.bar(x + w / 2, esg["constructed_transition_B_0_9"], width=w, color="#1b9e77",
           label="Constructed Score B: Transition Readiness (0-9)")
    ax.set_xticks(x)
    ax.set_xticklabels(esg["ticker"], rotation=25, ha="right")
    ax.set_ylim(0, 10.5)
    ax.set_ylabel("Constructed Score (0-9)")
    ax.set_title(f"Constructed ESG Reconciliation (Not Proprietary Ratings, As of {AS_OF_DATE})")
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig3_block_c_esg_divergence.png", dpi=160)
    plt.close(fig)

    return {
        "mean_divergence": round(float(esg["divergence_abs"].mean()), 2),
        "max_divergence_ticker": str(esg.sort_values("divergence_abs", ascending=False).iloc[0]["ticker"]),
        "esg_df": esg,
        "claims_df": claims,
        "stewardship_df": stewardship,
    }
