"""Phase II Part III: Fixed sample vs Simon design comparison."""

from __future__ import annotations

import streamlit as st

from phase2_charts import (
    enrollment_reduction_chart,
    expected_n_chart,
    go_probability_chart,
    type1_power_bar_chart,
)
from phase2_data_loader import (
    comparison_enrollment,
    comparison_go_curve,
    comparison_type1_power,
    figure_part3,
    load_simon_vs_fixed,
)

st.title("Part III — Design comparison")
st.caption("Phase II · Fixed sample vs Simon Optimal vs Simon Minimax")

st.markdown(
    """
This section compares the three designs on statistical performance, enrollment
efficiency, decision-making (P(Go)), and practical trade-offs — matching the
report’s Part III structure.
"""
)

oc = comparison_type1_power()
go = comparison_go_curve()
enroll = comparison_enrollment()
vs = load_simon_vs_fixed()

tab_oc, tab_enroll, tab_go, tab_take = st.tabs(
    [
        "Type I error & power",
        "Enrollment efficiency",
        "P(Go) operating characteristic",
        "Practical takeaways",
    ],
    on_change="rerun",
    key="p2_part3_tabs",
)

if tab_oc.open:
    with tab_oc:
        st.subheader("Statistical performance")
        st.markdown(
            "Fixed sample is the most conservative on Type I error and slightly highest "
            "on power. All three designs meet exact α ≤ 10% and power ≥ 80% targets."
        )
        if not oc.empty:
            view = oc[
                ["Design", "Measure", "Benchmark p", "Simulated %", "Exact %", "Target"]
            ].copy()
            view["Simulated %"] = view["Simulated %"].round(2)
            view["Exact %"] = view["Exact %"].round(2)
            view["Target"] = (view["Target"] * 100).round(1)
            st.dataframe(view, hide_index=True, width="stretch", alt="Three-way Type I and power")
            st.altair_chart(
                type1_power_bar_chart(oc),
                width="stretch",
                alt="Type I and power comparison chart",
            )
        fig4 = figure_part3("Figure4_TypeI_Error_and_Power.png")
        if fig4 is not None:
            with st.expander("Show saved comparison figure — Type I & power"):
                st.image(str(fig4), caption=fig4.name, width="stretch")

if tab_enroll.open:
    with tab_enroll:
        st.subheader("Sample size & enrollment efficiency")
        st.markdown(
            "Relative to fixed n = 50, Simon designs spare many patients when true "
            "activity is low (early futility stopping) and still reduce enrollment "
            "somewhat when activity is high."
        )
        if not enroll.empty:
            view = enroll[
                [
                    "design",
                    "true_p",
                    "expected_sample_size_simulated",
                    "fixed_sample_size",
                    "expected_patients_saved_vs_fixed",
                    "percent_expected_sample_size_reduction",
                ]
            ].copy()
            for c in [
                "expected_sample_size_simulated",
                "expected_patients_saved_vs_fixed",
                "percent_expected_sample_size_reduction",
            ]:
                view[c] = view[c].round(2)
            view = view.rename(
                columns={
                    "design": "Design",
                    "true_p": "True p",
                    "expected_sample_size_simulated": "Sim E(N)",
                    "fixed_sample_size": "Fixed n",
                    "expected_patients_saved_vs_fixed": "Patients saved",
                    "percent_expected_sample_size_reduction": "% reduction",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Enrollment efficiency table")
            if not vs.empty:
                st.altair_chart(
                    expected_n_chart(vs),
                    width="stretch",
                    alt="Expected sample size comparison",
                )
                st.altair_chart(
                    enrollment_reduction_chart(enroll),
                    width="stretch",
                    alt="Percent reduction vs fixed",
                )
        fig2 = figure_part3("Figure2_Expected_Sample_Size.png")
        if fig2 is not None:
            with st.expander("Show saved comparison figure — expected sample size"):
                st.image(str(fig2), caption=fig2.name, width="stretch")
        fig3 = figure_part3("Figure3_Early_Stopping.png")
        if fig3 is not None:
            with st.expander("Show saved comparison figure — early stopping"):
                st.image(str(fig3), caption=fig3.name, width="stretch")

if tab_go.open:
    with tab_go:
        st.subheader("Decision-making performance: P(Go)")
        st.markdown(
            "Operating-characteristic curves are similar in shape. Fixed sample is "
            "slightly more conservative near p₀ and slightly higher near p₁; Simon "
            "designs trade a bit of P(Go) for early stopping and smaller E(N)."
        )
        if not go.empty:
            view = go.copy()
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
            st.dataframe(view, hide_index=True, width="stretch", alt="P(Go) OC comparison table")
            st.altair_chart(
                go_probability_chart(go),
                width="stretch",
                alt="P(Go) OC comparison chart",
            )
        fig1 = figure_part3("Figure1_Probability_of_GO.png")
        if fig1 is not None:
            with st.expander("Show saved comparison figure — P(Go)"):
                st.image(str(fig1), caption=fig1.name, width="stretch")

if tab_take.open:
    with tab_take:
        st.subheader("Overall practicality & operational evaluation")
        c1, c2 = st.columns(2, border=True)
        with c1:
            st.markdown("**When Simon wins**")
            st.write(
                "Patient sparing and early futility stopping matter — especially for "
                "inactive treatments. Optimal minimizes E(N) under the null; Minimax "
                "keeps the maximum N smaller if Stage 2 is reached."
            )
        with c2:
            st.markdown("**When fixed sample wins**")
            st.write(
                "Procedural simplicity and stricter Type I control matter. The fixed "
                "rule has no interim decision complexity and the most conservative "
                "false-positive rate among the three designs."
            )

        st.success(
            "Prefer **Simon** when resource or patient-exposure conservation is "
            "central; prefer **fixed sample** when operational simplicity and "
            "slightly tighter Type I/power properties are preferred. Between Simon "
            "variants, choose **Optimal** for expected-N efficiency at low activity "
            "and **Minimax** for a smaller maximum sample size.",
            icon=":material/balance:",
            title="Bottom line",
        )
