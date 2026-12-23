"""
import_data.py - clean the original Kaggle file.

    python dataset/import_data.py              uses the zip in dataset/raw/
    python dataset/import_data.py --download   downloads the zip from Kaggle first

Writes cleaned_reviews.csv, products.csv and row_counts.md. The same zip always gives the same output.
"""

import sys
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ZIP_FILE = HERE / "raw" / "amazon-cell-phones-reviews.zip"
DOWNLOAD_URL = "https://www.kaggle.com/api/v1/datasets/download/grikomsn/amazon-cell-phones-reviews"


def download():
    print("Downloading from Kaggle ...")
    request = urllib.request.Request(DOWNLOAD_URL, headers={"User-Agent": "Mozilla/5.0"})
    ZIP_FILE.write_bytes(urllib.request.urlopen(request, timeout=120).read())


def read_zip():
    """Return the original review table and the original phone table."""
    with zipfile.ZipFile(ZIP_FILE) as archive:
        with archive.open("20191226-reviews.csv") as reviews, archive.open("20191226-items.csv") as items:
            return pd.read_csv(reviews), pd.read_csv(items)


def has_words(text):
    return any(character.isalnum() for character in str(text))


def clean_reviews(raw):
    """Remove bad rows. Returns the clean table and the row counts."""
    # The line number in the original file becomes the review ID, so every review can be traced back.
    data = raw.assign(review_id=[f"K{line:06d}" for line in range(2, len(raw) + 2)])
    counts = {"Original rows": len(data)}

    blank = data["body"].isna() | (data["body"].astype(str).str.strip() == "")
    counts["Blank reviews skipped"] = int(blank.sum())
    data = data[~blank]

    no_words = ~data["body"].map(has_words)                       # for example only emoji
    counts["Reviews without any letter or digit skipped"] = int(no_words.sum())
    data = data[~no_words]

    duplicate = data.duplicated(["asin", "body"])                 # same text on the same phone
    counts["Exact duplicates skipped"] = int(duplicate.sum())
    data = data[~duplicate]
    counts["Accepted rows"] = len(data)

    return pd.DataFrame({
        "review_id": data["review_id"],
        "product_id": data["asin"],                               # Amazon's product ID, unchanged
        "rating": data["rating"],
        "review_date": pd.to_datetime(data["date"], format="%B %d, %Y").dt.strftime("%Y-%m-%d"),
        "review_text": data["body"],                              # original text, unchanged
    }), counts


def main():
    if "--download" in sys.argv:
        download()
    raw, items = read_zip()
    reviews, counts = clean_reviews(raw)
    products = items[["asin", "brand", "title"]].set_axis(["product_id", "brand", "product_title"], axis=1)
    reviews.to_csv(HERE / "cleaned_reviews.csv", index=False, encoding="utf-8", lineterminator="\n")
    products.to_csv(HERE / "products.csv", index=False, encoding="utf-8", lineterminator="\n")
    lines = ["| Step | Rows |", "|---|---:|", *(f"| {name} | {count:,} |" for name, count in counts.items())]
    (HERE / "row_counts.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
