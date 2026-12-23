"""Review analyzer: write a new review, see the answer and every step, and save it."""

import streamlit as st

from views import common

EXAMPLES = {
    "Opposite opinions": "Great display but poor battery.",
    "Not good": "The camera is not good but the battery is excellent.",
    "Not bad": "The sound is not bad.",
    "Several features": "The screen is bright and the speakers are loud, but the phone is very slow. No SD card.",
}
scorer, database = common.load()
phones = database.products().set_index("product_id")["title"]
common.header("Review analyzer", "Write a review in English. The program shows its answer and every step it took.")


def use_example():
    if st.session_state["example"]:
        st.session_state["review"] = EXAMPLES[st.session_state["example"]]


left, right = st.columns([1.25, 1])
with left, common.card("input"):
    st.pills("Try an example", list(EXAMPLES), key="example", on_change=use_example)
    with st.form("review_form", border=False):
        text = st.text_area("Your review", key="review", height=110, max_chars=5000,
                            placeholder="Example: The camera is great but the battery is weak.")
        phone = st.selectbox("Phone", list(phones.index), format_func=lambda product: phones[product][:75])
        with st.container(horizontal=True):
            analyze = st.form_submit_button("Analyze", type="primary")
            save = st.form_submit_button("Analyze and save")

analysis = None
with right, common.card("answer"):
    st.subheader("Answer")
    if not (analyze or save):
        st.write("The answer appears here after you click **Analyze**.")
    elif not any(character.isalnum() for character in text):
        st.warning("Please write a review first.")
    else:
        analysis = scorer.analyze_review(text)
        st.html(common.highlight(text))
        for feature, (polarity, score) in analysis["summary"].items():
            st.html(f"{common.pill(polarity, feature + ':')} <span class='small'>score {score:+g}</span>")
        if not analysis["summary"]:
            st.info("No known feature was found in this review.")
        if save and database.add_review(phone, text, analysis):
            st.success("Saved. The review is still here after a restart, and it counts in the comparison.")
        elif save:
            st.info("Not saved again: this review is already saved for this phone.")

if analysis:
    st.header("How the program got this answer")
    st.html("<mark class='feature'>feature</mark> &nbsp; <mark class='good'>good opinion</mark> &nbsp; "
            "<mark class='bad'>bad opinion</mark> &nbsp; <mark class='not'>word that reverses the opinion</mark>")
    common.show_steps(analysis, "step")

saved = database.user_reviews()
if len(saved):
    st.header("Reviews saved in this app")
    st.dataframe(saved, hide_index=True, width="stretch")
