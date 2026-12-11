# Module 5 Requirements - Verification Questions

## Question 1: Token expiry boundary condition
When checking if a token is expired, should a token be rejected when `now` equals `expires_at`, or only when `now` is strictly greater than `expires_at`?

**Options:**
- A. Expired when `now >= expires_at` (at or after expiry time is expired) ✓ **Recommended**
- B. Expired only when `now > expires_at` (must be strictly after)
- C. Other (please describe)

**Why A:** The test `test_an_expired_link_is_refused()` checks both `NOW - 1` and `NOW` as expired cases, confirming that a token expires at the exact moment, not after. This is the standard interpretation: "valid until" means the boundary itself is invalid.

[Answer]: A 

---

## Question 2: Token validation regex strictness
The token pattern is `claim_id.decision.expiry.signature`. Should `check_token()` validate that claim_id matches the pattern `EXP-\d+` exactly, or accept any non-empty string before the first dot?

**Options:**
- A. Validate that claim_id matches `EXP-\d+` pattern exactly ✓ **Recommended**
- B. Accept any non-empty string as claim_id
- C. Other (please describe)

**Why A:** The docstring says "claim IDs look like EXP-0035" and the test `test_a_badly_formed_token_is_refused()` includes malformed examples. The given `TOKEN_PATTERN` in `approvals.py` explicitly captures `(EXP-\d+)`, showing this is the expected form.

[Answer]: A

---

## Question 3: Empty or whitespace token handling
Should `check_token()` handle empty strings, None, or whitespace-only tokens by returning `("invalid", "", "")` immediately?

**Options:**
- A. Yes, treat empty/None/whitespace as invalid immediately ✓ **Recommended**
- B. Let them fail when parsing the token structure
- C. Other (please describe)

**Why A:** The test includes `""` as a badly formed token that returns `("invalid", "", "")`. Early validation is clearer and safer than relying on exceptions during parsing.

[Answer]: A

---

## Question 4: Signature comparison timing safety
The rules require `hmac.compare_digest()` for signature comparison. Should this apply only to the final signature check, or to all string comparisons in `check_token()`?

**Options:**
- A. Only the HMAC signature must use `compare_digest()` ✓ **Recommended**
- B. All token field comparisons should use timing-safe comparison
- C. Other (please describe)

**Why A:** Timing attacks work by measuring how long a comparison takes to reveal which bytes matched. This matters for the secret signature, but not for public fields like claim_id or decision. The rule explicitly says "compare signatures with hmac.compare_digest", not "compare all fields".

[Answer]: A

---

## Question 5: Database atomicity in record_decision
The WHERE clause must include `status = 'manager_review'`. Should `record_decision()` also check that the claim_id exists, or rely on the row count being 0 if it doesn't?

**Options:**
- A. Rely on row count = 0 if claim doesn't exist or isn't waiting ✓ **Recommended**
- B. First check if claim exists, then do the guarded UPDATE
- C. Other (please describe)

**Why A:** The rule says "one guarded UPDATE" with no separate read. The test `test_a_claim_that_is_not_waiting_is_never_changed()` shows a claim with status 'refused' returns False and doesn't change. If the claim doesn't exist, the UPDATE finds nothing and returns False, which is correct behavior. No separate read is needed.

[Answer]: A

---

## Assumptions

1. **HMAC encoding:** The payload for HMAC will be encoded as UTF-8 bytes before hashing, as stated in the `sign()` docstring.

2. **Signature format:** The signature will be lowercase hexadecimal (64 characters), matching the test expectation and the `TOKEN_PATTERN` in `approvals.py`.

3. **Decision values:** Only "approve" and "reject" are valid decision values, as shown in the `DECISIONS` dict in `approvals.py` and enforced by `TOKEN_PATTERN`.

4. **Status transitions:** `record_decision()` sets the new status unconditionally in the UPDATE and sets `decided_by` to 'manager'. The WHERE clause handles the guard condition.

5. **No validation beyond the contract:** `check_token()` validates form, signature, and expiry only. The calling code in `approvals.py` handles checking that the expiry matches what was stored in the database.
