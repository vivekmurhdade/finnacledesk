# Module 5 Execution Plan

## File Changes

### File 1: `links.py` (modify)
Fill in the four empty functions with their implementations:

1. **`sign(payload, key)`** - Use `hmac.new()` with SHA256 to create the signature, convert to hex
2. **`make_token(claim_id, decision, expires_at, key)`** - Build the payload string, call sign(), concatenate all four parts
3. **`check_token(token, key, now)`** - Parse and validate the token format, verify signature with `hmac.compare_digest()`, check expiry
4. **`record_decision(conn, claim_id, new_status)`** - Execute guarded UPDATE with WHERE clause checking `status = 'manager_review'`, return True if rowcount is 1

**Order:** Implement in sequence: `sign()` → `make_token()` → `check_token()` → `record_decision()`. Each function builds on or complements the previous ones.

## Tests

### Test file: `tests/test_module5.py` (given, locked)
Run after implementation is complete. This file has 11 tests covering:
- Signature generation and format
- Token construction and validation
- Changed/forged/expired token rejection
- First click wins behavior

### Additional verification:
- Run full test suite (`uv run pytest`) to ensure no regressions in earlier modules
- Run `uv run check.py` for code quality checks
- Test terminal commands: `uv run approvals.py list` and `uv run approvals.py decide "<link>"`

## What We Will Not Do

- **No changes to given files:** `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` remain unchanged
- **No web testing at this stage:** The module tests the functions directly; web pages are already implemented in `approval_pages.py`
- **No key generation:** The key is managed by `approvals.py`; we only use it in our functions
- **No database schema changes:** The tables are already created by `approvals.py`
- **No commit handling in record_decision():** Transaction management stays with the caller

## Implementation Notes

The implementation is straightforward Python with no external dependencies beyond the standard library (`hmac`, `hashlib`, `sqlite3`, `re`). The key security decisions are:

1. **Timing-safe comparison:** `hmac.compare_digest()` prevents attackers from measuring comparison time
2. **Atomic UPDATE:** Single SQL statement with guard condition prevents race conditions
3. **No transaction management:** `record_decision()` does not commit, allowing the caller to coordinate multiple operations
