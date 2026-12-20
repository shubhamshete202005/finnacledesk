# Module 5: Requirement Verification Questions

These questions clarify the security model, concurrency assumptions, and edge cases for the signed approval links and "first click wins" logic.

---

## Question 1: Token Expiry Boundary Semantics
When we check if a token is expired, should a token whose expiry timestamp equals the current time be considered expired or still valid?

**A.** Expired (now >= expiry means expired)  
**B.** Still valid (now > expiry means expired)  
**C.** Either is acceptable as long as it's consistent  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The test `test_an_expired_link_is_refused()` explicitly checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which means a token that expires at NOW is expired when checked at NOW. This is the "at or after" boundary: `now >= expiry`.

[Answer]:A

---

## Question 2: Invalid Token Response on Parse Failure
If a token has the right number of parts (4 parts separated by dots) but the signature is correctly formed hex yet doesn't match the HMAC we compute, what should we return?

**A.** ("invalid", "", "") — same as a malformed token  
**B.** ("invalid", claim_id, decision) — parse succeeded, signature failed  
**C.** Raise an exception to signal tampering  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The test `test_a_changed_letter_is_refused()` expects `("invalid", "", "")` for all tampering cases, including changes to any part of the token. The docstring says "For 'invalid', return '' for claim_id and decision." This treats all invalid tokens uniformly, whether the problem is structure or signature.

[Answer]:A

---

## Question 3: Signature Comparison Timing Safety
The requirement says to use `hmac.compare_digest()` instead of `==` to prevent timing attacks. Should we also use timing-safe comparison when checking the token's structure (number of parts, hexadecimal format, claim ID pattern)?

**A.** No, only the signature comparison needs timing safety  
**B.** Yes, all string comparisons in security contexts should be timing-safe  
**C.** Use timing-safe comparison for the decision field too (approve vs reject)  
**D.** Other (please describe)

**Recommended:** A  
**Why:** Timing-safe comparison is needed when comparing secrets (the HMAC signature derived from the secret key). The structure checks (number of dots, hex format, claim ID pattern) don't reveal information about the secret key, so ordinary string operations are sufficient. The decision field is public information, not secret.

[Answer]:A

---

## Question 4: Race Condition Between Expiry Check and Database Write
If two clicks arrive simultaneously and both pass the token validation (not expired), but between validation and the database UPDATE one of them takes long enough that the token technically expires, should we:

**A.** Proceed with the database write — validation happened at a valid moment  
**B.** Re-check expiry just before the UPDATE  
**C.** This cannot happen because `approvals.py` manages transactions  
**D.** Other (please describe)

**Recommended:** A  
**Why:** `check_token()` and `record_decision()` are separate calls. `approvals.py` calls `check_token()` to validate, then calls `record_decision()` inside a transaction. The expiry check is a business rule applied at validation time; `record_decision()` trusts that the caller has already validated. The "first click wins" protection is the guarded UPDATE that checks `status = 'manager_review'`, not expiry.

[Answer]:A

---

## Question 5: Claim ID Pattern Validation Strictness
The token format requires claim IDs that look like "EXP-0035". Should `check_token()` validate that the claim_id matches this pattern, or accept any non-empty string as the claim_id part?

**A.** Validate the pattern: uppercase "EXP-" followed by digits  
**B.** Accept any claim_id that doesn't contain a dot (to avoid ambiguity with token structure)  
**C.** Accept any non-empty string; the caller will validate against the database  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The docstring says "wrong form: claim IDs look like EXP-0035" is invalid. The test `test_a_badly_formed_token_is_refused()` doesn't directly test this, but the docstring establishes the contract. Validating the pattern here prevents accepting tokens for malformed claim IDs that could never exist in the database.

[Answer]:A

---

## Question 6: Transaction Isolation and "First Click Wins"
The requirement says `record_decision()` should use one guarded UPDATE to implement "first click wins". Should this function assume that `approvals.py` has already started a transaction, or should it verify?

**A.** Assume a transaction is active; the docstring says "approvals.py runs this inside its own transaction"  
**B.** Verify by checking `conn.in_transaction` and raise an error if not in a transaction  
**C.** Start a savepoint to ensure atomicity regardless of the caller's transaction state  
**D.** Other (please describe)

**Recommended:** A  
**Why:** The docstring explicitly states "Don't commit: approvals.py runs this inside its own transaction." This is a contract between the caller and callee. The function's job is to execute the guarded UPDATE and return whether it succeeded; transaction management is the caller's responsibility. Checking or starting transactions would duplicate logic and violate separation of concerns.

[Answer]:A

---

## Assumptions
Based on the code and tests, I'm making these assumptions:

1. **Secret key format:** The key is arbitrary bytes, 32 bytes long (as shown in `approvals.py` where it generates `secrets.token_bytes(32)`), not a string.

2. **Token expiry timestamp:** The expiry is a Unix timestamp (seconds since 1970-01-01 00:00:00 UTC), represented as an integer or string of digits when part of the token.

3. **Decision values:** The only valid decision values are "approve" and "reject" (lowercase), as shown in `approvals.py` with `DECISIONS = {"approve": "approved", "reject": "rejected"}`.

4. **Database connection state:** `record_decision()` receives a connection that is already inside a transaction with appropriate isolation level (at least READ COMMITTED, likely SERIALIZABLE or IMMEDIATE as shown in `approvals.py` with `BEGIN IMMEDIATE`).

5. **Error handling:** If `record_decision()` fails to execute the UPDATE (e.g., database error), it should raise an exception rather than return False, since False means "not first click" not "operation failed".

6. **Signature encoding:** The HMAC signature is computed over the UTF-8 bytes of the payload string "claim_id.decision.expiry", then encoded as lowercase hexadecimal (64 characters).

Please review these questions and assumptions. Your answers will guide the requirements document and ensure the security model is correctly implemented.
