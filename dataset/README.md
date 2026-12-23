# Dataset

| | |
|---|---|
| Name | Amazon Cell Phones Reviews, version 2, by Griko Nibras |
| Kaggle page | https://www.kaggle.com/datasets/grikomsn/amazon-cell-phones-reviews |
| Licence | CC0: Public Domain |
| Files in the zip | `20191226-reviews.csv` (reviews), `20191226-items.csv` (phones) |

## Import command

```
python dataset/import_data.py
```

The original zip is already in `dataset/raw/`. Add `--download` to download it from Kaggle again.

## Accepted and skipped rows

| Step | Rows |
|---|---:|
| Original rows | 67,986 |
| Blank reviews skipped | 26 |
| Reviews without any letter or digit skipped (only emoji) | 91 |
| Exact duplicates skipped (same text on the same phone) | 794 |
| **Accepted rows** | **67,075** |

The import command writes these numbers to `row_counts.md`.

## Fields in cleaned_reviews.csv

| Field | Meaning |
|---|---|
| `review_id` | K + line number in the original file, so every review can be found again |
| `product_id` | Amazon's product ID (`asin`), unchanged |
| `rating` | 1 to 5 stars |
| `review_date` | date of the review |
| `review_text` | original text (`body`), unchanged |

The original file also has the reviewer name, title, verified mark and helpful votes. The project does not need them.
