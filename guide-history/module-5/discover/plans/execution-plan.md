# Module 5: Execution Plan

## Overview
Implement four functions in `links.py` to create and validate HMAC-SHA256 signed tokens, and atomically record manager decisions with "first click wins" logic.

## Files to Change

### 1. `links.py` (ONLY file to modify)
**Current state:** Four functions with `raise NotImplementedError()` placeholders

**Changes:**
- **`sign()`**: Import `hmac` and `hashlib`, compute HMAC-SHA256 over UTF-8 encoded payload, return as lowercase hex
- **`make_token()`**: Join claim_id, decision, and expires_at with dots; sign that string; return complete token
- **`check_token()`**: Parse token into 4 parts, validate structure (claim ID pattern, decision values, expiry digits, signature hex), compute signature, compare with `hmac.compare_digest()`, check expiry boundary, return appropriate tuple
- **`record_decision()`**: Execute guarded UPDATE with WHERE clause checking `status = 'manager_review'`, return True if rowcount is 1

**Lines of code:** Approximately 50-60 lines total (all functions are small and focused)

## Tests to Run

### Module 5 tests (new)
**Command:** `uv run pytest tests/test_module5.py`
**Purpose:** Verify all four functions meet their contracts
**Expected:** 9 tests pass

### Regression tests (existing)
**Command:** `uv run pytest`
**Purpose:** Ensure no breaking changes to earlier modules
**Expected:** All tests pass (Module 1-4 tests plus Module 5)

### Terminal workflow test (manual)
**Commands:**
1. `uv run approvals.py list` — verify claim with links appears
2. `uv run approvals.py decide "<approve link>"` — verify "Decision recorded: approved"
3. Run same command again — verify "Decision already recorded"

**Purpose:** End-to-end verification that the manager can use the links

### Code quality check
**Command:** `uv run check.py`
**Purpose:** Verify formatting, imports, and code standards
**Expected:** All checks pass

## Implementation Order

1. **`sign()` function** — Foundation for token creation and validation
   - Import `hmac` and `hashlib` at top of file
   - Encode payload as UTF-8
   - Use `hmac.new(key, payload_bytes, hashlib.sha256).hexdigest()`
   - Return lowercase hex string

2. **`make_token()` function** — Builds tokens using `sign()`
   - Join first three parameters with dots
   - Call `sign()` on that payload
   - Return payload + "." + signature

3. **`check_token()` function** — Most complex, validates everything
   - Parse token by splitting on "."
   - Validate structure: 4 parts, claim ID matches "EXP-\d+", decision in {"approve", "reject"}, expiry is digits, signature is 64 hex chars
   - Rebuild payload from first 3 parts
   - Compute expected signature with `sign()`
   - Compare using `hmac.compare_digest()` — if mismatch, return ("invalid", "", "")
   - Check expiry: if `now >= int(expiry)`, return ("expired", claim_id, decision)
   - Return ("ok", claim_id, decision)

4. **`record_decision()` function** — Atomic database update
   - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`
   - Get cursor rowcount
   - Return `cursor.rowcount == 1`
   - Do NOT commit

5. **Run all tests** — Verify implementation
   - Run `pytest tests/test_module5.py` to verify each function
   - Run `pytest` to verify no regressions
   - Run terminal commands to verify end-to-end flow
   - Run `check.py` to verify code quality

## What We Will NOT Do

- **Not changing given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged
- **Not creating new files:** No new modules, only filling in existing `links.py`
- **Not adding logging:** The functions are low-level utilities; `approvals.py` handles logging
- **Not handling the secret key:** `approvals.py` generates, stores, and loads the key
- **Not adding extra validation:** Only validate what the tests require; don't over-engineer
- **Not adding configuration:** Link expiry policy (48 hours) stays in `approvals.py`

## Risk Mitigation

**Risk:** Timing attack on signature comparison
**Mitigation:** Use `hmac.compare_digest()` as required by rules and checklist

**Risk:** Race condition on concurrent clicks
**Mitigation:** Single UPDATE with `status = 'manager_review'` in WHERE clause, atomic at database level

**Risk:** Token expiry edge case (exactly at expiry time)
**Mitigation:** Clear boundary: `now >= expiry` means expired (verified by test)

**Risk:** Breaking existing functionality
**Mitigation:** Run full test suite including earlier modules before declaring done
