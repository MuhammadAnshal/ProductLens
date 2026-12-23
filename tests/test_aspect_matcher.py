"""Method 1: does it find the right features?"""

import pytest

from src.aspect_matcher import AspectMatcher
from src.text_preprocessing import tokenize

matcher = AspectMatcher()


def features(sentence):
    return [match.feature for match in matcher.find_features(tokenize(sentence))]


def test_two_features_in_one_sentence():
    assert features("The camera and the battery backup") == ["Camera", "Battery"]


def test_the_longest_phrase_wins():
    matches = matcher.find_features(tokenize("The front camera works"))
    assert [match.phrase for match in matches] == ["front camera"]


@pytest.mark.parametrize("text", ["BATTERY", "Batteries", "battery-life", "battery's", "Battery."])
def test_different_forms_of_a_word(text):
    assert features(text) == ["Battery"]


def test_ram_is_not_found_inside_program():
    assert features("the program") == []


def test_ignored_phrase_is_not_a_feature():
    assert features("It came with a screen protector") == []


@pytest.mark.parametrize("text", ["", "zorblax flumph"])
def test_empty_and_unknown_text(text):
    assert features(text) == []
