"""Method 2: does every feature get the right opinion?"""

import pytest


def check(scorer, text, **expected):
    summary = scorer.analyze_review(text)["summary"]
    assert {feature: polarity for feature, (polarity, _) in summary.items()} == expected


def test_example_of_the_assignment(scorer):
    check(scorer, "Great display but poor battery.", Display="Positive", Battery="Negative")


def test_simple_sentences(scorer):
    check(scorer, "The camera is excellent.", Camera="Positive")
    check(scorer, "The battery is terrible.", Battery="Negative")


@pytest.mark.parametrize("text, polarity", [
    ("The camera is not good.", "Negative"),
    ("The camera isn't good.", "Negative"),
    ("The camera is never good.", "Negative"),
    ("The camera is not bad.", "Positive"),
    ("No problem with the camera.", "Positive"),
])
def test_negation(scorer, text, polarity):
    check(scorer, text, Camera=polarity)


@pytest.mark.parametrize("word", ["but", "however", "though", "yet"])
def test_contrast_words(scorer, word):
    check(scorer, f"The screen is great {word} the battery is awful.", Display="Positive", Battery="Negative")


def test_although_at_the_start(scorer):
    check(scorer, "Although the camera is good, the battery is bad.", Camera="Positive", Battery="Negative")


def test_negation_and_contrast_together(scorer):
    check(scorer, "The camera is not good but the battery is excellent.", Camera="Negative", Battery="Positive")


def test_rule_a_missing_feature(scorer):
    check(scorer, "No SD card.", Storage="Negative")


def test_rule_b_two_features_share_one_opinion(scorer):
    check(scorer, "The camera and battery are great.", Camera="Positive", Battery="Positive")


def test_rule_c_negation_at_the_end(scorer):
    check(scorer, "The camera is great and the battery is not.", Camera="Positive", Battery="Negative")


def test_word_that_names_a_feature_by_itself(scorer):
    check(scorer, "The phone is slow.", Performance="Negative")


def test_other_things_do_not_count(scorer):
    check(scorer, "Fast delivery and a great seller.")


def test_unknown_words(scorer):
    check(scorer, "The zorblax is flumpy.")
    check(scorer, "The camera is flumpy.", Camera="Neutral")


@pytest.mark.parametrize("text", ["", "   ", "!!! ???", "😂😂"])
def test_empty_input(scorer, text):
    check(scorer, text)


def test_intermediate_values(scorer):
    """'bad' is -1 in the word list. 'not' reverses it to +1."""
    answer = scorer.analyze_review("The sound is not bad.")["sentences"][0]["answers"][0]
    opinion = answer["opinions"][0]
    assert (opinion.word, opinion.base_score, opinion.negated_by, opinion.score) == ("bad", -1.0, ["not"], 1.0)
