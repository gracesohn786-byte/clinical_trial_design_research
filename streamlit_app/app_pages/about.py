"""Methods, reproducibility, and data caveats."""

from __future__ import annotations

import streamlit as st

from data_loader import (
    CAVEATS,
    COHORT_SIZE,
    MASTER_SEED,
    N_TRIALS_MAIN,
    RUN_MANIFEST,
    TARGET_TOXICITY,
)
from phase2_data_loader import (
    ALPHA_TARGET,
    FIXED_N,
    N_TRIALS,
    P0,
    P1,
    PHASE2_CAVEATS,
    POWER_TARGET,
    design_cards,
)

st.title("Methods & caveats")
st.caption("Reproducibility notes for this publication app")

st.subheader("What this app shows")
st.markdown(
    """
This is a **publication-style** presentation of precomputed Monte Carlo results.
It does **not** re-run the large simulation campaigns live.

- **Phase I** summary CSVs under `phase_I/simulation_results/`
- **Phase II** summary CSVs under `phase_II/r_code/outputs/`
"""
)

phase_tabs = st.tabs(["Phase I", "Phase II"], on_change="rerun", key="about_phase_tabs")

if phase_tabs[0].open:
    with phase_tabs[0]:
        st.subheader("Shared simulation settings")
        with st.container(horizontal=True):
            st.metric("Target ϕ", f"{TARGET_TOXICITY:.2f}", border=True)
            st.metric("Cohort size", str(COHORT_SIZE), border=True)
            st.metric("Main replications", f"{N_TRIALS_MAIN:,}", border=True)
            st.metric("Master seed", str(MASTER_SEED), border=True)

        st.subheader("Code locations")
        st.markdown(
            """
| Language | 3+3 | BOIN |
|----------|-----|------|
| R | `phase_I/R/3+3_simulated_trials/` | `phase_I/R/boin_simulated_trials/` |
| Python | `phase_I/python/3plus3_simulation/` | `phase_I/python/boin_simulation/` |

Summary outputs used by this app live under `phase_I/simulation_results/`.
"""
        )

        st.subheader("Canonical runs included")
        manifest_view = [
            {
                "Scenario": e["scenario"],
                "Design": e["design"],
                "Language": e["language"],
                "Nmax": e["max_n"],
                "Trials": e["n_trials"],
                "Preliminary": bool(e.get("preliminary", False)),
            }
            for e in RUN_MANIFEST
        ]
        st.dataframe(
            manifest_view,
            hide_index=True,
            width="stretch",
            alt="Canonical Phase I run manifest",
        )

        st.subheader("Known data caveats")
        for title, body in CAVEATS:
            st.warning(body, icon=":material/warning:", title=title)

        st.markdown(
            """
Additional Phase I scope notes:

- Research-plan metrics such as overdose proportion / patients treated at the MTD
  exist in some summary files but are not emphasized in the Phase I report narrative.
- Patient-level and cohort-level CSVs are intentionally not loaded (large files).
"""
        )

if phase_tabs[1].open:
    with phase_tabs[1]:
        st.subheader("Shared efficacy-design settings")
        with st.container(horizontal=True):
            st.metric("p₀", f"{P0:.2f}", border=True)
            st.metric("p₁", f"{P1:.2f}", border=True)
            st.metric("α target", f"≤ {ALPHA_TARGET:.0%}", border=True)
            st.metric("Power target", f"≥ {POWER_TARGET:.0%}", border=True)
        with st.container(horizontal=True):
            st.metric("Trials per p", f"{N_TRIALS:,}", border=True)
            st.metric("Fixed-sample n", str(FIXED_N), border=True)

        st.subheader("Code & output locations")
        st.markdown(
            """
| Asset | Path |
|-------|------|
| Part I R script | `phase_II/r_code/part1_orr_monte_carlo_simulation.R` |
| Part II R script | `phase_II/r_code/part2_simons_two_stage.R` |
| Summary CSVs | `phase_II/r_code/outputs/part_I/` and `.../part_II/` |
| Figures | `phase_II/r_code/figures/part_i|part_ii|part_iii/` |
"""
        )

        cards = design_cards()
        if cards:
            st.subheader("Selected Simon designs")
            st.dataframe(
                [
                    {
                        "Design": c["design"],
                        "n1": c["n1"],
                        "n2": c["n2"],
                        "N": c["total_n"],
                        "r1": c["r1"],
                        "r": c["final_r"],
                    }
                    for c in cards
                ],
                hide_index=True,
                width="stretch",
                alt="Selected Simon designs",
            )

        st.subheader("Known data caveats")
        for title, body in PHASE2_CAVEATS:
            st.warning(body, icon=":material/warning:", title=title)

        st.markdown(
            """
Additional Phase II scope notes:

- Trial-level CSVs (`*_trial_results.csv`) are not loaded by default.
- Part III comparison tables are rebuilt from Part I/II summary CSVs.
- Phase III (real trial data) remains outside this app for now.
"""
        )

st.subheader("How to run the app")
st.code(
    "streamlit run streamlit_app/app.py",
    language="bash",
)
