"""Phase II Part II: Simon's two-stage Optimal and Minimax designs."""

from __future__ import annotations

import streamlit as st

from phase2_charts import early_stop_chart, expected_n_chart, go_probability_chart
from phase2_data_loader import (
    N_TRIALS,
    P0,
    P1,
    SEARCH_MAX_N,
    design_cards,
    figure_part2,
    load_feasible_designs,
    load_simon_summary,
    load_simon_type1_power,
    load_simon_vs_fixed,
)

st.title("Part II — Simon’s two-stage design")
st.caption("Phase II · Optimal and Minimax designs with Monte Carlo validation")

st.subheader("Objective")
st.markdown(
    """
Evaluate Simon **Optimal** and **Minimax** two-stage designs on ORR operating
characteristics: early stopping, expected sample size, Type I error, and power.
Compare Monte Carlo estimates with exact theoretical calculations.
"""
)

st.subheader("Design flow")
st.markdown(
    """
1. Enroll **n₁** patients in Stage 1.
2. If Stage-1 responders **X₁ ≤ r₁**, stop early for futility (**No-go**).
3. Otherwise enroll **n₂** more patients (total N = n₁ + n₂).
4. Final decision: **GO** if total responders **X > r**; otherwise **No-go**.

**Optimal** minimizes expected sample size under the null (E(N | p₀)).  
**Minimax** minimizes the maximum sample size N.
"""
)

cards = design_cards()
st.subheader("Selected designs")
st.caption(
    f"Exact search among feasible designs with total N ≤ {SEARCH_MAX_N}. "
    "Selected designs use smaller maxima than the search ceiling."
)
if cards:
    cols = st.columns(2, border=True)
    for col, card in zip(cols, cards):
        with col:
            st.markdown(f"**{card['design']}**")
            st.write(
                f"- n₁ = {card['n1']}, n₂ = {card['n2']}, **N = {card['total_n']}**\n"
                f"- Stage-1 stop if X₁ ≤ {card['r1']}\n"
                f"- Final GO if X > {card['final_r']}\n"
                f"- Exact α = {100 * card['alpha_exact']:.2f}%\n"
                f"- Exact power = {100 * card['power_exact']:.2f}%\n"
                f"- E(N | p₀) = {card['en_p0']:.2f}\n"
                f"- PET(p₀) = {100 * card['pet_p0']:.1f}% · PET(p₁) = {100 * card['pet_p1']:.1f}%"
            )

feasible = load_feasible_designs()
if not feasible.empty:
    st.info(
        f"The exact search found **{len(feasible):,}** feasible Simon designs "
        f"satisfying α ≤ 10% and power ≥ 80% with N ≤ {SEARCH_MAX_N}.",
        icon=":material/search:",
        title="Feasible design search",
    )
    fig9 = figure_part2("Figure9_Feasible_Design_Search.png")
    if fig9 is not None:
        with st.expander("Show feasible-design search figure"):
            st.image(str(fig9), caption=fig9.name, width="stretch")

# --- Results ---
summary = load_simon_summary()
oc = load_simon_type1_power()
vs_fixed = load_simon_vs_fixed()

st.subheader("Results")
tab_stop, tab_en, tab_go, tab_oc, tab_theory = st.tabs(
    [
        "Early stopping",
        "Expected sample size",
        "P(Go)",
        "Type I & power",
        "Theory vs simulation",
    ],
    on_change="rerun",
    key="p2_part2_tabs",
)

if tab_stop.open:
    with tab_stop:
        st.markdown(
            "Early stopping is common when true activity is low and rare when activity "
            "is high. Minimax stops more often near p₀; Optimal stops somewhat more "
            "often at higher p."
        )
        if not summary.empty:
            view = summary[
                [
                    "design",
                    "true_p",
                    "early_stop_probability_simulated",
                    "early_stop_probability_exact",
                ]
            ].copy()
            view["early_stop_probability_simulated"] = (
                view["early_stop_probability_simulated"] * 100
            ).round(2)
            view["early_stop_probability_exact"] = (
                view["early_stop_probability_exact"] * 100
            ).round(2)
            view = view.rename(
                columns={
                    "design": "Design",
                    "true_p": "True p",
                    "early_stop_probability_simulated": "Sim PET %",
                    "early_stop_probability_exact": "Exact PET %",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Early stopping probabilities")
            st.altair_chart(
                early_stop_chart(summary),
                width="stretch",
                alt="Early stopping chart",
            )
        fig3 = figure_part2("Figure3_Early_Stopping_Probability.png")
        if fig3 is not None:
            with st.expander("Show saved figure — early stopping"):
                st.image(str(fig3), caption=fig3.name, width="stretch")

if tab_en.open:
    with tab_en:
        st.markdown(
            "Expected sample size is far below the fixed n = 50 when treatments are "
            "inactive. Optimal has smaller E(N) at low p; Minimax can be smaller when "
            "Stage 2 is often reached. The curves cross near p ≈ 0.25."
        )
        if not vs_fixed.empty:
            view = vs_fixed[
                [
                    "design",
                    "true_p",
                    "expected_sample_size_simulated",
                    "expected_sample_size_exact",
                    "fixed_sample_size",
                    "expected_patients_saved_vs_fixed",
                    "percent_expected_sample_size_reduction",
                ]
            ].copy()
            for c in [
                "expected_sample_size_simulated",
                "expected_sample_size_exact",
                "expected_patients_saved_vs_fixed",
                "percent_expected_sample_size_reduction",
            ]:
                view[c] = view[c].round(2)
            view = view.rename(
                columns={
                    "design": "Design",
                    "true_p": "True p",
                    "expected_sample_size_simulated": "Sim E(N)",
                    "expected_sample_size_exact": "Exact E(N)",
                    "fixed_sample_size": "Fixed n",
                    "expected_patients_saved_vs_fixed": "Patients saved",
                    "percent_expected_sample_size_reduction": "% reduction",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Expected sample size table")
            st.altair_chart(
                expected_n_chart(vs_fixed),
                width="stretch",
                alt="Expected sample size chart",
            )
        fig4 = figure_part2("Figure4_Expected_Sample_Size.png")
        if fig4 is not None:
            with st.expander("Show saved figure — expected sample size"):
                st.image(str(fig4), caption=fig4.name, width="stretch")

if tab_go.open:
    with tab_go:
        if not summary.empty:
            go_df = summary[["true_p", "design", "p_go_simulated", "p_go_exact"]].copy()
            view = go_df.copy()
            view["p_go_simulated"] = (view["p_go_simulated"] * 100).round(2)
            view["p_go_exact"] = (view["p_go_exact"] * 100).round(2)
            view = view.rename(
                columns={
                    "true_p": "True p",
                    "design": "Design",
                    "p_go_simulated": "Sim P(Go) %",
                    "p_go_exact": "Exact P(Go) %",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Simon P(Go) table")
            st.altair_chart(
                go_probability_chart(go_df),
                width="stretch",
                alt="Simon P(Go) chart",
            )
        fig7 = figure_part2("Figure7_GO_Probability.png")
        if fig7 is not None:
            with st.expander("Show saved figure — P(Go)"):
                st.image(str(fig7), caption=fig7.name, width="stretch")

if tab_oc.open:
    with tab_oc:
        st.markdown(
            f"Type I error at p = p₀ = {P0:.2f}; power at p = p₁ = {P1:.2f}. "
            f"Each design was simulated with {N_TRIALS:,} trials per true p."
        )
        if not oc.empty:
            cols = st.columns(2, border=True)
            for i, design in enumerate(["Optimal", "Minimax"]):
                sub = oc[oc["design"] == design]
                with cols[i]:
                    st.markdown(f"**{design}**")
                    for _, r in sub.iterrows():
                        st.metric(
                            str(r["measure"]),
                            f"{float(r['simulated_percent']):.2f}% sim",
                            delta=f"{float(r['exact_percent']):.2f}% exact",
                        )
            view = oc.copy()
            view = view.rename(
                columns={
                    "design": "Design",
                    "measure": "Measure",
                    "benchmark_response_rate": "Benchmark p",
                    "simulated_percent": "Simulated %",
                    "exact_percent": "Exact %",
                    "target": "Target",
                    "meets_target_exact": "Exact meets target",
                }
            )
            st.dataframe(
                view[
                    [
                        "Design",
                        "Measure",
                        "Benchmark p",
                        "Simulated %",
                        "Exact %",
                        "Target",
                        "Exact meets target",
                    ]
                ],
                hide_index=True,
                width="stretch",
                alt="Simon Type I and power",
            )
            st.caption(
                "Note: Optimal simulated Type I error (10.20%) slightly exceeds 10%, "
                "while the exact value (~9.65%) meets the target — Monte Carlo noise."
            )
        fig6 = figure_part2("Figure6_Type1_Error_and_Power.png")
        if fig6 is not None:
            with st.expander("Show saved figure — Type I error and power"):
                st.image(str(fig6), caption=fig6.name, width="stretch")

if tab_theory.open:
    with tab_theory:
        st.markdown(
            "Simulated P(Go), PET, and E(N) track exact calculations closely across "
            "the true-response grid, validating the Monte Carlo pipeline."
        )
        if not summary.empty:
            view = summary[
                [
                    "design",
                    "true_p",
                    "p_go_simulated",
                    "p_go_exact",
                    "early_stop_probability_simulated",
                    "early_stop_probability_exact",
                    "expected_sample_size_simulated",
                    "expected_sample_size_exact",
                ]
            ].copy()
            for c in [
                "p_go_simulated",
                "p_go_exact",
                "early_stop_probability_simulated",
                "early_stop_probability_exact",
            ]:
                view[c] = (view[c] * 100).round(2)
            view["expected_sample_size_simulated"] = view[
                "expected_sample_size_simulated"
            ].round(2)
            view["expected_sample_size_exact"] = view[
                "expected_sample_size_exact"
            ].round(2)
            view = view.rename(
                columns={
                    "design": "Design",
                    "true_p": "True p",
                    "p_go_simulated": "Sim P(Go) %",
                    "p_go_exact": "Exact P(Go) %",
                    "early_stop_probability_simulated": "Sim PET %",
                    "early_stop_probability_exact": "Exact PET %",
                    "expected_sample_size_simulated": "Sim E(N)",
                    "expected_sample_size_exact": "Exact E(N)",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Theory vs simulation table")

st.subheader("Interpretation")
st.success(
    "Optimal favors lower expected enrollment when activity is poor; Minimax favors "
    "a smaller maximum N if Stage 2 is reached. Both designs meet exact α/power "
    "targets under the search constraints, and Monte Carlo results validate the "
    "exact calculations.",
    icon=":material/lightbulb:",
    title="Key takeaway",
)
