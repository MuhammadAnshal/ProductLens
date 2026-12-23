# How it works

Example: **"The sound is not bad but the display is poor."**

## Preparation (`src/text_preprocessing.py`)

The review is cut into sentences and words. Everything becomes lower case, `isn't` becomes `is not`, and `batteries` becomes `battery`.

## Method 1: Aspect Phrase Matcher (`src/aspect_matcher.py`)

**Which feature is the customer talking about?** All feature phrases from `config/aspects.json` are in a tree. Every step is one word:

```
front   -> camera    -> END (Camera)
battery -> END (Battery)
        -> life      -> END (Battery)
screen  -> END (Display)
        -> protector -> END (ignore)
```

`_longest_match()` follows the tree and keeps the longest phrase. In the example it finds `sound` and `display`.

## Method 2: Sentiment Scorer (`src/sentiment_scorer.py`)

**Is the opinion about this feature good or bad?** `analyze_sentence()` runs five steps:

| Step | Function | In the example |
|---|---|---|
| 1. Cut at "but", "however", "although" | `split_clauses()` | `the sound is not bad` / `but the display is poor` |
| 2. Find opinion words (`config/opinion_words.json`) | `find_phrases()` | bad = -1, poor = -1 |
| 3. Give each opinion to the closest feature | `nearest_target()` | bad belongs to Sound, poor belongs to Display |
| 4. "not", "never", "no" reverse the score | `apply_negation()` | not bad = +1 |
| 5. Add up: +0.5 or more is Positive, -0.5 or less is Negative | `polarity_of()` | Sound Positive, Display Negative |

Three small rules help when a feature has no opinion word of its own:

- **Rule A:** "no" directly before the feature. "No SD card" = Storage Negative.
- **Rule B:** features share an opinion. "The camera and battery are great" = both Positive.
- **Rule C:** "not" at the end. "The camera is great and the battery is not" = Battery Negative.

## Baseline (`evaluation/evaluate.py`)

It adds up all opinion words of the review and gives this one opinion to every feature. For "Great display but poor battery" the sum is +2 - 1 = +1, so it says that the battery is good too. That is wrong.

## F1

- **Precision:** how many of our answers are right?
- **Recall:** how many of the expected answers did we find?
- **F1** combines both in one number. 1 is perfect.

## What it does not understand

Sarcasm, spelling mistakes ("cammera"), other languages, and complaints such as "too loud". It can also mix up the reviewed phone and an old phone in the same sentence.
