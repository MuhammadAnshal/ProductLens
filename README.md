# ProductLens: Product Feature Comparison

ProductLens reads phone reviews, finds which feature the customer is talking about, decides if the opinion is good or bad, and compares two phones.

> "Great display but poor battery" -> **Display: Positive**, **Battery: Negative**

**Live app:** https://phone-review-lens.streamlit.app

**CIC-401 Natural Language Processing, UIT University, Project 5**

| Group 03 | Roll number | Part of the project | Video |
|---|---|---|---|
| Muhammad Anshal | 23SP-73-CS | Dataset import, Method 1 (Aspect Phrase Matcher), database | [ADD LINK] |
| Imran Baig | 23SP-085-CS | Method 2 (Sentiment Scorer), baseline and evaluation, review analyzer page | [ADD LINK] |

![Compare two phones](assets/compare.png)

## Start the app on Windows

1. Install **Python 3.11 or newer** from https://www.python.org/downloads/ and tick **Add python.exe to PATH**.
2. Extract the ZIP and double-click **`start_windows.bat`**.

The first start installs the packages and analyzes all reviews. This takes a few minutes and needs internet. Later starts take seconds.

By hand, in a Command Prompt in this folder:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Pages of the app

| Page | What it does |
|---|---|
| Dashboard | the whole dataset in a few numbers and two charts |
| Compare phones | two phones, feature by feature, with the customer sentences behind the numbers |
| Review analyzer | write a new review, see the answer and every step, and save it |
| Customer reviews | search the original sentences by phone, feature, opinion or word |
| How it works | both methods in short, with a sentence you can change |
| Evaluation | our method against the simple baseline, and two real mistakes |
| Dataset | source, licence, and accepted and skipped rows |

## The two methods

1. **Aspect Phrase Matcher:** finds the feature. The phrases are stored in a tree of words, and the longest phrase wins.
2. **Sentiment Scorer:** decides good or bad, with rules for negation ("not good") and contrast ("but").

Both are our own Python rules. No NLP library and no trained model is used. See [docs/how_it_works.md](docs/how_it_works.md).

## Results on 50 unseen reviews

| Method | Precision | Recall | F1 |
|---|---:|---:|---:|
| Baseline: one opinion for the whole review | 0.738 | 0.620 | 0.674 |
| **Our method: one opinion per feature** | 0.867 | 0.720 | **0.787** |

Mistakes, one improvement and the earlier test rounds: [evaluation/mistakes.md](evaluation/mistakes.md)

## Commands

| Task | Command |
|---|---|
| Start the app | `streamlit run app.py` |
| Import the dataset again | `python dataset/import_data.py` |
| Run the tests | `python -m pytest` |
| Run the evaluation | `python evaluation/evaluate.py` |

If you change the word lists or the rules, close the app and delete the `runtime` folder. The next start analyzes all reviews again. This also deletes the reviews you saved.

## Files

```
app.py                      starts the app and shows the menu
views/                      one short file for each page, plus charts.py and common.py
src/text_preprocessing.py   cuts a review into sentences and words
src/aspect_matcher.py       Method 1
src/sentiment_scorer.py     Method 2
src/comparison.py           compares two phones
src/database.py             saves reviews and results (SQLite)
config/                     feature phrases and opinion words
dataset/                    Kaggle data and import script
evaluation/                 50 test reviews, baseline and scores
tests/                      automated tests
docs/                       how it works, AI usage note
```

**Needed packages:** Streamlit (web page), Plotly (charts), Pandas (tables), Pytest (tests).

**Dataset:** Amazon Cell Phones Reviews by Griko Nibras, Kaggle, CC0. Details and row counts: [dataset/README.md](dataset/README.md)

**AI use:** [docs/ai_usage.md](docs/ai_usage.md)
