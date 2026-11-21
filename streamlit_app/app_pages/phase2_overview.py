"""Phase II overview: research question, shared parameters, part roadmap."""

from __future__ import annotations

import streamlit as st

from phase2_data_loader import (
    ALPHA_TARGET,
    FIXED_GO_RESPONDERS,
    FIXED_N,
    N_TRIALS,
    P0,
    P1,
    POWER_TARGET,
    SEARCH_MAX_N,
    TRUE_P_GRID,
    design_cards,
)

st.title("Phase II: Efficacy & Monte Carlo simulation")
st.caption("Fixed-sample ORR · Simon two-stage · Design comparison")

st.subheader("Research question")
st.info(
    "How can we evaluate the efficacy and performance of Phase II trial designs "
    "in correctly identifying treatment response across simulated patients and "
    "determining the probability of trial advancement or termination — and how do "
    "fixed-sample and Simon’s two-stage designs compare?",
    icon=":material/help:",
)

st.subheader("Shared design settings")
with st.container(horizontal=True):
    st.metric("Null response p₀", f"{P0:.2f}", border=True)
    st.metric("Promising response p₁", f"{P1:.2f}", border=True)
    st.metric("Type I target α", f"≤ {ALPHA_TARGET:.0%}", border=True)
    st.metric("Power target", f"≥ {POWER_TARGET:.0%}", border=True)

with st.container(horizontal=True):
    st.metric("Trials per true p", f"{N_TRIALS:,}", border=True)
    st.metric("True p grid", ", ".join(f"{p:.2f}" for p in TRUE_P_GRID), border=True)
    st.metric("Fixed-sample n", str(FIXED_N), border=True)
    st.metric("Simon search ceiling", f"N ≤ {SEARCH_MAX_N}", border=True)

st.markdown(
    f"""
Hypotheses follow the report framing: **H₀: p ≤ p₀** (unacceptable activity) and
**Hₐ: p ≥ p₁** (promising activity). Patient outcomes are i.i.d. Bernoulli responses.
For the fixed-sample design, GO requires at least **{FIXED_GO_RESPONDERS}** responders
out of **{FIXED_N}** (equivalently p̂ ≥ 0.30).
"""
)

st.subheader("Three parts")
c1, c2, c3 = st.columns(3, border=True)
with c1:
    st.markdown("**Part I — Fixed sample**")
    st.write(
        "Monte Carlo study of the ORR sampling distribution and a fixed go/no-go "
        f"rule at n = {FIXED_N}."
    )
with c2:
    st.markdown("**Part II — Simon two-stage**")
    st.write(
        "Exact search for Optimal and Minimax Simon designs (ceiling N ≤ "
        f"{SEARCH_MAX_N}), then Monte Carlo operating characteristics."
    )
with c3:
    st.markdown("**Part III — Comparison**")
    st.write(
        "Head-to-head comparison of Fixed, Optimal, and Minimax on Type I error, "
        "power, enrollment efficiency, and P(Go)."
    )

cards = design_cards()
if cards:
    st.subheader("Selected Simon designs (CSV ground truth)")
    st.caption(
        f"Search allowed total N up to {SEARCH_MAX_N}; selected designs use smaller maxima."
    )
    cols = st.columns(2, border=True)
    for col, card in zip(cols, cards):
        with col:
            st.markdown(f"**{card['design']}**")
            st.write(
                f"Stage 1: n₁ = {card['n1']}, stop if responders ≤ {card['r1']}\n\n"
                f"Stage 2: n₂ = {card['n2']}, total N = **{card['total_n']}**\n\n"
                f"Final GO if total responders > {card['final_r']}\n\n"
                f"Exact α = {100 * card['alpha_exact']:.2f}% · "
                f"Exact power = {100 * card['power_exact']:.2f}%\n\n"
                f"E(N | p₀) = {card['en_p0']:.2f} · "
                f"PET(p₀) = {100 * card['pet_p0']:.1f}%"
            )

st.subheader("What to read next")
st.markdown(
    """
1. **Part I** — sampling distributions, P(Go), Type I error and power for the fixed rule.
2. **Part II** — Simon design cards, early stopping, expected sample size, OC validation.
3. **Part III** — Fixed vs Optimal vs Minimax trade-offs and practical takeaways.
"""
)
