"""
sentiment_scorer.py - NLP METHOD 2: is the opinion about THIS feature good or bad?

    Step 1  split_clauses()   cut the sentence at contrast words such as "but"
    Step 2  find_phrases()    find opinion words: great = +2, good = +1, poor = -1, terrible = -2
    Step 3  nearest_target()  give each opinion to the closest feature
    Step 4  apply_negation()  "good" = +1, but "not good" = -1
    Step 5  polarity_of()     add up the scores: Positive, Negative or Neutral

Start reading at analyze_sentence(). It runs the five steps in this order.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

from src.aspect_matcher import AspectMatcher
from src.text_preprocessing import clean_text, split_sentences, tokenize

WORDS_FILE = Path(__file__).resolve().parent.parent / "config" / "opinion_words.json"

MAX_DISTANCE = 6         # an opinion further away than this does not belong to the feature
CLOSE = 2                # "fast charging": fast is close to charging, so it describes charging
NEGATION_WINDOW = 5      # "not" can reverse an opinion up to five words later
PHONE, OTHER = "phone", "other"      # things that are not features: "phone", "delivery"

LINKING_VERBS = {"is", "are", "was", "were", "be", "look", "seem", "feel", "sound", "work", "ha", "have", "get"}
# Words that may stand between "not" and the feature: "won't HOLD A charge"
SMALL_WORDS = {"the", "a", "an", "this", "that", "my", "its", "your", "any", "enough", "even", "hold", "take",
               "taking", "holding", "add", "use", "have", "support", "fully"}


@dataclass
class Opinion:
    """One opinion word. tokens[start:end] is its place in the sentence."""
    word: str
    start: int
    end: int
    base_score: float = 0            # score in the word list
    score: float = 0                 # score after "very" and "not"
    changed_by: str = ""             # for example "very"
    negated_by: list = field(default_factory=list)
    distance: int = 0                # words between the opinion and its feature


@dataclass
class Target:
    """Something an opinion can describe: a feature, the phone itself, or another thing."""
    name: str
    start: int
    end: int
    opinions: list = field(default_factory=list)
    note: str = ""                   # which extra rule was used


def word_key(phrase):
    """'Top notch' -> ('top', 'notch')"""
    return tuple(token.norm for token in tokenize(phrase))


class SentimentScorer:
    def __init__(self):
        self.matcher = AspectMatcher()
        words = json.loads(WORDS_FILE.read_text(encoding="utf-8"))
        self.negations, self.contrasts = set(words["negations"]), set(words["contrasts"])
        self.stronger, self.weaker = set(words["stronger"]), set(words["weaker"])

        # The score of every opinion word: ("great",) = 2, ("poor",) = -1
        self.scores = {word_key(phrase): 0.0 for phrase in words["no_opinion"]}
        for sign, group in ((1, "positive"), (-1, "negative")):
            for strength, phrases in words[group].items():
                self.scores.update({word_key(phrase): sign * float(strength) for phrase in phrases})
        # Words whose score depends on the feature: "long" is good for Battery.
        self.feature_scores = {feature: {word_key(phrase): score for phrase, score in table.items()}
                               for feature, table in words["feature_words"].items()}
        # Words that name a feature by themselves: "slow" is about Performance.
        self.implied = {word_key(phrase): feature for feature, phrases in words["implied"].items() for phrase in phrases}
        # Things that are not features but can also be good or bad.
        self.things = {word_key(phrase): PHONE for phrase in words["phone_words"]}
        self.things.update({word_key(phrase): OTHER for phrase in words["other_things"]})
        self.opinion_phrases = set(self.scores).union(*self.feature_scores.values())

    # ---------------------------------------------------------------- step 1
    def split_clauses(self, tokens):
        """Give every word the number of its part: great display = 0 | but poor battery = 1"""
        numbers, current, comma_splits = [], 0, False
        for index, token in enumerate(tokens):
            if token.word in self.contrasts:
                if index == 0:
                    comma_splits = True          # "Although the camera is good, the battery is bad"
                else:
                    current += 1
            elif token.word == ";" or (token.word == "," and comma_splits):
                current, comma_splits = current + 1, False
            numbers.append(current)
        return numbers

    # ---------------------------------------------------------------- step 2
    @staticmethod
    def find_phrases(tokens, phrases):
        """Find every phrase of a word list, longest first. Returns (start, end, key)."""
        longest = max(len(key) for key in phrases)
        found, position = [], 0
        while position < len(tokens):
            for length in range(longest, 0, -1):
                key = tuple(token.norm for token in tokens[position:position + length])
                if key in phrases:
                    found.append((position, position + len(key), key))
                    position += len(key)
                    break
            else:
                position += 1
        return found

    # ---------------------------------------------------------------- step 3
    @staticmethod
    def distance(opinion, target, tokens):
        """Count the words between them. Each comma, "and" or "or" counts as 3 extra words."""
        feature_first = target.end <= opinion.start                   # "battery is good", not "good battery"
        between = tokens[target.end:opinion.start] if feature_first else tokens[opinion.end:target.start]
        distance = len(between) + 3 * sum(token.word in {",", "and", "or"} for token in between)
        if feature_first and any(token.norm in LINKING_VERBS for token in between):
            distance -= 2                                             # "battery IS good" is a strong connection
        return max(distance, 0)

    def nearest_target(self, opinion, targets, tokens, clauses):
        """The closest target in the same part of the sentence, or None."""
        best, best_distance = None, MAX_DISTANCE + 1
        for target in targets:
            if clauses[target.start] != clauses[opinion.start]:
                continue                                              # never jump over "but"
            distance = self.distance(opinion, target, tokens)
            if distance < best_distance or (distance == best_distance and target.start >= opinion.end):
                best, best_distance = target, distance
        opinion.distance = best_distance
        return best

    # ---------------------------------------------------------------- step 4
    def apply_strength(self, opinion, tokens):
        """The word directly before changes the strength: "very good" x 1.5, "slightly slow" x 0.5"""
        opinion.score = opinion.base_score
        before = tokens[opinion.start - 1].word if opinion.start > 0 else ""
        if before in self.stronger:
            opinion.score, opinion.changed_by = opinion.score * 1.5, before
        elif before in self.weaker:
            opinion.score, opinion.changed_by = opinion.score * 0.5, before

    def apply_negation(self, opinion, first, tokens, clauses):
        """Walk back from the opinion word, at most to position `first`. "not good" is reversed to -1."""
        for index in range(opinion.start - 1, first - 1, -1):
            word = tokens[index].word
            if word in {",", "and", "because", ":"}:
                break                                                 # another part of the sentence begins
            if clauses[index] != clauses[opinion.start]:
                break                                                 # never look behind "but"
            if word in self.negations and tokens[index + 1].word != "only":
                opinion.negated_by.append(word)                       # "not only" is praise, so it is skipped
        if len(opinion.negated_by) % 2 == 1:                          # two negations cancel each other
            if opinion.score > 0:
                opinion.score = -1.0                                  # "not amazing" is bad, but not awful
            else:
                opinion.score = 1.0                                   # "not bad" is good

    # ---------------------------------------------------------------- step 5
    @staticmethod
    def polarity_of(score):
        if score >= 0.5:
            return "Positive"
        return "Negative" if score <= -0.5 else "Neutral"

    # ---------------------------------------------------------------- extra rules
    def rule_a(self, feature, tokens, clauses):
        """A negation directly before the feature: "no storage", "won't hold a charge"."""
        for index in range(feature.start - 1, max(feature.start - 5, -1), -1):
            word = tokens[index].word
            if word in self.negations and clauses[index] == clauses[feature.start]:
                feature.opinions = [Opinion(word, index, index + 1, -1.0, -1.0)]
                feature.note = f"'{word}' stands before the feature"
            if word not in SMALL_WORDS:
                break

    def rule_b(self, feature, opinions, clauses):
        """Weak evidence: all opinions in the same part are good, or all are bad."""
        near = [opinion for opinion in opinions if clauses[opinion.start] == clauses[feature.start]]
        if len({opinion.score > 0 for opinion in near}) == 1:
            score = 0.5 if near[0].score > 0 else -0.5
            feature.opinions = [Opinion(near[0].word, near[0].start, near[0].end, near[0].base_score, score)]
            feature.note = "weak evidence, all opinions in this part of the sentence point the same way"

    def rule_c(self, features, opinions, tokens):
        """A negation at the end reverses the last opinion: "The camera is great and the battery is NOT." """
        words = [token.word for token in tokens if token.word[0].isalnum()]
        if features and opinions and words[-1] in self.negations:
            last = opinions[-1]
            score = -1.0 if last.score > 0 else 1.0
            features[-1].opinions = [Opinion(last.word, last.start, last.end, last.base_score, score,
                                             negated_by=[words[-1]])]
            features[-1].note = "the sentence ends with a negation, so the last opinion is reversed"

    # ---------------------------------------------------------------- everything together
    def analyze_sentence(self, sentence):
        """Run all steps on one sentence and keep the intermediate results."""
        tokens = tokenize(sentence)
        matches = self.matcher.find_features(tokens)                               # method 1 finds the features
        features = [Target(match.feature, match.start, match.end) for match in matches]
        used = {index for match in matches for index in range(match.start, match.end)}
        things = [Target(self.things[key], start, end)                             # "phone", "delivery"
                  for start, end, key in self.find_phrases(tokens, self.things) if start not in used]
        targets, opinions = features + things, []

        clauses = self.split_clauses(tokens)                                       # step 1
        for start, end, key in self.find_phrases(tokens, self.opinion_phrases):    # step 2
            opinion = Opinion(" ".join(token.word for token in tokens[start:end]), start, end)
            target = self.nearest_target(opinion, targets, tokens, clauses)        # step 3
            if key in self.implied and (target is None or target.name == PHONE or opinion.distance > CLOSE):
                target = Target(self.implied[key], start, end)                     # "slow" names Performance itself
                features.append(target)
                opinion.distance = 0
            opinion.base_score = self.scores.get(key, 0)
            if target and key in self.feature_scores.get(target.name, {}):
                opinion.base_score = self.feature_scores[target.name][key]
            if opinion.base_score == 0:
                continue                                                           # not an opinion here
            self.apply_strength(opinion, tokens)                                   # step 4
            previous_end = opinions[-1].end if opinions else 0                     # "not" reverses one opinion only
            self.apply_negation(opinion, max(start - NEGATION_WINDOW, previous_end), tokens, clauses)
            opinions.append(opinion)
            if target:
                target.opinions.append(opinion)

        features.sort(key=lambda feature: feature.start)
        for feature in features:
            if not feature.opinions:
                self.rule_a(feature, tokens, clauses)
            if not feature.opinions:
                self.rule_b(feature, opinions, clauses)
        self.rule_c(features, opinions, tokens)

        parts = [" ".join(token.word for token, clause in zip(tokens, clauses) if clause == number)
                 for number in sorted(set(clauses))]
        return {"sentence": sentence, "tokens": [token.word for token in tokens], "matches": matches,
                "clauses": parts, "answers": self.add_up(features)}

    def add_up(self, features):
        """Step 5: one answer per feature, with all its opinions and the reason."""
        answers = []
        for name in dict.fromkeys(feature.name for feature in features):
            mentions = [feature for feature in features if feature.name == name]
            found = {opinion.start: opinion for mention in mentions for opinion in mention.opinions}
            opinions = [found[start] for start in sorted(found)]                   # every opinion counts once
            score = round(sum(opinion.score for opinion in opinions), 2)
            note = next((mention.note for mention in mentions if mention.note), "")
            answers.append({"feature": name, "polarity": self.polarity_of(score), "score": score,
                            "opinions": opinions, "reason": self.explain(score, opinions, note)})
        return answers

    def explain(self, score, opinions, note):
        """The reason in words: "Positive because 'bad' reversed by 'not' = +1; total +1." """
        if not opinions:
            return "Neutral because no opinion word is connected to this feature."
        parts = []
        for opinion in opinions:
            text = f"'{opinion.word}'"
            if opinion.changed_by:
                text += f" (with '{opinion.changed_by}')"
            if len(opinion.negated_by) % 2 == 1:
                text += f" reversed by '{opinion.negated_by[0]}'"
            parts.append(f"{text} = {opinion.score:+g}")
        reason = f"{self.polarity_of(score)} because {', '.join(parts)}; total {score:+g}."
        return reason + (f" Rule: {note}." if note else "")

    def analyze_review(self, text):
        """Analyse a complete review. summary = {feature: (polarity, score)}"""
        sentences = [self.analyze_sentence(sentence) for sentence in split_sentences(clean_text(text or ""))]
        totals = {}
        for sentence in sentences:
            for answer in sentence["answers"]:
                totals[answer["feature"]] = round(totals.get(answer["feature"], 0) + answer["score"], 2)
        return {"summary": {feature: (self.polarity_of(score), score) for feature, score in totals.items()},
                "sentences": sentences}
