"""common.py - things that several pages use: loading, design, coloured words and the step-by-step view."""

import html
import re

import pandas as pd
import streamlit as st

from src.database import ROOT, Database
from src.sentiment_scorer import SentimentScorer

ICONS = {"Positive": "▲", "Negative": "▼", "Neutral": "●"}

STYLE = """<style>
.block-container {padding-top: 3.2rem; max-width: 1240px;}
[class*="st-key-card"] {background: #fff; border: 1px solid #dfe4ec; border-radius: 14px; padding: 1.1rem 1.25rem;}
[data-testid="stMetric"] {background: #fff; border: 1px solid #dfe4ec; border-radius: 14px; padding: .9rem 1.1rem;}
.hero {background: #101c2e; color: #e6ecf5; border-radius: 18px; padding: 2.1rem 2.3rem; display: flex; gap: 2.5rem;
       align-items: center; flex-wrap: wrap;}
.hero > div {flex: 1 1 330px;}
.hero h1 {color: #fff; font-size: 2.05rem; line-height: 1.2; margin: 0 0 .7rem; padding: 0;}
.hero p {color: #b9c6d9; font-size: 1.03rem; line-height: 1.55; margin: 0;}
.hero .example {background: #fff; color: #16202e; border-radius: 14px; padding: 1.1rem 1.25rem;}
.quote {font-size: 1.03rem; line-height: 1.75;}
.small {color: #5a6779; font-size: .9rem; line-height: 1.5;}
mark, .word {padding: 1px 6px; border-radius: 5px; color: #16202e;}
.word {display: inline-block; background: #eef2f7; margin: 0 4px 6px 0; padding: 3px 9px;}
.feature {background: #ffe39a; font-weight: 600;}
.good {background: #cfe2fb; font-weight: 600;}
.bad {background: #fbd3d3; font-weight: 600;}
.not {background: #16202e; color: #fff; font-weight: 600;}
.pill {display: inline-block; border-radius: 999px; padding: 3px 12px; font-weight: 600; font-size: .92rem; margin: 0 6px 5px 0;}
.pill.Positive {background: #dbe9fc; color: #0f4a96;}
.pill.Negative {background: #fde0e0; color: #97201f;}
.pill.Neutral {background: #e8ecf2; color: #445064;}
.st-key-links a {background: #2370cd; border-radius: 10px; padding: .55rem 1.1rem;}
.st-key-links a:hover {background: #1b5aa6;}
.st-key-links a * {color: #fff !important; font-weight: 600;}
[class*="st-key-card_sentences"] .review {border-top: 1px solid #e7ebf1; padding-top: .8rem;}
.dot {display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 8px;}
@media (max-width: 1150px) {          /* small screens: boxes go below each other */
  [data-testid="stHorizontalBlock"] {flex-wrap: wrap;}
  [data-testid="stColumn"]:has([class*="st-key-card"]) {min-width: 100%;}
  [data-testid="stColumn"]:has([data-testid="stMetric"]) {min-width: calc(50% - 1rem);}
  [class*="st-key-card"] [data-testid="stColumn"] {min-width: 260px;}
}
</style>"""


def apply_style():
    st.html(STYLE)


@st.cache_resource(show_spinner="Loading. The first start analyzes 67,075 reviews and takes a few minutes.", show_time=True)
def load():
    """Runs once, not on every click. The first start also analyzes the dataset and saves the results."""
    scorer, database = SentimentScorer(), Database()
    if not database.is_ready():
        products = pd.read_csv(ROOT / "dataset" / "products.csv")
        reviews = pd.read_csv(ROOT / "dataset" / "cleaned_reviews.csv", keep_default_na=False)
        database.build(products, reviews, scorer)
    return scorer, database


def header(title, text):
    st.title(title)
    st.markdown(text)


def card(name):
    """A white box. Every box on a page needs its own name."""
    return st.container(key=f"card_{name}", height="stretch")


def short_name(title):
    """'Samsung Galaxy Note 9 Factory Unlocked Phone with ...' -> 'Samsung Galaxy Note 9'"""
    name = re.split(r"\s*[,(|]|\s+[-\u2013]\s|\s+(?:Factory|Unlocked|with)\b", title)[0]
    return name[:45] if len(name) > 3 else title[:45]


def pill(polarity, text=""):
    return f"<span class='pill {polarity}'>{ICONS[polarity]} {html.escape(text)} {polarity}</span>"


def highlight(text, only_feature=None):
    """The customer text as HTML. Feature = yellow, good opinion = blue, bad opinion = red.

    With only_feature, only the sentences with an opinion about this feature are shown (if there are any).
    """
    scorer, _ = load()
    sentences = scorer.analyze_review(text)["sentences"]
    if only_feature:
        sentences = [sentence for sentence in sentences for answer in sentence["answers"]
                     if answer["feature"] == only_feature and answer["opinions"]] or sentences
    result = []
    for sentence in sentences:
        colours = {}
        for match in sentence["matches"]:
            if only_feature in (None, match.feature):
                colours[" ".join(sentence["tokens"][match.start:match.end])] = "feature"
        for answer in sentence["answers"]:
            if only_feature in (None, answer["feature"]):
                for opinion in answer["opinions"]:
                    colours[opinion.word] = "good" if opinion.score > 0 else "bad"
        page = html.escape(sentence["sentence"])
        if colours:
            words = [re.escape(word).replace(r"\ ", r"[\s-]+") for word in sorted(colours, key=len, reverse=True)]
            page = re.sub(rf"\b({'|'.join(words)})\b", lambda found: "<mark class='{}'>{}</mark>".format(
                colours[re.sub(r"[\s-]+", " ", found.group().lower())], found.group()), page, flags=re.IGNORECASE)
        result.append(page)
    return "<div class='quote'>" + "<br>".join(result) + "</div>"


def show_review(row, about=""):
    """One result from the database: the coloured sentences and the reason."""
    reasons = [line for line in row.reason.split("\n") if not line.startswith("Neutral because no")] or [row.reason]
    st.html(f"<div class='review'>{about}{highlight(row.sentences, row.feature)}"
            f"<div class='small'>{html.escape(' '.join(reasons))}</div></div>")


def show_steps(analysis, name):
    """The intermediate results of both methods, one box per sentence."""
    for number, sentence in enumerate(analysis["sentences"]):
        opinions = [(answer["feature"], opinion) for answer in sentence["answers"] for opinion in answer["opinions"]]
        with card(f"{name}_{number}"):
            left, right = st.columns(2, gap="large")
            left.markdown("**Step 1 · Words**")
            left.html(coloured_words(sentence, opinions))
            left.markdown("**Step 2 · Method 1 finds the features**")
            left.html("<br>".join(f"<mark class='feature'>{html.escape(match.phrase)}</mark> &rarr; {match.feature}"
                                  for match in sentence["matches"]) or "No feature phrase in this sentence.")
            right.markdown("**Step 3 · Method 2 cuts the sentence at contrast words**")
            right.html("".join(f"<div>{part_number}. {html.escape(part)}</div>"
                               for part_number, part in enumerate(sentence["clauses"], start=1)))
            right.markdown("**Step 4 · Method 2 scores the opinion words**")
            if opinions:
                right.dataframe([{
                    "Feature": feature, "Opinion word": opinion.word, "Word score": opinion.base_score,
                    "Changed by": " ".join([opinion.changed_by, *opinion.negated_by]).strip() or "-",
                    "Final score": opinion.score}
                    for feature, opinion in opinions], hide_index=True, width="stretch")
            else:
                right.write("No opinion word belongs to a feature.")
            if sentence["answers"]:
                st.markdown("**Step 5 · Method 2 adds up the scores**")
            for answer in sentence["answers"]:
                st.html(f"{pill(answer['polarity'], answer['feature'] + ':')} "
                        f"<span class='small'>{html.escape(answer['reason'])}</span>")


def coloured_words(sentence, opinions):
    """All words of the sentence as small boxes."""
    colours = {}
    for match in sentence["matches"]:
        colours.update({index: "feature" for index in range(match.start, match.end)})
    for _, opinion in opinions:
        colours.update({index: "good" if opinion.score > 0 else "bad" for index in range(opinion.start, opinion.end)})
    reversing = {word for _, opinion in opinions for word in opinion.negated_by}
    return "".join(f"<span class='word {colours.get(index, 'not' if word in reversing else '')}'>{html.escape(word)}</span>"
                   for index, word in enumerate(sentence["tokens"]))
