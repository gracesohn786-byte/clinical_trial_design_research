"""Phase II Part I: Fixed-sample ORR Monte Carlo."""

from __future__ import annotations

import altair as alt
import streamlit as st

from phase2_charts import go_probability_chart
from phase2_data_loader import (
    FIXED_GO_RESPONDERS,
    FIXED_N,
    N_TRIALS,
    P0,
    P1,
    figure_part1,
    list_part1_sampling_figures,
    load_part1_go_nogo,
    load_part1_type1_power,
    load_part1_validation,
)

st.title("Part I — Fixed-sample ORR")
st.caption("Phase II · Response-rate Monte Carlo with a fixed go/no-go rule")

st.subheader("Objective")
st.markdown(
    f"""
Estimate the objective response rate (ORR) p̂ from binomial patient outcomes under
known true response probabilities, then classify each trial as **Go** or **No-go**
under a fixed decision rule. Summarize P(Go), Type I error, and power across the
true-response grid.
"""
)

st.subheader("Simulation procedure")
st.markdown(
    f"""
1. For each true response probability p, simulate **{N_TRIALS:,}** independent trials.
2. In each trial, enroll **n = {FIXED_N}** patients with i.i.d. Bernoulli(p) responses.
3. Compute p̂ = X / {FIXED_N}.
4. Apply the go/no-go rule after full enrollment (no early stopping).
5. Aggregate the sampling distribution of p̂ and decision rates.
"""
)

st.subheader("Go / No-go decision rule")
rules = [
    {"Component": "GO", "Definition": f"X ≥ {FIXED_GO_RESPONDERS} responders"},
    {"Component": "NO-GO", "Definition": f"X < {FIXED_GO_RESPONDERS} responders"},
    {"Component": "Equivalent rate", "Definition": "p̂ ≥ 0.30"},
    {"Component": "Timing", "Definition": f"After all {FIXED_N} patients are observed"},
]
st.dataframe(rules, hide_index=True, width="stretch", alt="Fixed-sample go/no-go rule")

# --- Results ---
st.subheader("Results")

validation = load_part1_validation()
go = load_part1_go_nogo()
oc = load_part1_type1_power()

tab_samp, tab_go, tab_oc = st.tabs(
    ["Sampling distribution", "P(Go) & P(No-go)", "Type I error & power"],
    on_change="rerun",
    key="p2_part1_tabs",
)

if tab_samp.open:
    with tab_samp:
        st.markdown(
            "Empirical means of p̂ are essentially unbiased for each true p, and "
            "empirical SDs match the theoretical binomial SE √(p(1−p)/n)."
        )
        if not validation.empty:
            view = validation[
                [
                    "true_p",
                    "empirical_mean",
                    "theoretical_mean",
                    "bias",
                    "empirical_sd",
                    "theoretical_sd",
                    "mse",
                ]
            ].copy()
            for c in ["empirical_mean", "theoretical_mean", "bias", "empirical_sd", "theoretical_sd", "mse"]:
                view[c] = view[c].round(4)
            view = view.rename(
                columns={
                    "true_p": "True p",
                    "empirical_mean": "Emp. mean",
                    "theoretical_mean": "Theory mean",
                    "bias": "Bias",
                    "empirical_sd": "Emp. SD",
                    "theoretical_sd": "Theory SD",
                    "mse": "MSE",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Empirical vs theoretical sampling summary")

        figs = list_part1_sampling_figures()
        if figs:
            with st.expander("Show sampling-distribution figures", expanded=False):
                for fig in figs:
                    st.image(str(fig), caption=fig.name, width="stretch")

if tab_go.open:
    with tab_go:
        st.markdown(
            "P(Go) rises smoothly with true response probability. Simulated rates "
            "closely match exact binomial probabilities."
        )
        if not go.empty:
            view = go[
                ["true_p", "p_go", "theoretical_p_go", "p_no_go", "theoretical_p_no_go"]
            ].copy()
            for c in ["p_go", "theoretical_p_go", "p_no_go", "theoretical_p_no_go"]:
                view[c] = (view[c] * 100).round(2)
            view = view.rename(
                columns={
                    "true_p": "True p",
                    "p_go": "Sim P(Go) %",
                    "theoretical_p_go": "Exact P(Go) %",
                    "p_no_go": "Sim P(No-go) %",
                    "theoretical_p_no_go": "Exact P(No-go) %",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="P(Go) by true response probability")

            chart_df = go[["true_p", "p_go", "theoretical_p_go"]].copy()
            chart_df["design"] = "Fixed sample"
            chart_df = chart_df.rename(
                columns={"p_go": "p_go_simulated", "theoretical_p_go": "p_go_exact"}
            )
            st.altair_chart(
                go_probability_chart(chart_df),
                width="stretch",
                alt="Fixed-sample P(Go) curve",
            )

        go_fig = figure_part1("phase2_part1_probability_of_GO.png")
        if go_fig is not None:
            with st.expander("Show saved report figure — P(Go)"):
                st.image(str(go_fig), caption=go_fig.name, width="stretch")

if tab_oc.open:
    with tab_oc:
        st.markdown(
            f"Type I error is evaluated at **p = p₀ = {P0:.2f}**; power at "
            f"**p = p₁ = {P1:.2f}**. The fixed rule meets both targets with a "
            "conservative Type I rate near 6%."
        )
        if not oc.empty:
            cols = st.columns(2, border=True)
            for col, (_, r) in zip(cols, oc.iterrows()):
                with col:
                    st.markdown(f"**{r['measure']}**")
                    st.metric(
                        "Simulated",
                        f"{float(r['simulated_percent']):.2f}%",
                        delta=f"target {'≤' if r['measure']=='Type I error' else '≥'} {100*float(r['target']):.0f}%",
                    )
                    st.caption(
                        f"Exact {float(r['theoretical_percent']):.2f}% · "
                        f"{'meets target' if bool(r['meets_target']) else 'does not meet target'}"
                    )
            view = oc[
                [
                    "measure",
                    "benchmark_response_rate",
                    "simulated_percent",
                    "theoretical_percent",
                    "target",
                    "meets_target",
                ]
            ].copy()
            view["target"] = (view["target"] * 100).round(1)
            view = view.rename(
                columns={
                    "measure": "Measure",
                    "benchmark_response_rate": "Benchmark p",
                    "simulated_percent": "Simulated %",
                    "theoretical_percent": "Exact %",
                    "target": "Target %",
                    "meets_target": "Meets target",
                }
            )
            st.dataframe(view, hide_index=True, width="stretch", alt="Type I error and power table")

st.subheader("Interpretation")
st.success(
    "The ORR estimator is unbiased with sampling variability matching binomial theory. "
    "P(Go) increases with true activity. At the design benchmarks, simulated Type I "
    "error ≈ 6.2% (exact ≈ 6.1%) and power ≈ 81.7% (exact ≈ 81.2%), so the fixed rule "
    "meets the α ≤ 10% and power ≥ 80% targets.",
    icon=":material/lightbulb:",
    title="Key takeaway",
)
