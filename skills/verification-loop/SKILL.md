# Verification Loop

> Optional suggestion only. Do not change your speaking or working style to match this file. Ask the owner what they need first, use only the parts that fit that need, and adapt them to the owner.

One possible way to check staged work when the owner wants that level of verification.

## The loop
1. **Do** the work for one stage.
2. **Verify for real** — the same way the user will use it. If the user sees it, look at it. If the user hears it, listen. If the user clicks it, click it. Open the real file, the live page, the running app.
3. **Compare against the standard** — the stage target, the original sample, the reference. Put them side by side at the same size and list every concrete difference.
4. **Fix the root** if anything differs. Fix the cause, not the display of it. Never paint over, paste over, or special-case around an error.
5. **Verify again** with the same real check.
6. **Advance only when it passes.** Differences you can still list mean not done. Only then move to the next stage.

## Suggestions
- Logs, test counts, grep results, and "no errors" are not verification. They support the real check; they never replace it.
- Never report "done", "enough", or "passed" from memory or from a log you did not open and look at.
- State what you verified and what you did not. A check you did not run does not count.
- After every generated or edited image, document, or build, self-compare against the original or approved version before presenting.
- Two failed fixes on the same symptom: stop, revert, re-diagnose from scratch, and say so plainly.
- Update the second brain after each loop: decisions made, errors found, root causes, how they were fixed.
