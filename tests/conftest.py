"""Shared by all tests: the scorer and a small made-up database. The real database is never touched."""

import pandas as pd
import pytest

from src.database import Database
from src.sentiment_scorer import SentimentScorer


@pytest.fixture(scope="session")
def scorer():
    return SentimentScorer()


@pytest.fixture
def small_database(tmp_path, scorer):
    products = pd.DataFrame({"product_id": ["P1", "P2"], "product_title": ["Test Phone One", "Test Phone Two"]})
    rows = [("P1", f"The camera is great, day {n}.") for n in range(12)]
    rows += [("P2", f"The camera is terrible, day {n}.") for n in range(12)]
    rows += [("P1", "Battery is poor."), ("P2", "Battery is excellent.")]
    reviews = pd.DataFrame([{"review_id": f"K{n:06d}", "product_id": phone, "review_text": text, "rating": 3,
                             "review_date": "2019-01-01"} for n, (phone, text) in enumerate(rows)])
    database = Database(tmp_path / "test.db")
    database.build(products, reviews, scorer)
    return database
