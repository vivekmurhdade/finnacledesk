# Execution Plan: get_my_expense_claims Tool

## Overview
This module adds one MCP tool to the existing server. The work is small and focused: add one function to `finnacle_mcp_server/server.py` following the pattern of the existing `search_handbook` tool.

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The file already has the needed imports (json, logging, Context, FastMCP, BaseModel, Field) and the helper function `asker_id_from()`.

**What to add:**
- Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body or just `pass`)
- Function `get_my_expense_claims(ctx: Context) -> str` decorated with `@mcp.tool()`
- Inside the function:
  - Get asker_id using the existing `asker_id_from(ctx)` helper
  - Raise ValueError if no asker
  - Read and parse `data/expense_claims.csv`
  - Filter for employee's claims
  - Sort by submitted_on descending
  - Return as JSON string

**Why only this file:** The MCP runtime (`mcp_runtime.py`) already passes asker_id in meta. The tests are locked. The data files are static. This is the only code change needed.

## Files to Keep Unchanged

These files are given and work correctly:
- `mcp_runtime.py` - already passes asker_id in request meta
- `tests/test_module3a.py` - locked test file
- `data/expense_claims.csv` - synthetic data
- `data/employees.csv` - not needed by the tool, only by UI
- All other project files

## Tests to Run

### Automated tests (pytest)
`uv run pytest tests/test_module3a.py` - 7 tests that verify:
1. Tool exists
2. Filters to employee's own claims
3. Sorts newest first
4. Returns all 8 fields per claim
5. Has no input parameters
6. Rejects calls without asker_id
7. Returns empty list for unknown employee

### Manual verification
- `uv run tools_check.py --as E017` - should show only EXP-0033
- `uv run tools_check.py --as E012` - should show EXP-0031, EXP-0027 in that order
- `uv run check.py` - all existing checks still pass

## What We Will NOT Do

- ❌ Change any given files
- ❌ Modify the test file
- ❌ Add new dependencies
- ❌ Change MCP runtime or handler
- ❌ Build UI integration (that's Module 3b)
- ❌ Add extra features beyond the requirements
- ❌ Create a separate module or utility file (keep it simple in server.py)

## Implementation Order

1. Add the empty Pydantic input model
2. Add the tool function with its decorator and docstring
3. Inside the function:
   - Get and validate asker_id
   - Read the CSV file
   - Filter and sort the data
   - Return JSON
4. Run all tests
5. Verify with tools_check.py

This is one unit of work, taking about 30-40 lines of code.
