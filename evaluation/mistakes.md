### Two real mistakes

**Mistake 1 (review F31): "Volume is way too loud."**

- Expected: Sound = Negative. Our program says: Sound = Positive.
- Why: "loud" is +1 for Sound, and "too" makes an opinion stronger (x 1.5). The program does not know that "too loud" is a complaint.

**Mistake 2 (review F32): "... my old phone didn't hold a charge for half a day this can easily last over a day ..."**

- Expected: Battery = Positive. Our program says: Battery = Negative.
- Why: the bad battery belongs to the customer's old phone. The program cannot tell two phones apart.

### One improvement

If "too" stands directly before a word such as loud, big or bright, the score should become -1. This would correct Mistake 1. It is not built in yet, because we have already seen these 50 reviews. A fair test of the new rule needs new reviews.

### Was the test fair?

The expected answers were written before the rules were changed for the last time, and the final test was run on 50 reviews that were not used before. Two earlier rounds used other reviews:

| Round | Reviews | Baseline F1 | Our F1 |
|---|---:|---:|---:|
| 1 | 60 | 0.853 | 0.845 |
| 2 | 100 | 0.749 | 0.806 |
| Final | 50 | 0.674 | 0.787 |

In Round 1 our method was slightly worse than the baseline, so we improved the rules. 50 reviews is a small test, so the exact size of the improvement is not certain.
