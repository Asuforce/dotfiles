---
name: design-score-loop
description: Score a design on the Awwwards rubric. Iterate only when the user requests improvements or a passing score.
---

# Design score loop

For scoring alone, perform steps 1–3 once and report without editing. For refinement, apply the stop conditions before each edit so the last score always describes the delivered page.

## Sheet

Design 40%, usability 30%, creativity 20%, content 10%. Each category scores out of 10. Grade like a strict real judge: a 10 is rare, and a score is not raised for effort.

Content is fixed by the user's facts. Score it, but do not edit copy to lift it, since an open content axis makes the agent pad copy and add decoration.

## Round

1. Use the supplied screenshot for a static review or capture the running page at its shipping size. Without visual evidence, report the gap and stop. Iteration requires an editable page and a fresh capture after each change.
2. Score while looking at the screenshot, never from the code alone. Print the four scores and the weighted total.
3. Name what holds back the lowest category, in one concrete visual observation.
4. Fix that cause and nothing else. When `impeccable` is installed, use the matching command (`layout`, `typeset`, `colorize`, `distill`, `animate`) instead of editing by hand.
5. Start the next round from step 1.

## Stop

- Stop when every category meets the requested threshold (default 7.5). If the weakest category is fixed content, report that constraint and stop.
- Stop after 5 rounds even if one is below, and report the lowest category with its cause. Ask whether to continue.
- Stop and ask once if two rounds in a row leave the lowest category unchanged.

## Report

One line per round: scores, the lowest category, the fix. End with the final scores and what is still weakest.
