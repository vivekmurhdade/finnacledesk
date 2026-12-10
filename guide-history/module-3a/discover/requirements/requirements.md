# Requirements: get_my_expense_claims Tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims. The tool must enforce data privacy: an employee can only see their own claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return claims for the authenticated employee only
The tool returns all expense claims belonging to the employee identified in `ctx.request_context.meta.asker_id`. It reads `data/expense_claims.csv` and filters for rows where `employee_id` matches the asker. Claims are sorted by `submitted_on` in descending order (newest first).

**Test:** `test_an_employee_sees_only_their_own_claims` verifies that E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims appear as [EXP-0031, EXP-0027] in that order.

### FR2: Return complete claim data as JSON
Each claim includes all 8 CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain as YYYY-MM-DD strings. Amounts are in rupees (integer or decimal as found in CSV). The tool returns a JSON string containing a list of claim objects.

**Test:** `test_each_claim_has_the_described_fields` checks all 8 fields are present and `expense_date` is formatted as "2026-12-07".

### FR3: Accept no input parameters
The tool has zero input parameters. A Pydantic model with no fields validates this. The AI model cannot specify an employee ID, claim ID, or any filter. This prevents prompt injection attacks where the model might be tricked into requesting another employee's data.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies `properties` is empty.

### FR4: Enforce authentication
If `ctx.request_context.meta` has no `asker_id`, the tool raises `ValueError` with the message "No asker_id in request metadata". The tool never proceeds without knowing who is asking.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without meta, expects `isError=True` and a message containing "asker".

### FR5: Handle unknown employees gracefully
If the asker_id doesn't exist in the claims data (no matching employee_id), the tool returns an empty list `[]`, not an error. This is normal operation: not every employee has submitted claims yet.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies that E999 receives `[]`.

## Guardrails

### G1: Asker ID comes from the system, never from the AI model
The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. This value is set by `mcp_runtime.py` based on the authenticated user. The AI model writes tool arguments, so the tool accepts zero arguments. The model has no way to specify whose claims to fetch.

**How enforced:** Pydantic model has no fields. The tool never reads employee_id from arguments. The code reads meta with `getattr()` because meta is an object, not a dict.

### G2: No output to stdout
The MCP server communicates over stdout using JSON-RPC. Any print() statement breaks the protocol. All logging uses `logger.info()` which FastMCP directs to stderr.

**How enforced:** No print() calls in the tool. Use `logger.info("message")` for debugging. The existing `search_handbook` tool follows this pattern.

### G3: Use pinned library versions
The project pins `mcp==1.30.0`. The tool uses only the Context and tool decorator APIs from this version. No dependency changes.

**How enforced:** No changes to `pyproject.toml`. The tool follows the same FastMCP patterns as `search_handbook`.

## Testing Strategy

The module provides `tests/test_module3a.py` (locked, do not modify) with 7 tests:
1. Tool exists in MCP server
2. Employee sees only their own claims
3. Claims are sorted newest first
4. Each claim has all 8 required fields in correct format
5. Tool input schema is empty
6. Call without asker_id fails appropriately
7. Unknown employee gets empty list

Additionally, manual verification uses:
- `uv run tools_check.py --as E017` → should list only EXP-0033
- `uv run tools_check.py --as E012` → should list EXP-0031 and EXP-0027
- `uv run check.py` → all checks pass (includes handler and API tests)

## Success Criteria
1. All 7 tests in `test_module3a.py` pass
2. Manual tools_check.py runs show correct filtering
3. check.py passes every line
4. Only `finnacle_mcp_server/server.py` is modified (no changes to given files)
