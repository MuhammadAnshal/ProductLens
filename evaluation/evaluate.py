"""
evaluate.py - which method is better, ours or the simple baseline?

    python evaluation/evaluate.py          scores the 50 unseen reviews and writes results.md

One answer is a pair of feature and polarity, for example (Battery, Negative).
Neutral means "no clear opinion", so it is not counted as an answer.
"""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from src.sentiment_scorer import SentimentScorer
from src.text_preprocessing import clean_text, tokenize

BASELINE, OURS = "Baseline: one opinion for the whole review", "Our method: one opinion per feature"


def load_cases(path=HERE / "test_cases.csv"):
    """Read the reviews. 'Display=Negative; Battery=Positive' -> {'Display': 'Negative', 'Battery': 'Positive'}"""
    with open(path, encoding="utf-8", newline="") as file:
        cases = list(csv.DictReader(file))
    for case in cases:
        case["expected"] = dict(part.strip().split("=") for part in case["expected"].split(";") if "=" in part)
    return cases


def our_method(scorer, text):
    return {feature: polarity for feature, (polarity, _) in scorer.analyze_review(text)["summary"].items()}


def baseline(scorer, text):
    """Add up ALL opinion words of the review and give this one polarity to every feature."""
    tokens = tokenize(clean_text(text))
    total = sum(scorer.scores[key] for _, _, key in scorer.find_phrases(tokens, scorer.scores))
    return {feature: scorer.polarity_of(total) for feature in our_method(scorer, text)}


def pairs(case_id, answers):
    return {(case_id, feature, polarity) for feature, polarity in answers.items() if polarity != "Neutral"}


def f1_score(expected, predicted):
    """Precision: how many of our answers are right? Recall: how many expected answers did we find?"""
    correct = len(expected & predicted)
    precision = correct / len(predicted) if predicted else 0
    recall = correct / len(expected) if expected else 0
    f1 = 2 * precision * recall / (precision + recall) if correct else 0
    return correct, precision, recall, f1


def run(scorer):
    """Both methods answer the same reviews. Returns one row of scores per method, and the cases with all answers."""
    cases, scores = load_cases(), []
    expected = set().union(*(pairs(case["case_id"], case["expected"]) for case in cases))
    for name, method in ((BASELINE, baseline), (OURS, our_method)):
        for case in cases:
            case[name] = method(scorer, case["review_text"])
        predicted = set().union(*(pairs(case["case_id"], case[name]) for case in cases))
        correct, precision, recall, f1 = f1_score(expected, predicted)
        scores.append({"Method": name, "Correct": correct, "Wrong": len(predicted) - correct,
                       "Missed": len(expected) - correct, "Precision": precision, "Recall": recall, "F1": f1})
    return scores, cases


def as_text(answers):
    return "; ".join(f"{feature}={polarity}" for feature, polarity in answers.items())


def main():
    scores, cases = run(SentimentScorer())
    lines = ["## Our method against the baseline", "",
             f"Both methods answered the same **{len(cases)} unseen reviews**.", "",
             "| Method | Correct | Wrong | Missed | Precision | Recall | F1 |", "|---|---:|---:|---:|---:|---:|---:|"]
    lines += [f"| {s['Method']} | {s['Correct']} | {s['Wrong']} | {s['Missed']} "
              f"| {s['Precision']:.3f} | {s['Recall']:.3f} | **{s['F1']:.3f}** |" for s in scores]
    (HERE / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    # answers.csv shows the expected answer and both predictions for every review.
    with open(HERE / "answers.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["case_id", "review_text", "expected", "baseline", "our_method"])
        for case in cases:
            writer.writerow([case["case_id"], case["review_text"],
                             *(as_text(case[key]) for key in ("expected", BASELINE, OURS))])
    print("\n".join(lines), "\n\nSaved: evaluation/results.md and evaluation/answers.csv")


if __name__ == "__main__":
    main()
