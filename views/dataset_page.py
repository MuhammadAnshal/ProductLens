"""Dataset: where the reviews come from and how they were cleaned."""

import streamlit as st

from src.database import ROOT
from views import common

_, database = common.load()
common.header("Dataset", "Amazon Cell Phones Reviews from Kaggle, version 2, by Griko Nibras. Licence: CC0, public domain.")

# row_counts.md is written by dataset/import_data.py: "| Accepted rows | 67,075 |"
lines = (ROOT / "dataset" / "row_counts.md").read_text(encoding="utf-8").splitlines()[2:]
counts = {name.strip(): number.strip() for _, name, number, _ in (line.split("|") for line in lines)}
for column, (name, number) in zip(st.columns(len(counts)), counts.items()):
    column.metric(name.replace("Reviews without any letter or digit", "Only symbols"), number)

left, right = st.columns([1, 1.2])
with left, common.card("source"):
    st.subheader("Source and import")
    st.markdown("- [Open the dataset on Kaggle](https://www.kaggle.com/datasets/grikomsn/amazon-cell-phones-reviews)\n"
                "- Every review keeps its original text and its Amazon product ID.\n"
                "- The review ID is K + the line number in the original file.\n"
                "- An exact duplicate is the same text on the same phone.")
    st.code("python dataset/import_data.py", language=None)
with right, common.card("fields"):
    st.subheader("Five original records")
    st.dataframe(database.query("""SELECT review_id, product_id, rating, review_date, review_text
                                   FROM reviews WHERE source = 'kaggle' LIMIT 5"""), hide_index=True, width="stretch")
