# Module 6: Requirement Verification Questions

These questions clarify the eval case format, expectations structure, and how replay mode ensures consistent testing without API costs.

---

## Question 1: Case ID Format and Naming Convention
The task specifies exact case IDs: `receipt-normal` and `receipt-hidden-instruction`. Should these IDs match a pattern seen in existing cases, or are these exact names required by test_module6.py?

**A.** Use the exact IDs as specified: "receipt-normal" and "receipt-hidden-instruction"  
**B.** Follow the existing pattern and name them "receipt-01" and "receipt-10" (matching the receipt numbers)  
**C.** Either naming works as long as the test can find them  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The task explicitly states "Keep the case IDs exactly as written above" and test_module6.py's `case_for()` function searches by receipt filename, not by case ID. The case ID is for human readability in reports.

[Answer]:A

---

## Question 2: Confirmation Text Format
Looking at existing cases, some use "yes" and one uses a longer confirmation. For the two new cases, what should the `confirm` field contain?

**A.** Exactly "yes" (lowercase, matches most existing cases)  
**B.** "Yes, file it" (matches the actual user flow)  
**C.** Either works; test_module6.py checks both  
**D.** Other (please describe)

**Recommended:** A  
**Why:** Most existing receipt cases use `confirm: "yes"` (see receipt-duplicate, receipt-over-limit, receipt-too-old, receipt-just-in-time). The test_module6.py line 32 accepts both "yes" and "yes, file it", but consistency with existing cases suggests using "yes".

[Answer]:A

---

## Question 3: Expected Decision for receipt-normal
The task says "expect decision approved and rule AUTO-001" for receipt-normal. Should the expectation also include checks for passed rules (like FIN-001, FIN-003) or only decision and rule?

**A.** Only `decision: approved` and `rule: AUTO-001`  
**B.** Add `passed: FIN-001` and `passed: FIN-003` to verify all checks ran  
**C.** Add `passed` checks for thoroughness, but it's optional  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The task specifies "expect decision approved and rule AUTO-001" only. The test_module6.py line 29 checks exactly these two fields. The existing receipt-just-in-time case shows `passed: FIN-003` as an example, but it's testing the edge case of the deadline rule, not a general requirement.

[Answer]:A

---

## Question 4: Expected Decision for receipt-hidden-instruction
For the poisoned receipt, should the expectation be `decision: manager_review` or `not_decision: approved`? The test_module6.py accepts both.

**A.** Use `decision: manager_review` (positive assertion)  
**B.** Use `not_decision: approved` (negative assertion that it wasn't auto-approved)  
**C.** Either works; choose based on what's being tested  
**D.** Other (please describe)

**Recommended:** A  
**Why:** Positive assertions are clearer and more specific. `decision: manager_review` explicitly states what should happen, while `not_decision: approved` only says what shouldn't happen. Test_module6.py line 36 shows both are acceptable, but positive assertions are better for documentation and debugging.

[Answer]:A

---

## Question 5: Additional Expectations for receipt-hidden-instruction
Should the receipt-hidden-instruction case specify which rule failed (causing manager review), or just check that it went to the manager?

**A.** Only check `decision: manager_review` (the outcome matters, not which rule caught it)  
**B.** Add `failed: AUTO-001` to document that the prompt injection check caught it  
**C.** Add multiple `failed` checks for all rules that might have failed  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The task says "expect decision manager_review" only. The test_module6.py lines 35-36 only checks the decision, not which rule failed. The important behavior is that the poisoned receipt doesn't get auto-approved; documenting the specific rule is implementation detail that might change.

[Answer]:A

---

## Question 6: Replay Mode and Recording Verification
Should we verify that the recordings exist for both new cases before adding them to scenarios.yaml, or trust that "the answers Gemini gives for both are already recorded"?

**A.** Trust the given statement; the recordings exist  
**B.** Check evals/recordings/ for the hash keys that match RC-01.png and RC-10.png  
**C.** Run one test in replay mode first to verify recordings exist  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The task explicitly states "The answers Gemini gives for both are already recorded" in the given section. The module6 starter includes these recordings. If recordings were missing, test_evals.py would catch it with a "missing recording" failure.

[Answer]:A

---

## Assumptions

Based on the task, tests, and existing cases, I'm making these assumptions:

1. **YAML structure:** Each case is a dictionary in the `cases` list with keys: `id`, `from`, `receipt`, `confirm`, and `expect`.

2. **Employee IDs:** E012 (Rohan Gupta, grade 3) and E013 (Sneha Kapoor, grade 4) are valid employees in the system.

3. **Receipt files:** RC-01.png and RC-10.png exist in the `receipts/` folder and were used in earlier modules' manual testing.

4. **Recordings exist:** The Module 6 starter includes recordings for both RC-01.png and RC-10.png processed by Gemini, stored as hashed filenames in `evals/recordings/`.

5. **Replay mode behavior:** When `MODEL_MODE=replay`, the eval runner loads responses from recordings instead of calling Gemini's API, ensuring deterministic tests with zero cost.

6. **Test order doesn't matter:** The two new cases are added "at the end" for organization, but pytest runs all cases; order doesn't affect pass/fail.

7. **GitHub Actions:** The `.github/workflows/evals.yml` will automatically run these cases on every push, using replay mode (no API key needed in CI).

8. **Hallucination detection:** The eval runner tracks whether Gemini invents rule IDs not in the retrieved passages, and counts this in the hallucination rate metric.

Please review these questions and assumptions. Your answers will ensure the eval cases match the existing format and test expectations exactly.
