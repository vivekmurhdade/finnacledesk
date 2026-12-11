# Module 5 Code Generation Plan

## Implementation Steps

### Step 1: Implement `sign()` function
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode the payload string as UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as a hexadecimal string using `.hexdigest()`
- [x] Verify output is 64 lowercase hex characters

**Why this order:** This is the foundation function that the others depend on. We need it working first to build and verify tokens.

### Step 2: Implement `make_token()` function
- [x] Concatenate the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`
- [x] Verify token format has exactly 3 dots (4 parts)

**Why this order:** Now that we can sign payloads, we can construct complete tokens. This function is simpler than validation, so we implement it before `check_token()`.

### Step 3: Implement `check_token()` - Structure and Parsing
- [x] Import `re` at the top of `links.py`
- [x] Handle empty/None/whitespace tokens: return `("invalid", "", "")`
- [x] Define the token regex pattern: `r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$'`
- [x] Use `re.match()` to parse the token
- [x] If no match, return `("invalid", "", "")`
- [x] Extract the four groups: claim_id, decision, expires_at_str, provided_signature

**Why this structure:** We validate the format first before doing any crypto operations. This fails fast on obviously bad input.

### Step 4: Implement `check_token()` - Signature Verification
- [x] Reconstruct the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute the expected signature: `expected = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(expected, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`

**Why timing-safe comparison:** `hmac.compare_digest()` takes constant time regardless of where the mismatch occurs, preventing timing attacks that could reveal the signature byte-by-byte.

### Step 5: Implement `check_token()` - Expiry Check
- [x] Convert `expires_at_str` to int: `expires_at = int(expires_at_str)`
- [x] Check if expired: `if now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If not expired, return `("ok", claim_id, decision)`

**Why check expiry last:** Only check expiry after we know the signature is valid. An attacker with an expired but valid token shouldn't learn anything from our response timing.

### Step 6: Implement `record_decision()` function
- [x] Execute the guarded UPDATE statement:
  ```python
  cursor = conn.execute(
      "UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?",
      (new_status, "manager", claim_id, "manager_review")
  )
  ```
- [x] Get the row count: `cursor.rowcount`
- [x] Return `True` if `rowcount == 1`, else `False`
- [x] Do NOT call `conn.commit()`

**Why one UPDATE:** The WHERE clause with `status = 'manager_review'` ensures that only waiting claims can be updated. If the status has already changed, rowcount will be 0, meaning this click was not first. No separate SELECT is needed.

### Step 7: Run Module 5 Tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all 11 tests pass
- [x] If any test fails, debug and fix before proceeding

### Step 8: Run Full Test Suite
- [x] Run `uv run pytest`
- [x] Verify all 54 tests pass (43 from earlier modules + 11 new)
- [x] Check for any regressions

### Step 9: Run Code Quality Checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass

### Step 10: Test Terminal Commands
- [x] Run `uv run approvals.py list` to see waiting claims with links
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
- [x] Run the same command again and verify "Decision already recorded"

## Critical Security Checks

1. **Timing-safe comparison:** Confirm `hmac.compare_digest()` is used in `check_token()`, never `==` for signature comparison
2. **No commit in record_decision():** Confirm the function returns without calling `conn.commit()`
3. **Atomic UPDATE:** Confirm the WHERE clause includes `status = 'manager_review'` and no separate SELECT exists

## Success Criteria

All steps completed with checkboxes marked, and all success criteria from the requirements met with real output quoted.
