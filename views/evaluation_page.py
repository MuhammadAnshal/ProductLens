"""Evaluation: our method against the simple baseline. The scores are calculated live."""

import pandas as pd
import streamlit as st

from evaluation.evaluate import BASELINE, OURS, as_text, run
from src.database import ROOT
from views import charts, common

scorer, _ = common.load()
scores, cases = run(scorer)
base, ours = scores
common.header("Evaluation", f"Both methods answered the same {len(cases)} unseen reviews. "
              "An answer is correct only if the feature **and** the opinion are correct.")

columns = st.columns(4)
columns[0].metric("F1 of our method", f"{ours['F1']:.3f}", f"{ours['F1'] - base['F1']:+.3f} against the baseline")
columns[1].metric("F1 of the baseline", f"{base['F1']:.3f}", "one opinion per review", delta_color="off", delta_arrow="off")
columns[2].metric("Correct answers", ours["Correct"], f"{ours['Correct'] - base['Correct']:+d} against the baseline")
columns[3].metric("Wrong answers", ours["Wrong"], f"{ours['Wrong'] - base['Wrong']:+d} against the baseline", delta_color="inverse")

left, right = st.columns([1.3, 1])
with left, common.card("scores"):
    st.subheader("Our method is better in all three scores")
    charts.show(charts.score_columns(scores), 330, "scores")
with right, common.card("meaning"):
    st.subheader("What the scores mean")
    st.markdown("- **Precision:** how many of our answers are right?\n"
                "- **Recall:** how many of the expected answers did we find?\n"
                "- **F1:** both together in one number. 1 is perfect.")
    st.markdown("**Why is the baseline weaker?** It gives one opinion to every feature. "
                "For \"Great display but poor battery\" it says that the battery is good too.")

with common.card("mistakes"):
    st.markdown((ROOT / "evaluation" / "mistakes.md").read_text(encoding="utf-8"))
with st.expander(f"All {len(cases)} test reviews with the expected answers and both methods"):
    st.dataframe(pd.DataFrame([{
        "Review": case["review_text"], "Expected": as_text(case["expected"]),
        "Baseline": as_text(case[BASELINE]), "Our method": as_text(case[OURS])} for case in cases]),
        hide_index=True, width="stretch")
