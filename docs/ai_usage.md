# AI usage note

**Group 03:** Muhammad Anshal (23SP-73-CS), Imran Baig (23SP-085-CS)
**AI tool:** Claude (Anthropic), December 2026

## What the AI did

- Planned the project and suggested the Kaggle dataset.
- Drafted the code: import, both NLP methods, word lists, database, web page and tests.
- Selected the test reviews with a fixed random seed and **drafted the expected answers**.
- Drafted the documentation.
- Made the code shorter at the end, removed unnecessary files, and redesigned the pages.

No AI model or AI service runs **inside** the app. Both methods are plain Python rules.

## How it was checked

- The automated tests pass (`python -m pytest`).
- After the code was made simpler, the old and the new version were compared on all 67,075 reviews. Every answer was the same.
- The scores come from `python evaluation/evaluate.py` and can be repeated by anyone.
- **Limit:** the same AI drafted the expected answers and the code. This is why the group must check the answers by hand.

## What we did ourselves (to be completed by the group)

- [ ] Muhammad Anshal read `aspect_matcher.py` and can explain it. Date: [DATE]
- [ ] Imran Baig read `sentiment_scorer.py` and can explain it. Date: [DATE]
- [ ] We checked the 50 expected answers in `evaluation/test_cases.csv`. Disagreements: [NUMBER / CASES]
- [ ] We ran the tests and the evaluation on our own computer. Result: [RESULT]
- [ ] Change made by Muhammad Anshal: [DESCRIBE]
- [ ] Change made by Imran Baig: [DESCRIBE]
