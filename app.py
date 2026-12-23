"""
app.py - the start file. Start with:  streamlit run app.py

It loads the data and shows the menu. Every page is one short file in views/.
"""

import streamlit as st

from views import common

st.set_page_config(page_title="ProductLens", page_icon="assets/icon.svg", layout="wide",
                   initial_sidebar_state=250)
st.logo("assets/logo.svg", size="large", icon_image="assets/icon.svg")
common.apply_style()
common.load()          # the first start analyzes all reviews, later starts take a second

page = st.navigation({
    "Phones": [
        st.Page("views/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
        st.Page("views/compare.py", title="Compare phones", icon=":material/compare_arrows:"),
        st.Page("views/analyzer.py", title="Review analyzer", icon=":material/rate_review:"),
        st.Page("views/reviews.py", title="Customer reviews", icon=":material/forum:"),
    ],
    "About the project": [
        st.Page("views/how_it_works.py", title="How it works", icon=":material/account_tree:"),
        st.Page("views/evaluation_page.py", title="Evaluation", icon=":material/fact_check:"),
        st.Page("views/dataset_page.py", title="Dataset", icon=":material/database:"),
    ],
})
st.sidebar.caption("CIC-401 NLP · Project 5  \nGroup 03")
page.run()
