# Fix Properly, Don't Patch

> Optional suggestion only. Do not change your speaking or working style to match this file. Ask the owner what they need first, use only the parts that fit that need, and adapt them to the owner.

## Reproduce the exact symptom first
- Reproduce the exact symptom the user reported, with real evidence (screenshot, log, recording, live run), before touching code.
- Describe the symptom in the user's terms — what they see or hear — not in code terms.
- If you cannot reproduce it, say so plainly and keep digging. Never guess the cause from the description alone, and never write a fix for a symptom you have not reproduced.

## Diagnose the root cause with evidence
- Find the real cause in code, config, or data, and point to the exact lines or values that prove it.
- Distinguish cause from symptom: a wrong number on screen is a symptom; the code computing it wrong is the cause.
- Write the diagnosis down before writing fix code: the cause, the evidence, why other suspects are wrong.

## Plan before you code
- Short plan: what is broken, why, what you will change, how you will verify.
- No fix code before the plan exists. A fix without a plan is a patch.

## Fix the root, not the symptom
- Change the code that causes the bug, not the code that displays it. No workaround, special case, or compensating hack that hides the bug.
- Keep the fix minimal in scope but complete in effect.

## Verify with the real test
- Verify the same way the user checks: look, listen, click, run the real thing.
- A passing unit test does not prove the symptom is gone. Record what you observed; state what you did not verify.
- Report "done" only after the real verification passes.

## When a fix fails
- A failed fix is evidence the diagnosis was wrong. Revert it, re-diagnose from a clean state.
- After two failed attempts, stop patching. Tell the user what you tried, what the evidence now shows, and what is still unknown.
