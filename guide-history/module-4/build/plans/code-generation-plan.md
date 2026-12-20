# Module 4: Code Generation Plan

## Steps

### Step 1: Add helper function for vendor normalization
- [x] Write `_normalize_vendor(vendor: str) -> str` function at the top of `claim_rules.py` (before `decide_claim`)
- [x] Implementation: `re.sub(r"\s+", " ", (vendor or "").strip()).lower()`
- [x] Import `re` at the top of the file

### Step 2: Parse and prepare data inside decide_claim
- [x] Parse `claim["expense_date"]` from string to `date` using `date.fromisoformat()`
- [x] Extract grade, amount, vendor from claim dict
- [x] Build duplicate set: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`

### Step 3: Implement FIN-001 meal limit check
- [x] Get limit from `rules["meal_limit"].get(grade)` (None if grade not found)
- [x] Compare `amount <= limit` if limit exists
- [x] Build check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<descriptive string>", "passed": <bool>}`

### Step 4: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare `age <= rules["max_age_days"]`
- [x] Build check dict: `{"rule_id": "FIN-003", "name": "Within deadline", "checked": "<descriptive string>", "passed": <bool>}`

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize current claim's vendor
- [x] Check if `(normalized_vendor, expense_date_str)` is in duplicate set
- [x] Build check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "<descriptive string>", "passed": <bool>}`

### Step 6: Determine decision and decided_by
- [x] If FIN-008 failed (is duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 failed (past deadline): `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if all three checks passed: `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Else (FIN-001 failed or unclear): `decision = "manager_review"`, `decided_by = ""`

### Step 7: Return result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}`

### Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and verify all 12 tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run check.py` and verify no linting errors
- [x] Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
