# Module 5: Requirements — Signed Approval Links and First Click Wins

## Goal
Implement four security-critical functions in `links.py` that prevent approval link forgery and ensure manager decisions are recorded exactly once, even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
**Function:** `sign(payload: str, key: bytes) -> str`

The function computes an HMAC-SHA256 signature over the payload string using the secret key and returns it as 64 lowercase hexadecimal characters.

- **Input:** A payload string (e.g., "EXP-0035.approve.1800172800") and a 32-byte secret key
- **Output:** 64-character hex string (e.g., "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c")
- **Behavior:** Encode payload as UTF-8, compute HMAC-SHA256 with the key, return as lowercase hex

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches expected output, differs for different inputs/keys, and contains only hex characters.

---

### FR2: Token Creation with Signature
**Function:** `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`

The function builds a token in the format `claim_id.decision.expires_at.signature` where the signature authenticates the first three parts.

- **Input:** claim_id (e.g., "EXP-0035"), decision ("approve" or "reject"), expiry timestamp (Unix seconds), secret key
- **Output:** Complete token string with four dot-separated parts
- **Behavior:** Join first three parts with dots, sign that payload, append signature as fourth part

**Test:** `test_a_good_link_works()` verifies the token has the correct structure (4 parts, starts with claim_id, correct decision).

---

### FR3: Token Validation with Security Checks
**Function:** `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`

The function validates a token's structure, signature, and expiry, returning the outcome and parsed fields.

- **Input:** Token string, secret key, current timestamp (Unix seconds)
- **Output:** Tuple of (outcome, claim_id, decision) where outcome is "ok", "invalid", or "expired"
- **Behavior:**
  1. Parse token into 4 parts separated by dots
  2. Validate structure: claim_id matches pattern "EXP-" + digits, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars
  3. Rebuild payload from first 3 parts and compute HMAC with key
  4. Compare computed signature to received signature using `hmac.compare_digest()` (timing-safe)
  5. If signature invalid: return ("invalid", "", "")
  6. If expiry <= now (token expired at or after expiry time): return ("expired", claim_id, decision)
  7. Otherwise: return ("ok", claim_id, decision)

**Tests:**
- `test_a_good_link_works()`: Valid token returns ("ok", claim_id, decision)
- `test_a_changed_letter_is_refused()`: Any character change returns ("invalid", "", "")
- `test_a_link_signed_with_another_key_is_refused()`: Wrong key returns ("invalid", "", "")
- `test_a_badly_formed_token_is_refused()`: Malformed tokens return ("invalid", "", "")
- `test_an_expired_link_is_refused()`: Expired tokens return ("expired", claim_id, decision)

---

### FR4: Atomic "First Click Wins" Decision Recording
**Function:** `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`

The function records a manager decision only if the claim is still waiting, using one atomic UPDATE to prevent race conditions.

- **Input:** Database connection (in active transaction), claim_id, new_status ("approved" or "rejected")
- **Output:** True if this was the first click (decision recorded), False if decision already exists
- **Behavior:**
  - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Check row count: 1 means first click (return True), 0 means already decided (return False)
  - Do NOT commit (caller manages transaction)

**Tests:**
- `test_the_first_click_records_the_decision()`: First call returns True and updates the database
- `test_a_second_click_changes_nothing()`: Second call returns False, no database change
- `test_a_claim_that_is_not_waiting_is_never_changed()`: Claims not in "manager_review" status return False

---

## Security Guardrails

### SG1: Timing-Safe Signature Comparison
**Requirement:** Compare HMAC signatures using `hmac.compare_digest()`, never `==`.

**Why:** The `==` operator stops at the first character difference, taking variable time. An attacker measuring response times can guess the signature character by character. `hmac.compare_digest()` takes constant time regardless of where strings differ.

**Enforcement:** `check_token()` uses `hmac.compare_digest()` for signature comparison. Structure and decision checks can use ordinary comparisons since they don't reveal key material.

**Test:** Code review in checklist verifies `hmac.compare_digest` is used.

---

### SG2: Race-Free "First Click Wins"
**Requirement:** Use one guarded UPDATE with `status = 'manager_review'` in the WHERE clause; never read-then-write.

**Why:** Two simultaneous clicks could both read status as "manager_review" and both execute updates. The WHERE clause ensures only one UPDATE finds a matching row. The database's atomicity guarantees that row count = 1 for exactly one click.

**Enforcement:** `record_decision()` executes: `UPDATE ... WHERE claim_id = ? AND status = 'manager_review'` and returns whether `cursor.rowcount == 1`.

**Test:** `test_a_second_click_changes_nothing()` verifies the second call returns False and doesn't change the database.

---

### SG3: Transaction Discipline
**Requirement:** `record_decision()` does not commit; `approvals.py` manages transactions.

**Why:** The caller wraps `record_decision()` with other operations (updating `approval_requests` table) in one transaction. Committing inside `record_decision()` would break atomicity.

**Enforcement:** `record_decision()` executes UPDATE but never calls `conn.commit()`.

**Test:** `approvals.py` calls `record_decision()` inside `BEGIN IMMEDIATE ... COMMIT` block.

---

### SG4: Token Expiry Boundary
**Requirement:** A token is expired when `now >= expiry` (expired at or after expiry time).

**Why:** Consistent boundary semantics prevent edge cases. Test explicitly checks that a token expiring at NOW is expired when checked at NOW.

**Enforcement:** `check_token()` returns "expired" when `now >= expiry`.

**Test:** `test_an_expired_link_is_refused()` verifies `check_token(make_token(..., NOW, ...), ..., NOW)[0] == "expired"`.

---

## Success Criteria

1. **Module 5 tests pass:** `uv run pytest tests/test_module5.py` shows all tests passed
2. **No regression:** `uv run pytest` passes all earlier module tests
3. **Terminal workflow works:** `uv run approvals.py list` shows approval links, `uv run approvals.py decide "<link>"` records decision once
4. **Code quality:** `uv run check.py` passes all checks
5. **Only links.py changed:** No modifications to given files or locked tests

---

## Out of Scope
- Generating or storing the secret key (handled by `approvals.py`)
- Link expiry policy (48 hours, configured in `approvals.py`)
- Web UI for manager inbox (`approval_pages.py` already implements this)
- Logging decisions (handled by `approvals.py`)
