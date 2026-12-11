# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` that enable the manager to approve or reject claims through signed links. The signatures prevent forgery, and atomic database operations ensure only the first click counts, even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload: str, key: bytes) -> str` creates a cryptographic signature of the payload using the secret key.

**Behavior:**
- Encode the payload as UTF-8 bytes
- Compute HMAC-SHA256 with the provided key
- Return the signature as 64 lowercase hexadecimal characters

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the exact signature matches expected output, different inputs produce different signatures, and the output is 64 hex characters.

### FR2: Token Construction
`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` builds a token in the exact format: `claim_id.decision.expires_at.signature`

**Behavior:**
- Concatenate the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- Call `sign()` on this payload with the key
- Append the signature as the fourth part

**Test:** `test_a_good_link_works()` verifies the token starts with the correct prefix, has exactly 3 dots (4 parts), and passes validation.

### FR3: Token Validation
`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` validates a token and returns `(outcome, claim_id, decision)`.

**Outcomes:**
- `"ok"` - valid token, not expired
- `"invalid"` - wrong form, bad signature, or forged
- `"expired"` - valid signature but `now >= expires_at`

**Validation steps:**
1. Check form: empty/whitespace returns `("invalid", "", "")`
2. Parse: claim_id matches `EXP-\d+`, decision is "approve" or "reject", expires_at is digits, signature is 64 hex chars
3. Verify signature: recompute signature of first three parts and compare with `hmac.compare_digest()`, never `==`
4. Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
5. Return `("ok", claim_id, decision)`

**Tests:**
- `test_a_changed_letter_is_refused()` verifies any altered character returns invalid
- `test_a_link_signed_with_another_key_is_refused()` verifies wrong key returns invalid
- `test_a_badly_formed_token_is_refused()` verifies malformed tokens return invalid
- `test_an_expired_link_is_refused()` verifies expired tokens return expired with claim_id and decision

### FR4: Atomic Decision Recording
`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` records the manager's decision only if the claim is still waiting.

**Behavior:**
- Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Return `True` if `cursor.rowcount == 1` (this click was first)
- Return `False` if `cursor.rowcount == 0` (already decided or not waiting)
- Do not commit; the caller owns the transaction

**Tests:**
- `test_the_first_click_records_the_decision()` verifies the first click returns True and updates the row
- `test_a_second_click_changes_nothing()` verifies the second click returns False and leaves the row unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` verifies claims not in `manager_review` status are never changed

## Guardrails

### G1: Timing Attack Prevention
Signature comparison must use `hmac.compare_digest()`, not `==`. Direct comparison leaks information about how many bytes matched through timing, allowing attackers to forge signatures byte-by-byte.

**Enforcement:** `check_token()` uses `hmac.compare_digest()` when comparing the computed signature to the token's signature.

**Test:** Code review in the checklist confirms `compare_digest` is used, never `==`.

### G2: Race Condition Prevention
Two simultaneous clicks must not both succeed. The database UPDATE includes `status = 'manager_review'` in the WHERE clause, so only one UPDATE can match and change the row.

**Enforcement:** `record_decision()` uses a single guarded UPDATE statement, not a read-then-write sequence. The row count determines whether this click was first.

**Test:** `test_a_second_click_changes_nothing()` verifies the second decision is rejected even when both decisions are different.

### G3: Transaction Boundary Respect
`record_decision()` must not commit, allowing the caller (`approvals.py`) to manage the full transaction including both tables (claims and approval_requests).

**Enforcement:** `record_decision()` does not call `conn.commit()`. The function returns after the UPDATE; the caller decides whether to commit or rollback.

**Test:** Code review in the checklist confirms no commit call in `record_decision()`.

## Success Criteria

1. All 11 tests in `tests/test_module5.py` pass
2. All 54 tests in the full suite pass (43 from earlier modules + 11 new)
3. Terminal command `uv run approvals.py list` shows waiting claim RC-10 with Approve and Reject links
4. Terminal command `uv run approvals.py decide "<approve_link>"` prints "Decision recorded: approved"
5. Running the same decide command again prints "Decision already recorded"
6. `uv run check.py` passes all checks
