# Module 4: decide_claim() requirement questions

## Question 1: Date comparison boundary
When comparing the expense date to today for the 30-day deadline, should we use:
- **A) Age in complete days (recommended)** — an expense from 30 days ago (today minus exactly 30 days) passes; 31 days ago fails
- B) Calendar arithmetic only — compare date objects directly
- C) Age rounded down
- D) Other (please describe)

**Recommendation:** A, because the test `test_thirty_days_old_passes()` expects expense_date `2026-11-09` to pass when today is `2026-12-09`, which is exactly 30 days. This is complete-day arithmetic: `(today - expense_date).days <= 30`.

[Answer]:A

---

## Question 2: Vendor normalization details
The duplicate check compares vendors "ignoring capitals and extra spaces". Should we:
- **A) Lower case, strip leading/trailing spaces, collapse internal runs of spaces to one (recommended)**
- B) Lower case and strip only
- C) Case-insensitive comparison with no space normalization
- D) Other (please describe)

**Recommendation:** A, because the test shows `"Cafe  Aroma "` (two spaces, trailing space) matching `"CAFE AROMA"`. This requires collapsing internal spaces and trimming. The claims_store already has a `normalise_vendor()` function that does exactly this, which we can use as the pattern.

[Answer]:A

---

## Question 3: Check structure details
Each check must record `rule_id`, `name`, `checked`, and `passed`. What should we put in the `checked` field?
- **A) A human-readable string describing what was compared (recommended)** — e.g., "₹2,600 against limit ₹2,500 for grade 3"
- B) The raw values as a dict
- C) A short label only
- D) Other (please describe)

**Recommendation:** A, because `test_each_check_says_what_was_compared()` expects `check["checked"]` to be a truthy string, and the wrapper function in `claim_decision.py` builds similar strings like `"category read from the receipt: meal"`.

[Answer]:A

---

## Question 4: Multiple failing rules
If a claim fails more than one rule (e.g., both duplicate and over deadline), which `decided_by` do we return?
- **A) The first failing rule in order: FIN-008 duplicate beats FIN-003 deadline (recommended)**
- B) The last failing rule
- C) A combined code
- D) Other (please describe)

**Recommendation:** A, because the test `test_a_duplicate_wins_over_the_deadline()` expects `decided_by` to be `"FIN-008"` when both duplicate and deadline fail. The docstring says "in this order", which suggests checking stops at the first refusal cause.

[Answer]:A

---

## Question 5: Grade not in rule card
When the employee's grade is not in the meal_limit dict (e.g., grade is `"4"` or `""`), should FIN-001:
- **A) Pass=False, leading to manager_review (recommended)**
- B) Skip the check entirely
- C) Refuse the claim
- D) Other (please describe)

**Recommendation:** A, because `test_no_known_limit_for_the_grade_goes_to_the_manager()` expects `manager_review` when grade is `""`. The docstring says "anything not clearly fine goes to manager_review", and no known limit is not clearly fine.

[Answer]:A

---

## Question 6: Check names
What level of detail should the `name` field in each check have?
- **A) Short, human-readable description of the rule (recommended)** — e.g., "Meal limit for grade", "Within 30-day deadline", "Not a duplicate"
- B) Just the rule ID
- C) Full sentence explaining the rule
- D) Other (please describe)

**Recommendation:** A, because `claim_decision.py` uses names like `"A meal receipt"` and `"Total within the automatic-approval limit"`. Keep it short and readable for display in the UI.

[Answer]:A

---

## Assumptions

1. **Date objects throughout:** The function signature shows `today: date`, and `claim["expense_date"]` arrives as a string `"YYYY-MM-DD"` which we parse to `datetime.date` for comparison.

2. **Duplicate set built once:** We build the set of normalized (vendor, date) pairs from `earlier_claims` at the start of the function, then check the current claim's normalized vendor and date against it. This makes each duplicate check O(1).

3. **All three checks run:** Even if FIN-001 fails, we still run FIN-003 and FIN-008 so the `checks` list is complete for the UI to display. Only the `decision` and `decided_by` reflect which rule determined the outcome.

4. **Return structure matches docstring:** The function returns exactly `{"decision": str, "decided_by": str, "checks": list[dict]}` where each check is `{"rule_id": str, "name": str, "checked": str, "passed": bool}`.
