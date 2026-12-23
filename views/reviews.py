"""Customer reviews: search the original sentences of all phones."""

import pandas as pd
import streamlit as st

from views import common

PAGE_SIZE = 10
scorer, database = common.load()
phones = database.products().set_index("product_id")["title"]
common.header("Customer reviews", "Search the original sentences, with the feature and the opinion that the program found.")


def first_page():
    st.session_state["page"] = 1


with common.card("filters"):
    columns = st.columns([2, 1, 1, 1.3])
    phone = columns[0].selectbox("Phone", [None, *phones.index], on_change=first_page,
                                 format_func=lambda product: phones[product][:75] if product else "All phones")
    feature = columns[1].selectbox("Feature", [None, *scorer.matcher.features], on_change=first_page,
                                   format_func=lambda name: name or "All features")
    polarity = columns[2].selectbox("Opinion", [None, "Positive", "Negative", "Neutral"], on_change=first_page,
                                    format_func=lambda name: name or "All opinions")
    search = columns[3].text_input("Contains the word", placeholder="for example: selfie", on_change=first_page)

page = st.session_state.setdefault("page", 1)
total, table = database.sentences(phone, feature, polarity, search.strip(), PAGE_SIZE, (page - 1) * PAGE_SIZE)
if not total:
    st.info("Nothing found. Remove a filter to see more.")
    st.stop()
pages = (total + PAGE_SIZE - 1) // PAGE_SIZE
left, right = st.columns([5, 1])
left.subheader(f"{total:,} results")
right.number_input(f"Page (1 to {pages:,})", 1, pages, key="page")
for number, row in enumerate(table.itertuples()):
    with common.card(f"review_{number}"):
        stars = f"{row.rating:.0f} of 5 stars" if pd.notna(row.rating) else "written in this app"
        common.show_review(row, f"{common.pill(row.polarity, row.feature + ':')} <span class='small'>"
                                f"{common.short_name(row.title)} · {stars} · {row.review_date}</span>")
