"""Altair charts for Phase II pages."""

from __future__ import annotations

import altair as alt
import pandas as pd

from phase2_data_loader import DESIGN_COLORS, P0, P1


def go_probability_chart(go_df: pd.DataFrame, height: int = 320) -> alt.Chart:
    """go_df columns: true_p, design, p_go_simulated, p_go_exact."""
    df = go_df.copy()
    long = df.melt(
        id_vars=["true_p", "design"],
        value_vars=["p_go_simulated", "p_go_exact"],
        var_name="source",
        value_name="p_go",
    )
    long["source"] = long["source"].map(
        {"p_go_simulated": "Simulated", "p_go_exact": "Exact"}
    )
    long["p_go_pct"] = long["p_go"] * 100

    domain = [d for d in DESIGN_COLORS if d in set(long["design"])]
    # Map Simon names
    color_domain = list(long["design"].unique())
    color_range = []
    for d in color_domain:
        if d in DESIGN_COLORS:
            color_range.append(DESIGN_COLORS[d])
        elif "Optimal" in d:
            color_range.append(DESIGN_COLORS["Optimal"])
        elif "Minimax" in d:
            color_range.append(DESIGN_COLORS["Minimax"])
        else:
            color_range.append("#5B6B7A")

    lines = (
        alt.Chart(long[long["source"] == "Exact"])
        .mark_line(point=True)
        .encode(
            x=alt.X("true_p:Q", title="True response probability p"),
            y=alt.Y("p_go_pct:Q", title="P(Go) (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color(
                "design:N",
                scale=alt.Scale(domain=color_domain, range=color_range),
                title="Design",
            ),
            tooltip=[
                "design",
                alt.Tooltip("true_p:Q", format=".2f"),
                alt.Tooltip("p_go_pct:Q", format=".2f", title="Exact P(Go) %"),
            ],
        )
    )
    points = (
        alt.Chart(long[long["source"] == "Simulated"])
        .mark_point(size=60, filled=True)
        .encode(
            x="true_p:Q",
            y="p_go_pct:Q",
            color=alt.Color("design:N", scale=alt.Scale(domain=color_domain, range=color_range)),
            shape=alt.ShapeValue("circle"),
            tooltip=[
                "design",
                alt.Tooltip("true_p:Q", format=".2f"),
                alt.Tooltip("p_go_pct:Q", format=".2f", title="Simulated P(Go) %"),
            ],
        )
    )
    rules = (
        alt.Chart(pd.DataFrame({"x": [P0, P1], "label": ["p0", "p1"]}))
        .mark_rule(strokeDash=[4, 4], color="#888888")
        .encode(x="x:Q")
    )
    return (lines + points + rules).properties(
        height=height, title="P(Go) across true response probability"
    )


def early_stop_chart(simon_summary: pd.DataFrame, height: int = 300) -> alt.Chart:
    df = simon_summary.copy()
    df["early_stop_pct"] = df["early_stop_probability_simulated"] * 100
    return (
        alt.Chart(df)
        .mark_line(point=True)
        .encode(
            x=alt.X("true_p:Q", title="True response probability p"),
            y=alt.Y("early_stop_pct:Q", title="Early stop (%)"),
            color=alt.Color(
                "design:N",
                scale=alt.Scale(
                    domain=["Optimal", "Minimax"],
                    range=[DESIGN_COLORS["Optimal"], DESIGN_COLORS["Minimax"]],
                ),
                title="Design",
            ),
            tooltip=[
                "design",
                alt.Tooltip("true_p:Q", format=".2f"),
                alt.Tooltip("early_stop_pct:Q", format=".2f"),
            ],
        )
        .properties(height=height, title="Probability of early stopping")
    )


def expected_n_chart(simon_vs_fixed: pd.DataFrame, height: int = 300) -> alt.Chart:
    df = simon_vs_fixed.copy()
    rows = []
    for _, r in df.iterrows():
        rows.append(
            {
                "true_p": r["true_p"],
                "design": r["design"],
                "expected_n": r["expected_sample_size_simulated"],
            }
        )
    # fixed reference
    for p in df["true_p"].unique():
        rows.append({"true_p": p, "design": "Fixed sample", "expected_n": 50.0})
    plot = pd.DataFrame(rows)
    domain = ["Fixed sample", "Optimal", "Minimax"]
    return (
        alt.Chart(plot)
        .mark_line(point=True)
        .encode(
            x=alt.X("true_p:Q", title="True response probability p"),
            y=alt.Y("expected_n:Q", title="Expected sample size"),
            color=alt.Color(
                "design:N",
                scale=alt.Scale(
                    domain=domain,
                    range=[DESIGN_COLORS[d] for d in domain],
                ),
                title="Design",
            ),
            tooltip=[
                "design",
                alt.Tooltip("true_p:Q", format=".2f"),
                alt.Tooltip("expected_n:Q", format=".2f"),
            ],
        )
        .properties(height=height, title="Expected sample size vs true p")
    )


def type1_power_bar_chart(oc_df: pd.DataFrame, height: int = 300) -> alt.Chart:
    """oc_df from comparison_type1_power()."""
    df = oc_df.copy()
    df["Exact %"] = df["Exact %"].astype(float)
    return (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("Design:N", title=None),
            y=alt.Y("Exact %:Q", title="Exact probability (%)"),
            color=alt.Color(
                "Design:N",
                scale=alt.Scale(
                    domain=list(DESIGN_COLORS.keys()),
                    range=list(DESIGN_COLORS.values()),
                ),
                legend=None,
            ),
            column=alt.Column("Measure:N", title=None),
            tooltip=["Design", "Measure", alt.Tooltip("Exact %:Q", format=".2f"), alt.Tooltip("Simulated %:Q", format=".2f")],
        )
        .properties(height=height, title="Exact Type I error and power")
    )


def enrollment_reduction_chart(enroll_df: pd.DataFrame, height: int = 300) -> alt.Chart:
    df = enroll_df.copy()
    df["pct_reduction"] = df["percent_expected_sample_size_reduction"]
    return (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("true_p:O", title="True p"),
            y=alt.Y("pct_reduction:Q", title="Expected sample-size reduction vs fixed (%)"),
            color=alt.Color(
                "design:N",
                scale=alt.Scale(
                    domain=["Optimal", "Minimax"],
                    range=[DESIGN_COLORS["Optimal"], DESIGN_COLORS["Minimax"]],
                ),
                title="Design",
            ),
            xOffset="design:N",
            tooltip=[
                "design",
                "true_p",
                alt.Tooltip("pct_reduction:Q", format=".1f"),
                alt.Tooltip("expected_patients_saved_vs_fixed:Q", format=".1f", title="Patients saved"),
            ],
        )
        .properties(height=height, title="Enrollment efficiency vs fixed n = 50")
    )
