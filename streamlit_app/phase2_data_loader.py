"""Phase II summary loaders for the Streamlit publication app.

Loads precomputed R summary CSVs under phase_II/r_code/outputs/. Does not load
trial-level CSVs (60k / 120k rows) by default.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PHASE2_ROOT = PROJECT_ROOT / "phase_II" / "r_code"
PART1_OUT = PHASE2_ROOT / "outputs" / "part_I"
PART2_OUT = PHASE2_ROOT / "outputs" / "part_II"
FIG_PART1 = PHASE2_ROOT / "figures" / "part_i"
FIG_PART2 = PHASE2_ROOT / "figures" / "part_ii"
FIG_PART3 = PHASE2_ROOT / "figures" / "part_iii"

# Shared design constants (report + R scripts)
P0 = 0.20
P1 = 0.35
ALPHA_TARGET = 0.10
POWER_TARGET = 0.80
TRUE_P_GRID = (0.10, 0.20, 0.25, 0.30, 0.35, 0.40)
N_TRIALS = 10_000
FIXED_N = 50
FIXED_GO_RESPONDERS = 15  # GO if X >= 15  <=>  p_hat >= 0.30
SEARCH_MAX_N = 50  # Simon search ceiling
PART1_SEED = 20261027
PART2_SEED = 20261106

DESIGN_COLORS = {
    "Fixed sample": "#2F5D8C",
    "Optimal": "#C45C26",
    "Minimax": "#3D7A5A",
}


@st.cache_data(show_spinner=False)
def _read_csv(path_str: str) -> pd.DataFrame:
    path = Path(path_str)
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _part1(name: str) -> pd.DataFrame:
    return _read_csv(str(PART1_OUT / name))


def _part2(name: str) -> pd.DataFrame:
    return _read_csv(str(PART2_OUT / name))


@st.cache_data(show_spinner=False)
def load_part1_empirical() -> pd.DataFrame:
    return _part1("phase2_part1_empirical_summary.csv")


@st.cache_data(show_spinner=False)
def load_part1_validation() -> pd.DataFrame:
    return _part1("phase2_part1_validation_summary.csv")


@st.cache_data(show_spinner=False)
def load_part1_go_nogo() -> pd.DataFrame:
    return _part1("phase2_part1_go_nogo_summary.csv")


@st.cache_data(show_spinner=False)
def load_part1_type1_power() -> pd.DataFrame:
    return _part1("phase2_part1_type1_error_power.csv")


@st.cache_data(show_spinner=False)
def load_selected_designs() -> pd.DataFrame:
    return _part2("phase2_part2_selected_designs.csv")


@st.cache_data(show_spinner=False)
def load_feasible_designs() -> pd.DataFrame:
    return _part2("phase2_part2_feasible_simon_designs.csv")


@st.cache_data(show_spinner=False)
def load_simon_summary() -> pd.DataFrame:
    return _part2("phase2_part2_simon_summary.csv")


@st.cache_data(show_spinner=False)
def load_simon_type1_power() -> pd.DataFrame:
    return _part2("phase2_part2_simon_type1_error_power.csv")


@st.cache_data(show_spinner=False)
def load_simon_vs_fixed() -> pd.DataFrame:
    return _part2("phase2_part2_simon_vs_fixed_comparison.csv")


@st.cache_data(show_spinner=False)
def load_all_designs_oc() -> pd.DataFrame:
    return _part2("phase2_part2_all_designs_operating_characteristics.csv")


@st.cache_data(show_spinner=False)
def design_cards() -> list[dict[str, Any]]:
    """Optimal / Minimax parameter cards from selected_designs.csv."""
    df = load_selected_designs()
    cards: list[dict[str, Any]] = []
    for _, r in df.iterrows():
        cards.append(
            {
                "design": str(r["design"]),
                "n1": int(r["n1"]),
                "n2": int(r["n2"]),
                "total_n": int(r["total_n"]),
                "r1": int(r["r1"]),
                "final_r": int(r["final_r"]),
                "alpha_exact": float(r["alpha_exact"]),
                "power_exact": float(r["power_exact"]),
                "en_p0": float(r["expected_n_at_p0"]),
                "pet_p0": float(r["early_stop_probability_at_p0"]),
                "pet_p1": float(r["early_stop_probability_at_p1"]),
            }
        )
    return cards


@st.cache_data(show_spinner=False)
def comparison_type1_power() -> pd.DataFrame:
    """Three-way Type I / Power: Fixed (Part I sim+exact) + Simon exact+sim."""
    rows: list[dict[str, Any]] = []

    p1 = load_part1_type1_power()
    for _, r in p1.iterrows():
        rows.append(
            {
                "Design": "Fixed sample",
                "Measure": str(r["measure"]),
                "Benchmark p": float(r["benchmark_response_rate"]),
                "Target": float(r["target"]),
                "Simulated": float(r["simulated_probability"]),
                "Exact": float(r["theoretical_probability"]),
                "Simulated %": float(r["simulated_percent"]),
                "Exact %": float(r["theoretical_percent"]),
            }
        )

    simon = load_simon_type1_power()
    for _, r in simon.iterrows():
        rows.append(
            {
                "Design": str(r["design"]),
                "Measure": str(r["measure"]),
                "Benchmark p": float(r["benchmark_response_rate"]),
                "Target": float(r["target"]),
                "Simulated": float(r["simulated_probability"]),
                "Exact": float(r["exact_probability"]),
                "Simulated %": float(r["simulated_percent"]),
                "Exact %": float(r["exact_percent"]),
            }
        )
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def comparison_go_curve() -> pd.DataFrame:
    """P(Go) across true p for Fixed / Optimal / Minimax (exact + sim where available)."""
    fixed = load_part1_go_nogo().copy()
    fixed_rows = pd.DataFrame(
        {
            "true_p": fixed["true_p"],
            "design": "Fixed sample",
            "p_go_simulated": fixed["p_go"],
            "p_go_exact": fixed["theoretical_p_go"],
        }
    )
    simon = load_simon_summary()[
        ["true_p", "design", "p_go_simulated", "p_go_exact"]
    ].copy()
    return pd.concat([fixed_rows, simon], ignore_index=True)


@st.cache_data(show_spinner=False)
def comparison_enrollment() -> pd.DataFrame:
    """Expected N and patients saved vs fixed n=50."""
    vs = load_simon_vs_fixed().copy()
    out = vs[
        [
            "true_p",
            "design",
            "expected_sample_size_simulated",
            "expected_sample_size_exact",
            "fixed_sample_size",
            "expected_patients_saved_vs_fixed",
            "percent_expected_sample_size_reduction",
            "early_stop_probability_simulated",
            "p_go_simulated",
            "p_go_exact",
        ]
    ].copy()
    return out


def figure_part1(name: str) -> Path | None:
    path = FIG_PART1 / name
    return path if path.exists() else None


def figure_part2(name: str) -> Path | None:
    path = FIG_PART2 / name
    return path if path.exists() else None


def figure_part3(name: str) -> Path | None:
    path = FIG_PART3 / name
    return path if path.exists() else None


def list_part1_sampling_figures() -> list[Path]:
    if not FIG_PART1.exists():
        return []
    combined = FIG_PART1 / "phase2_combined_sampling_distributions.png"
    per_p = sorted(FIG_PART1.glob("phase2_sampling_distribution_p_*.png"))
    out: list[Path] = []
    if combined.exists():
        out.append(combined)
    out.extend(per_p)
    return out


PHASE2_CAVEATS = [
    (
        "Simon sample sizes",
        "The Simon search used a maximum permitted N of 50 (same ceiling as the "
        "fixed-sample design). The selected Optimal and Minimax designs use total "
        "N = 46 and N = 41, respectively.",
    ),
    (
        "Simulated vs exact operating characteristics",
        "Monte Carlo estimates can differ slightly from exact binomial calculations. "
        "For example, Optimal simulated Type I error is about 10.2% while the exact "
        "value (~9.65%) meets the ≤10% target. The app shows both.",
    ),
    (
        "R-only Phase II",
        "Phase II results come from the R simulation pipeline. Unlike Phase I, "
        "there is no dual Python implementation in this publication section.",
    ),
]
