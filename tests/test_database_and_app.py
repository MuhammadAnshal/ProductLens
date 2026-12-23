"""Saving, comparing, and the real web page (without a browser)."""

import subprocess
import sys

import pytest
from streamlit.testing.v1 import AppTest

from src.comparison import compare
from src.database import ROOT


def test_comparison(small_database):
    camera, battery = compare(small_database, "P1", "P2", ["Camera", "Battery"])
    assert (camera["A positive %"], camera["B positive %"], camera["Better"]) == (100, 0, "Phone A")
    assert battery["Better"] == "Too few opinions"


def test_supporting_sentences(small_database):
    total, table = small_database.sentences("P1", "Battery", "Negative")
    assert total == 1 and list(table["sentences"]) == ["Battery is poor."]


def test_search_in_the_sentences(small_database):
    assert small_database.sentences(search="terrible")[0] == 12
    assert small_database.sentences(search="' OR 1=1 --")[0] == 0           # unusual text cannot break the query


def test_saved_review_survives_a_restart(small_database, scorer):
    """A completely new Python process reads the review back."""
    text = "Great display but poor battery."
    assert small_database.add_review("P1", text, scorer.analyze_review(text))
    code = "import sys; from src.database import Database; print(Database(sys.argv[1]).user_reviews()['Result'][0])"
    output = subprocess.run([sys.executable, "-c", code, str(small_database.path)],
                            cwd=ROOT, capture_output=True, text=True, check=True)
    assert output.stdout.strip() == "Display = Positive, Battery = Negative"


def test_same_review_is_not_saved_twice(small_database, scorer):
    analysis = scorer.analyze_review("Nice sound")
    assert small_database.add_review("P1", "Nice sound", analysis)
    assert not small_database.add_review("P1", " Nice sound ", analysis)
    assert len(small_database.user_reviews()) == 1


@pytest.fixture
def open_page(small_database, monkeypatch):
    """Opens a real page of the app with the small database."""
    import streamlit
    monkeypatch.setattr("src.database.DATABASE_FILE", small_database.path)
    streamlit.cache_resource.clear()
    yield lambda file: AppTest.from_file(str(ROOT / file), default_timeout=30).run()
    streamlit.cache_resource.clear()


@pytest.mark.parametrize("file", ["app.py", "views/compare.py", "views/analyzer.py", "views/reviews.py",
                                  "views/how_it_works.py", "views/evaluation_page.py", "views/dataset_page.py"])
def test_every_page_opens(open_page, file):
    assert not open_page(file).exception


def write_review(open_page, text, button):
    """Write a review in the analyzer, click the button and return all texts of the page."""
    page = open_page("views/analyzer.py")
    page.text_area(key="review").set_value(text)
    next(b for b in page.button if b.label == button).click()
    page.run()
    assert not page.exception
    return " ".join([str(element.value) for element in [*page.info, *page.warning, *page.success]]
                    + [html.proto.body for html in page.get("html")])


def test_app_analyzes_and_saves_a_review(open_page, small_database):
    page = write_review(open_page, "The sound is not bad but the display is poor.", "Analyze and save")
    assert "Sound: Positive" in page and "Display: Negative" in page and "Saved." in page
    assert len(small_database.user_reviews()) == 1


def test_app_empty_input(open_page, small_database):
    assert "Please write a review first." in write_review(open_page, "  ", "Analyze and save")
    assert small_database.user_reviews().empty


def test_app_unknown_words(open_page):
    assert "No known feature was found" in write_review(open_page, "The zorblax is flumpy $5 *wow*", "Analyze")


def test_html_in_a_review_is_shown_as_text(open_page):
    page = write_review(open_page, "The camera is good <script>alert(1)</script>", "Analyze")
    assert "&lt;script&gt;" in page and "<script>" not in page


def test_app_same_phone_twice(open_page):
    page = open_page("views/compare.py")
    page.selectbox(key="phone_B").set_value(page.selectbox(key="phone_A").value).run()
    assert "two different phones" in page.warning[0].value


def test_saved_review_is_found_in_the_search(open_page, small_database):
    write_review(open_page, "The speakers are excellent.", "Analyze and save")
    page = open_page("views/reviews.py")
    page.text_input[0].set_value("speakers are excellent").run()
    assert not page.exception
    assert "written in this app" in " ".join(html.proto.body for html in page.get("html"))
