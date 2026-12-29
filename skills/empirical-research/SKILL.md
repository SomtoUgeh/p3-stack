---
name: empirical-research
description: "Decide whether a new ask or idea belongs in this project: check it against the project's principles, goals, and skills, run the smallest test that could prove it wrong, then answer do, don't, or not yet. Use for /empirical-research."
disable-model-invocation: true
---

# Empirical research

Answer "should we do this?" with something you observed. Leaving things as they are is always one of the options.

## 1. Find what decides it

Restate the ask as a claim: this change makes this outcome better for these users. Then read:

- the project's principles and goals (`docs/PRINCIPLES.md` and `docs/GOALS.md`, or where the agent instruction file points). Accepted entries decide. Proposed ones only inform, and you say so.
- the project's own skills and past decisions. The ask may already be covered, tried, or reverted.

With no accepted entry that applies, judge by the outcome the ask states. Say that no agreed principle or goal covers it. Don't write one here. Point to `/design-principles` or `/project-goals`.

If the ask breaks an accepted principle, the answer is don't, unless the operator changes the principle. Name the principle, skip steps 2 and 3, and say in the reply that you ran nothing.

## 2. Say what would settle it

Before you run anything, write down the result that means do, the result that means don't, and a limit on time or cost. If every result leads to the same answer, skip the test and give the answer.

## 3. Run the smallest real test

Try to prove the claim wrong as cheaply as you can, in a scratch copy or a throwaway worktree.

- Run today's behavior and the change on the same inputs.
- Docs, posts, and other projects give you claims. Match them to the version in use, then test the part the decision rests on.
- Vet a performance number with the **benchmark-checklist** skill.
- A test that failed to run is no evidence for either side.

Then make one real attempt to overturn the result: the input most likely to break it, or the cheaper alternative. If you repair either side, rerun every input on both.

## 4. Answer

- **Do:** the "do" result happened and survived the attempt to overturn it.
- **Don't:** the "don't" result happened, or an accepted principle rules it out. If the problem behind the ask is real, name the cheaper fix in the same line.
- **Not yet:** the evidence can't settle it. Name the missing fact and the cheapest way to get it.

The answer doesn't authorize the build. Remove the scratch work. If the project keeps a folder or log of decision records, offer to add this one.

**Reply:** the answer first, the principle or goal it rests on and its status, the do and don't results you set beforehand, what you ran and saw with the command or source, what you tried in order to overturn it, and what you didn't check.
