"""Dashboard: what the app does, and the result for all phones together."""

import streamlit as st

from src.comparison import percent
from views import charts, common

scorer, database = common.load()
EXAMPLE = "Great display but poor battery."

answers = scorer.analyze_review(EXAMPLE)["summary"]
st.html(f"""<div class="hero"><div>
  <h1>Four stars do not tell you if the battery is bad.</h1>
  <p>ProductLens reads real customer reviews, finds the feature each customer is talking about,
     and decides if the opinion about that feature is good or bad.</p></div>
  <div class="example"><div class="small">One review, two opinions</div>{common.highlight(EXAMPLE)}
  <div style="margin-top:.6rem">{"".join(common.pill(polarity, feature + ":")
                                         for feature, (polarity, _) in answers.items())}</div></div></div>""")
with st.container(key="links", horizontal=True):
    st.page_link("views/compare.py", label="Compare two phones", icon=":material/compare_arrows:")
    st.page_link("views/analyzer.py", label="Analyze a new review", icon=":material/rate_review:")

totals, counts = database.totals(), database.count_opinions()
shares = {feature: percent(*counts[feature]) for feature in counts}
ranking = sorted(shares, key=shares.get, reverse=True)           # best feature first
columns = st.columns(4)
columns[0].metric("Phones", f"{totals.phones:,}")
columns[1].metric("Reviews analyzed", f"{totals.reviews:,}")
columns[2].metric("Reviews that name a feature", f"{totals.with_feature:,}",
                  help="The other reviews are general, such as 'Great phone!', or not in English.")
columns[3].metric("Features", len(counts))

left, right = st.columns(2)
with left, common.card("opinions"):
    st.subheader(f"{ranking[0]} gets the best opinions, {ranking[-1].lower()} the worst")
    charts.show(charts.opinion_bars(ranking, [shares[feature] for feature in ranking]), 340, "opinions")
    st.caption("Share of positive and negative opinions, all phones together.")
with right, common.card("counts"):
    amounts = {feature: sum(counts[feature]) for feature in counts}
    order = sorted(amounts, key=amounts.get, reverse=True)
    st.subheader(f"Customers write most about the {order[0].lower()}")
    charts.show(charts.count_bars(order, [amounts[feature] for feature in order]), 340, "counts")
    st.caption("Number of reviews with a good or bad opinion about the feature.")
