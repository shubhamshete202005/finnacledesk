# Module 5: Code Generation Plan

## Checklist

### Step 1: Add imports to `links.py`
- [x] Import `hmac` module for HMAC signature computation
- [x] Import `hashlib` module for SHA-256 hash algorithm
- [x] Import `re` module for claim ID pattern validation

### Step 2: Implement `sign()` function
- [x] Remove `raise NotImplementedError()` line
- [x] Encode payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Convert to hex string: `.hexdigest()`
- [x] Return the 64-character lowercase hex string
- [x] Verify function signature matches docstring: `sign(payload: str, key: bytes) -> str`

### Step 3: Implement `make_token()` function
- [x] Remove `raise NotImplementedError()` line
- [x] Build payload by joining: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get signature
- [x] Build complete token: `f"{payload}.{signature}"`
- [x] Return the token string
- [x] Verify function signature matches docstring: `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

### Step 4: Implement `check_token()` function — Part A: Structure validation
- [x] Remove `raise NotImplementedError()` line
- [x] Split token on dots: `parts = token.split(".")`
- [x] Check exactly 4 parts: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Extract parts: `claim_id, decision, expiry_str, received_sig = parts`
- [x] Validate claim_id pattern: if not `re.match(r'^EXP-\d+$', claim_id)`, return `("invalid", "", "")`
- [x] Validate decision: if `decision not in ("approve", "reject")`, return `("invalid", "", "")`
- [x] Validate expiry is digits: if not `expiry_str.isdigit()`, return `("invalid", "", "")`
- [x] Validate signature is 64 hex chars: if `len(received_sig) != 64 or not all(c in '0123456789abcdef' for c in received_sig)`, return `("invalid", "", "")`

### Step 5: Implement `check_token()` function — Part B: Signature verification
- [x] Rebuild payload: `payload = f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using timing-safe function: `if not hmac.compare_digest(expected_sig, received_sig):`
- [x] If signatures don't match, return `("invalid", "", "")`

### Step 6: Implement `check_token()` function — Part C: Expiry check
- [x] Convert expiry string to integer: `expiry = int(expiry_str)`
- [x] Check if expired (at or after expiry time): `if now >= expiry:`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Verify function signature matches docstring: `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

### Step 7: Implement `record_decision()` function
- [x] Remove `raise NotImplementedError()` line
- [x] Execute guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get row count to determine if this was first click
- [x] Return True if rowcount is 1, False otherwise: `return cursor.rowcount == 1`
- [x] Do NOT call `conn.commit()` — caller manages transaction
- [x] Verify function signature matches docstring: `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

### Step 8: Run Module 5 tests
- [x] Run command: `uv run pytest tests/test_module5.py`
- [x] Verify all 9 tests pass
- [x] Capture and save the summary line showing passed count

### Step 9: Run all tests (regression check)
- [x] Run command: `uv run pytest`
- [x] Verify all tests from earlier modules still pass
- [x] Verify Module 5 tests are included
- [x] Capture and save the summary line

### Step 10: Run code quality check
- [x] Run command: `uv run check.py`
- [x] Verify all lines show PASS
- [x] Fix any issues if checks fail
- [x] Capture output showing all PASS results

### Step 11: Test terminal workflow
- [x] Run command: `uv run approvals.py list`
- [x] Verify at least one claim appears with Approve and Reject links
- [x] Copy one Approve link for next step
- [x] If no claims waiting, file RC-10 as instructed in success criteria

### Step 12: Test decision recording
- [x] Run command: `uv run approvals.py decide "<approve link>"`
- [x] Verify output: "Decision recorded: approved"
- [x] Run the same command again
- [x] Verify output: "Decision already recorded"
- [x] This confirms "first click wins" works end-to-end

### Step 13: Write test report
- [x] Create brief summary of test results
- [x] Quote actual output from each test command
- [x] Confirm all success criteria met
- [x] Note any observations or edge cases encountered

## Verification Points

After each function implementation:
- **Syntax check:** No red squiggles in editor
- **Type annotations:** Match the docstring signatures
- **Logic clarity:** Each function does one thing clearly

After all tests:
- **Module 5 tests:** 9/9 passed
- **All tests:** No regressions in earlier modules
- **Code quality:** All PASS from check.py
- **End-to-end:** Terminal workflow demonstrates actual manager decision flow
