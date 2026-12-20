# Module 4: Execution Plan

## Files to change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises `NotImplementedError`)  
**Why:** This is the only deliverable for Module 4

**Changes:**
- Add a helper function `_normalize_vendor(vendor: str) -> str` to handle vendor normalization (lower case, strip, collapse spaces)
- Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for O(1) duplicate lookup
- Parse `claim["expense_date"]` from string to `datetime.date` for date arithmetic
- Check FIN-001: compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]` if grade exists
- Check FIN-003: calculate `(today - expense_date).days` and compare against `rules["max_age_days"]`
- Check FIN-008: look up `(normalized_vendor, expense_date)` in the duplicate set
- Build three check dicts with rule_id, name, checked (descriptive string), and passed (bool)
- Determine decision and decided_by based on which checks passed/failed
- Return `{"decision": str, "decided_by": str, "checks": list[dict]}`

## Tests to run

### Unit tests
`uv run pytest tests/test_module4.py` — the locked tests for this module (12 tests)

### Regression tests
`uv run pytest` — all tests including earlier modules (must all pass)

### Integration test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` — uploads receipt, AI reads it
2. `uv run ask.py "Yes, file it" --as E012` — files the claim, should show "Approved automatically (AUTO-001)"

### Code quality
`uv run check.py` — linting, type hints, imports

## What we will NOT do

- Change any file other than `claim_rules.py` (the given files stay as-is)
- Modify `tests/test_module4.py` (it's locked)
- Add AUTO-001 guardrails inside `decide_claim()` (those are in `claim_decision.py` wrapper)
- Build UI or API changes (the desk already has those)
- Change database schema (handled by `claims_store.py`)

## Implementation approach

The function is pure Python with no external dependencies beyond `datetime.date`. We'll use:
- A helper function for vendor normalization to keep the main logic clean
- Set for duplicate detection (efficient O(1) lookup)
- Explicit checks for each rule with clear pass/fail logic
- Conservative decision logic: anything unclear → manager_review
