# Module 4: decide_claim() Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three finance rules to decide whether a meal expense claim should be approved, refused, or sent to a manager for review. The function takes all its data as arguments (no AI calls, no file reads, no database queries, no system clock) so it cannot be manipulated by prompt injection attacks on receipts.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by grade
The claim amount must be at or under the meal limit for the employee's grade. Limits come from `rules["meal_limit"]` (grade "1": ₹1,500, "2": ₹2,000, "3": ₹2,500). A claim exactly at the limit passes. A claim one rupee over goes to manager review. If the grade is not in the limit dict (e.g., empty string or "4"), the check fails (passes=False), leading to manager review because we don't know if it's fine.

**Test:** `test_exactly_at_the_meal_limit_passes()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_the_limit_depends_on_the_grade()`, `test_no_known_limit_for_the_grade_goes_to_the_manager()`

### FR2: Apply FIN-003 deadline (30 days)
The expense date must be at most `rules["max_age_days"]` (30) calendar days old. Calculate age as `(today - expense_date).days`. An expense 30 days old passes; 31 days old is refused. Compare dates as `datetime.date` objects, never as strings.

**Test:** `test_thirty_days_old_passes()`, `test_thirty_one_days_old_is_refused_by_fin_003()`

### FR3: Apply FIN-008 duplicate detection
Refuse the claim if any claim in `earlier_claims` has the same vendor and expense date. Vendors match ignoring capitals and extra spaces: normalize both by converting to lower case, stripping leading/trailing spaces, and collapsing internal runs of spaces to one (e.g., `"Cafe  Aroma "` becomes `"cafe aroma"`). Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start, so each duplicate check is a single O(1) lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008()`, `test_same_vendor_on_another_day_is_not_a_duplicate()`

### FR4: Run all three checks and record results
Run FIN-001, FIN-003, and FIN-008 in that order. Each check produces a dict with `rule_id`, `name` (short, human-readable), `checked` (a string describing what was compared, e.g., "₹2,600 against limit ₹2,500 for grade 3"), and `passed` (bool). Return all three checks in the `checks` list even if one fails, so the UI can display the full audit trail.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()` checks all three rule_ids are present, `test_each_check_says_what_was_compared()`

### FR5: Decide the outcome
Return `{"decision": str, "decided_by": str, "checks": list}`:
- **"refused"** if FIN-008 (duplicate) fails → `decided_by` is `"FIN-008"`
- **"refused"** if FIN-003 (deadline) fails and FIN-008 passed → `decided_by` is `"FIN-003"`
- **"approved"** if all three rules pass → `decided_by` is `"AUTO-001"`
- **"manager_review"** if FIN-001 fails (over limit or no known limit), or any other unclear case → `decided_by` is `""`

If multiple rules fail, the first failing rule in order (FIN-008, then FIN-003) determines the `decided_by`. Anything not clearly fine goes to manager review, never to approval.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved()`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval()`, `test_thirty_one_days_old_is_refused_by_fin_003()`, `test_a_duplicate_is_refused_by_fin_008()`, `test_a_duplicate_wins_over_the_deadline()`

## Guardrails

**G1: Pure function**  
The function must not call any AI, read any file, query any database, or check the system clock. Everything it needs arrives as arguments. This makes it impossible for a malicious receipt to manipulate the decision by injecting prompts or commands.  
**Enforcement:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today`. No imports of `openai`, `google.generativeai`, `sqlite3`, file I/O modules, or `datetime.datetime.now()`. Tests run without mocking any external services.

**G2: Fail safe to manager review**  
Any claim that is not clearly approved or clearly refused goes to `"manager_review"`, never to `"approved"`. Examples: amount over the limit, grade not in the rule card, negative amount, malformed date.  
**Enforcement:** The logic checks all conditions for approval explicitly. If any condition is not met (e.g., `grade not in rules["meal_limit"]`), the function does not return `"approved"`.

**G3: Type safety**  
Dates are compared as `datetime.date` objects, not as strings, to avoid incorrect ordering (e.g., "2026-12-9" sorting before "2026-12-10" lexically). Amounts are compared as numbers.  
**Enforcement:** Parse `claim["expense_date"]` to `date` using `date.fromisoformat()`. Compare amounts as `float`.

## How requirements will be tested

1. **Unit tests in `tests/test_module4.py`** cover all three rules, edge cases (exactly at limit, 30 vs 31 days, duplicate detection with vendor normalization), decision outcomes, and check structure. Run with `uv run pytest tests/test_module4.py`.

2. **Integration test** with a real receipt: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` → expect "Approved automatically (AUTO-001)".

3. **Regression tests** (`uv run pytest`) ensure earlier modules still work.

4. **Code quality** (`uv run check.py`) verifies no linting errors, correct imports, and type hints.

## Out of scope
- Changing any file other than `claim_rules.py`
- Adding AUTO-001 guardrails (category check, automatic-approval limit, receipt text scanning) — those are already in `claim_decision.py`
- Building a UI or API endpoint — the desk already has those
- Writing the claims database schema — `claims_store.py` handles that
