"""Compare phones: two phones, feature by feature, with the customer sentences behind the numbers."""

import streamlit as st

from src.comparison import MINIMUM_OPINIONS, SIMILAR, compare
from views import charts, common

NOTE_9, MOTO_G6 = "B07FZH9BGV", "B07WSJYDXX"          # the two phones shown at the start
scorer, database = common.load()
phones = database.products().set_index("product_id")
ids = list(phones.index)

common.header("Compare phones", "Choose two phones. The numbers come from what customers wrote about each feature.")


def choose_phone(letter, start, colour):
    """A white box with the phone, its product ID, its number of reviews and its stars."""
    with common.card(f"phone_{letter}"):
        st.html(f"<span class='dot' style='background:{colour}'></span><b>Phone {letter}</b>")
        phone = st.selectbox(f"Phone {letter}", ids, ids.index(start) if start in ids else ids.index(ids[letter == "B"]),
                             lambda product: phones.title[product][:75], key=f"phone_{letter}",
                             label_visibility="collapsed", help="Type a name to search")
        st.caption(f"Product ID {phone} · {phones.reviews[phone]:,} reviews · {database.stars(phone):.1f} of 5 stars")
    return phone, common.short_name(phones.title[phone])


left, right = st.columns(2)
with left:
    phone_a, name_a = choose_phone("A", NOTE_9, charts.PHONE_COLOURS[0])
with right:
    phone_b, name_b = choose_phone("B", MOTO_G6, charts.PHONE_COLOURS[1])
if phone_a == phone_b:
    st.warning("Please choose two different phones.")
    st.stop()
if name_a == name_b:                                   # two versions of the same phone
    name_a, name_b = f"{name_a} (A)", f"{name_b} (B)"

rows = compare(database, phone_a, phone_b, scorer.matcher.features)
better = [row["Better"] for row in rows]
columns = st.columns(3)
columns[0].metric(f"{name_a} is better in", f"{better.count('Phone A')} of {len(rows)}")
columns[1].metric(f"{name_b} is better in", f"{better.count('Phone B')} of {len(rows)}")
columns[2].metric("Similar or too few opinions", f"{better.count('Similar') + better.count('Too few opinions')} of {len(rows)}")

left, right = st.columns([1.15, 1])
with left, common.card("chart"):
    st.subheader("Positive opinions per feature")
    charts.show(charts.phone_dots(rows, name_a, name_b), 400, "dots")
with right, common.card("table"):
    st.subheader("The numbers")
    st.dataframe([{
        "Feature": row["Feature"],
        "Phone A": f"{row['A positive %']}% of {row['A opinions']}" if row["A opinions"] else "-",
        "Phone B": f"{row['B positive %']}% of {row['B opinions']}" if row["B opinions"] else "-",
        "Better": row["Better"].replace("Too few opinions", "Too few")} for row in rows], hide_index=True, width="stretch")
    st.caption(f"\"82% of 116\" = 116 reviews have an opinion about this feature, and 82% of them are positive. "
               f"Less than {SIMILAR} points difference = Similar. Fewer than {MINIMUM_OPINIONS} opinions = Too few, no winner. "
               "The numbers show what reviewers wrote, not which phone is technically better.")

st.header("Read what customers wrote")
with st.container(horizontal=True, gap="large"):
    feature = st.pills("Feature", scorer.matcher.features, default="Battery", key="feature") or "Battery"
    polarity = st.segmented_control("Opinion", ["Positive", "Negative"], default="Positive", key="polarity") or "Positive"
for column, letter, name, phone in zip(st.columns(2), "AB", (name_a, name_b), (phone_a, phone_b)):
    total, sentences = database.sentences(phone, feature, polarity)
    with column, common.card(f"sentences_{letter}"):
        st.markdown(f"**{name}** · {total:,} {polarity.lower()} reviews about {feature.lower()}")
        for row in sentences.itertuples():
            common.show_review(row)
        if not total:
            st.write("No review matches this choice.")
