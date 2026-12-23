"""
database.py - save the reviews and the results in one SQLite file.

    products   product_id, title
    reviews    review_id, product_id, review_text, rating, review_date, source ('kaggle' or 'user')
    results    review_id, feature, polarity, score, sentences, reason     (one row per feature per review)

SQLite is part of Python. The data is in a file, so it is still there after a restart.
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATABASE_FILE = ROOT / "runtime" / "reviews.db"

TABLES = [
    "CREATE TABLE products (product_id TEXT PRIMARY KEY, title TEXT)",
    """CREATE TABLE reviews (review_id TEXT PRIMARY KEY, product_id TEXT, review_text TEXT,
                             rating INTEGER, review_date TEXT, source TEXT)""",
    "CREATE TABLE results (review_id TEXT, feature TEXT, polarity TEXT, score REAL, sentences TEXT, reason TEXT)",
    "CREATE INDEX reviews_by_product ON reviews(product_id)",       # an index makes searching fast
    "CREATE INDEX results_by_review ON results(review_id)",
]


def save_review(connection, review, analysis):
    """Save one review and its results. review = the six values of the reviews table."""
    connection.execute("INSERT INTO reviews VALUES (?, ?, ?, ?, ?, ?)", review)
    for feature, (polarity, score) in analysis["summary"].items():
        found = [(sentence["sentence"], answer["reason"]) for sentence in analysis["sentences"]
                 for answer in sentence["answers"] if answer["feature"] == feature]
        connection.execute("INSERT INTO results VALUES (?, ?, ?, ?, ?, ?)", (
            review[0], feature, polarity, score,
            "\n".join(sentence for sentence, _ in found), "\n".join(reason for _, reason in found)))


class Database:
    def __init__(self, path=None):
        self.path = Path(path or DATABASE_FILE)
        self.path.parent.mkdir(exist_ok=True)

    def query(self, sql, values=()):
        """Run a SELECT and return a table."""
        with closing(sqlite3.connect(self.path)) as connection:
            return pd.read_sql_query(sql, connection, params=values)

    def is_ready(self):
        return len(self.query("SELECT name FROM sqlite_master WHERE name = 'reviews'")) == 1

    def build(self, products, reviews, scorer):
        """Analyse the complete dataset once. All or nothing: a stopped build saves nothing."""
        with closing(sqlite3.connect(self.path, isolation_level=None)) as connection:
            connection.execute("BEGIN")
            for table in TABLES:
                connection.execute(table)
            for product in products.itertuples():
                connection.execute("INSERT INTO products VALUES (?, ?)", (product.product_id, product.product_title))
            for row in reviews.itertuples():
                review = (row.review_id, row.product_id, row.review_text, row.rating, row.review_date, "kaggle")
                save_review(connection, review, scorer.analyze_review(row.review_text))
            connection.execute("COMMIT")

    def add_review(self, product_id, text, analysis):
        """Save a review written in the app. Returns False if it is already saved."""
        text = text.strip()
        if len(self.query("SELECT 1 FROM reviews WHERE product_id = ? AND review_text = ?", (product_id, text))):
            return False
        now = datetime.now()
        review = (now.strftime("U%Y%m%d%H%M%S%f"), product_id, text, None, now.strftime("%Y-%m-%d"), "user")
        with closing(sqlite3.connect(self.path)) as connection, connection:
            save_review(connection, review, analysis)
        return True

    def products(self):
        """All phones, the one with the most reviews first."""
        return self.query("""SELECT product_id, title, COUNT(review_id) AS reviews
                             FROM products JOIN reviews USING (product_id)
                             GROUP BY product_id ORDER BY reviews DESC, product_id""")

    def totals(self):
        """The numbers on the dashboard."""
        return self.query("""SELECT (SELECT COUNT(*) FROM products) AS phones, (SELECT COUNT(*) FROM reviews) AS reviews,
                                    (SELECT COUNT(DISTINCT review_id) FROM results) AS with_feature""").iloc[0]

    def stars(self, product_id):
        """Average star rating of one phone."""
        return self.query("SELECT AVG(rating) AS stars FROM reviews WHERE product_id = ?", (product_id,))["stars"][0]

    def count_opinions(self, product_id=None):
        """{feature: (number of positive reviews, number of negative reviews)} for one phone, or for all phones"""
        where, values = ("WHERE product_id = ?", (product_id,)) if product_id else ("", ())
        table = self.query(f"""SELECT feature, SUM(polarity = 'Positive') AS good, SUM(polarity = 'Negative') AS bad
                               FROM results JOIN reviews USING (review_id) {where} GROUP BY feature""", values)
        return {row.feature: (row.good, row.bad) for row in table.itertuples()}

    def sentences(self, product_id=None, feature=None, polarity=None, search="", limit=5, skip=0):
        """The customer sentences behind the results. Short texts and strong opinions first. Returns (total, table)."""
        conditions, values = ["sentences LIKE ?"], [f"%{search}%"]
        for column, value in (("product_id", product_id), ("feature", feature), ("polarity", polarity)):
            if value:
                conditions.append(f"{column} = ?")
                values.append(value)
        tables = f"""FROM results JOIN reviews USING (review_id) JOIN products USING (product_id)
                     WHERE {" AND ".join(conditions)}"""
        total = int(self.query(f"SELECT COUNT(*) AS n {tables}", values)["n"][0])
        page = self.query(f"""SELECT product_id, title, feature, polarity, sentences, reason, rating, review_date {tables}
                              ORDER BY LENGTH(sentences) > 200, ABS(score) DESC, review_id LIMIT ? OFFSET ?""", [*values, limit, skip])
        return total, page

    def user_reviews(self):
        """The reviews that were written in the app, newest first."""
        return self.query("""SELECT review_date AS Date, title AS Phone, review_text AS Review,
                                    GROUP_CONCAT(feature || ' = ' || polarity, ', ') AS Result
                             FROM reviews JOIN products USING (product_id) LEFT JOIN results USING (review_id)
                             WHERE source = 'user' GROUP BY review_id ORDER BY review_id DESC""")
