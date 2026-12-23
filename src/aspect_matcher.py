"""
aspect_matcher.py - NLP METHOD 1: which feature is the customer talking about?

All feature phrases are stored in a tree. Every step down the tree is one word:

    front   -> camera    -> END (Camera)
    battery -> END (Battery)
            -> life      -> END (Battery)
    screen  -> END (Display)
            -> protector -> END (ignore)

We walk along the sentence and keep the LONGEST phrase, so "front camera" wins over "camera".
The tree contains whole words, so "ram" is never found inside "program".
"""

import json
from collections import namedtuple
from pathlib import Path

from src.text_preprocessing import tokenize

CONFIG_FILE = Path(__file__).resolve().parent.parent / "config" / "aspects.json"
END = "END"              # a phrase is complete here. All words in the tree are lower case, so END is unique.
IGNORE = "ignore"        # phrases such as "screen protector" that are not about a feature

# start and end are word positions: tokens[start:end] is the phrase
Match = namedtuple("Match", "feature phrase start end")


class AspectMatcher:
    def __init__(self):
        config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        self.features = list(config["aspects"])
        self.tree = {}
        for feature, phrases in config["aspects"].items():
            for phrase in phrases:
                self._add_phrase(phrase, feature)
        for phrase in config["ignore"]:
            self._add_phrase(phrase, IGNORE)

    def _add_phrase(self, phrase, feature):
        """Put one phrase in the tree, one word per step."""
        node = self.tree
        for token in tokenize(phrase):
            node = node.setdefault(token.norm, {})
        node[END] = (feature, phrase)

    def _longest_match(self, tokens, start):
        """Return the longest phrase that begins at position start, or None."""
        node, best = self.tree, None
        for index in range(start, len(tokens)):
            node = node.get(tokens[index].norm)                   # one step down the tree
            if node is None:
                break                                             # no phrase continues with this word
            if END in node:
                feature, phrase = node[END]
                best = Match(feature, phrase, start, index + 1)   # a longer phrase replaces a shorter one
        return best

    def find_features(self, tokens):
        """Find all feature phrases in one sentence."""
        matches, position = [], 0
        while position < len(tokens):
            match = self._longest_match(tokens, position)
            if match is None:
                position += 1                                     # nothing starts here, try the next word
                continue
            if match.feature != IGNORE:
                matches.append(match)
            position = match.end                                  # continue after the phrase
        return matches
