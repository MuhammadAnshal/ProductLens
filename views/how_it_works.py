"""How it works: the two methods, shown live on one sentence."""

import streamlit as st

from views import common

scorer, _ = common.load()
common.header("How it works", "Two methods work together. Both are our own Python rules, without a trained model.")

left, right = st.columns(2)
with left, common.card("method_1"):
    st.subheader("Method 1: which feature?")
    st.markdown("All feature phrases are in a tree. Every step down the tree is one word, and the **longest** phrase wins. "
                "So \"front camera\" is one phrase, and \"ram\" is never found inside \"program\".")
    st.code("front   -> camera    -> END (Camera)\n"
            "battery -> END (Battery)\n"
            "        -> life      -> END (Battery)\n"
            "screen  -> END (Display)\n"
            "        -> protector -> END (ignore)", language=None)
with right, common.card("method_2"):
    st.subheader("Method 2: good or bad?")
    st.markdown("1. **Cut** the sentence at \"but\", \"however\", \"although\".\n"
                "2. **Find** opinion words: great = +2, good = +1, poor = -1, terrible = -2.\n"
                "3. **Connect** each opinion to the closest feature in the same part.\n"
                "4. **Reverse** the score after \"not\", \"never\" or \"no\". \"Not bad\" becomes +1.\n"
                "5. **Add up:** +0.5 or more is Positive, -0.5 or less is Negative.")

st.header("Watch it work")
sentence = st.text_input("Change the sentence and press Enter", "The sound is not bad but the display is poor.", max_chars=300)
analysis = scorer.analyze_review(sentence)
if analysis["sentences"]:
    common.show_steps(analysis, "step")
else:
    st.info("Please write a sentence.")

st.header("What it does not understand")
with common.card("limits"):
    st.markdown("- **Sarcasm:** \"Great, it broke after one day.\"\n"
                "- **Spelling mistakes:** \"cammera\" is not in the tree.\n"
                "- **\"Too loud\":** \"loud\" is good for sound, so the complaint is counted as praise.\n"
                "- **Two phones in one sentence:** the bad battery of an old phone can be counted for the new one.")
