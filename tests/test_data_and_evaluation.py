"""The import rules, the delivered dataset and the F1 calculation."""

import hashlib

import pandas as pd
import pytest

from dataset.import_data import clean_reviews
from evaluation.evaluate import baseline, f1_score, load_cases, pairs
from src.database import ROOT


def test_cleaning_rules():
    rows = [("A", "Good phone"), ("A", "Good phone"), ("B", "Good phone"), ("A", None), ("A", "  "), ("A", "👍👍")]
    raw = pd.DataFrame(rows, columns=["asin", "body"]).assign(date="January 1, 2019", rating=5)
    clean, counts = clean_reviews(raw)
    assert list(counts.values()) == [6, 2, 1, 1, 2]           # original, blank, no words, duplicate, accepted
    assert list(clean["product_id"]) == ["A", "B"]


def test_dataset_is_large_enough_and_clean():
    data = pd.read_csv(ROOT / "dataset" / "cleaned_reviews.csv", keep_default_na=False)
    assert len(data) == 67_075
    assert data["review_id"].is_unique
    assert not data.duplicated(["product_id", "review_text"]).any()


def test_baseline_gives_the_same_opinion_to_every_feature(scorer):
    assert baseline(scorer, "Great display but poor battery.") == {"Display": "Positive", "Battery": "Positive"}


def test_f1_by_hand():
    correct, precision, recall, f1 = f1_score({1, 2, 3, 4}, {1, 2, 5})
    assert (correct, precision, recall, f1) == (2, pytest.approx(2 / 3), 0.5, pytest.approx(4 / 7))


def test_neutral_is_not_an_answer():
    assert pairs("T1", {"Display": "Negative", "Battery": "Neutral"}) == {("T1", "Display", "Negative")}


def test_expected_answers_were_not_changed():
    """If you correct an expected answer, explain it in mistakes.md and update test_cases.sha256."""
    file = ROOT / "evaluation" / "test_cases.csv"
    assert len(load_cases()) >= 30
    assert hashlib.sha256(file.read_bytes()).hexdigest() == (file.with_suffix(".sha256")).read_text().split()[0]
