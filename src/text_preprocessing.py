"""
text_preprocessing.py - prepare the text before the two NLP methods run.

    "The batteries aren't GOOOOD!"  ->  the | battery | are | not | good | !

No NLP library is used.
"""

import html
import re
from collections import namedtuple

# word = what the customer wrote, in lower case ("batteries"). norm = the form we compare ("battery").
Token = namedtuple("Token", "word norm")

# A number such as 5.5, or a word (with an apostrophe part), or one punctuation mark.
TOKEN_PATTERN = re.compile(r"\d+(?:\.\d+)+|[^\W_]+(?:'[^\W_]+)*|[^\w\s]")

# A sentence ends at . ! ? followed by a space, a capital letter or the end, or at a new line.
SENTENCE_END = re.compile(r"(?:[.!?\u2026]+[\"')\]]*(?=\s|[A-Z]|$))|\n+")

# Short forms that hide the word "not". All other words with n't are handled in expand_word().
SHORT_FORMS = {
    "can't": ["can", "not"], "won't": ["will", "not"], "shan't": ["shall", "not"], "ain't": ["is", "not"],
    "cannot": ["can", "not"], "dont": ["do", "not"], "doesnt": ["does", "not"], "didnt": ["did", "not"],
    "isnt": ["is", "not"], "wasnt": ["was", "not"], "arent": ["are", "not"], "cant": ["can", "not"],
    "wont": ["will", "not"], "couldnt": ["could", "not"], "wouldnt": ["would", "not"],
    "hasnt": ["has", "not"], "havent": ["have", "not"],
}

# Words that end in "s" but are not plurals.
NOT_PLURAL = {
    "is", "was", "has", "does", "this", "its", "his", "us", "as", "yes", "plus", "always", "gps", "glass",
    "less", "across", "perhaps", "series", "lens", "ios", "news", "besides", "towards", "sometimes",
    "alas", "bonus", "status", "focus",
}
DOUBLE_LETTER_WORDS = {"good", "cool", "too", "poor", "well", "all", "smooth", "bloody"}


def clean_text(text):
    """Repair special characters, for example curly quotes and &amp;."""
    text = html.unescape(str(text))
    for old, new in {"\u2019": "'", "\u2018": "'", "\u00b4": "'", "\u201c": '"', "\u201d": '"', "\u00a0": " "}.items():
        text = text.replace(old, new)
    return text


def split_sentences(text):
    """Cut a review into sentences."""
    sentences, begin = [], 0
    for match in SENTENCE_END.finditer(text):
        sentences.append(text[begin:match.end()])
        begin = match.end()
    sentences.append(text[begin:])
    return [s.strip() for s in sentences if any(character.isalnum() for character in s)]


def expand_word(word):
    """isn't -> is + not, phone's -> phone"""
    if word in SHORT_FORMS:
        return SHORT_FORMS[word]
    if word.endswith("n't"):
        return [word[:-3], "not"]
    return [word.split("'")[0]] if "'" in word else [word]


def squeeze_repeats(word):
    """goooood -> good, soooo -> so"""
    if not re.search(r"([a-z])\1\1", word):
        return word
    double = re.sub(r"([a-z])\1{2,}", r"\1\1", word)
    return double if double in DOUBLE_LETTER_WORDS else re.sub(r"([a-z])\1{2,}", r"\1", word)


def singular(word):
    """batteries -> battery, scratches -> scratch, speakers -> speaker"""
    if len(word) <= 3 or word in NOT_PLURAL or not word.isalpha():
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("sses", "shes", "ches", "xes")):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def tokenize(sentence):
    """Cut a sentence into tokens (words and punctuation marks)."""
    sentence = re.sub(r"(?<=[^\W_])-(?=[^\W_])", " ", sentence)      # battery-life -> battery life
    tokens = []
    for raw in TOKEN_PATTERN.findall(sentence):
        for word in expand_word(raw.lower()):
            word = squeeze_repeats(word)
            if word:
                tokens.append(Token(word, singular(word)))
    return tokens
