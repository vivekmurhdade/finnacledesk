# Code Generation Plan: get_my_expense_claims Tool

## Implementation Steps

### Step 1: Add the empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class inheriting from `BaseModel`
- [x] Leave the class body empty (just `pass`) to enforce zero input parameters
- [x] Place it right before the tool function, following the pattern of `SearchHandbookInput`

**Why:** Pydantic validates that the tool accepts no arguments. An empty model means the AI model cannot specify employee_id or any other parameter.

### Step 2: Write the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: No parameters besides `ctx` - the tool takes no inputs from the model

**Why:** The `@mcp.tool()` decorator registers this function as an MCP tool. The Context gives us access to request metadata where asker_id lives.

### Step 3: Write the comprehensive docstring
- [x] Write docstring for the AI model explaining:
  - What the tool does (returns the authenticated employee's expense claims)
  - That it takes no input
  - What it returns: JSON list of claim objects
  - Each claim's 8 fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
  - Sort order: newest first by submission date

**Why:** The AI model reads this docstring to decide when to use the tool. It needs to know the tool requires no input and what data it provides.

### Step 4: Get and validate the asker_id
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check if asker_id is None
- [x] If None, raise `ValueError("No asker_id in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Security first. We must know who is asking before reading any data. The ValueError stops execution if authentication is missing.

### Step 5: Read and parse the CSV file
- [x] Import `csv` and `Path` at the top of the file
- [x] Construct file path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file and use `csv.DictReader` to read it
- [x] Convert to list of dictionaries

**Why:** We use `Path(__file__).parent.parent` because server.py is in finnacle_mcp_server/ and data/ is one level up. DictReader parses CSV into dicts with column names as keys.

### Step 6: Filter for the employee's claims
- [x] Filter the claims list: keep only rows where `row["employee_id"] == asker_id`
- [x] Store filtered results

**Why:** An employee should only see their own claims. This is the core security requirement.

### Step 7: Sort by submission date, newest first
- [x] Sort the filtered claims by `row["submitted_on"]` in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** The requirement says "newest first" and the test expects EXP-0031 before EXP-0027 for E012. submitted_on is in YYYY-MM-DD format which sorts correctly as strings.

### Step 8: Return as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert the list to JSON string
- [x] Return the JSON string

**Why:** MCP tools return strings. The runtime will parse this JSON for the AI model. ensure_ascii=False preserves any non-ASCII characters in vendor names.

### Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Verify all 7 tests pass
- [x] Check the output summary line

**Why:** Tests verify security (filtering), functionality (sorting, fields), and error handling (no asker).

### Step 10: Manual verification with tools_check.py
- [x] Run `uv run tools_check.py --as E017`
- [x] Verify output shows only claim EXP-0033
- [x] Run `uv run tools_check.py --as E012`
- [x] Verify output shows claims EXP-0031 and EXP-0027 in that order

**Why:** These manual tests confirm the tool works through the real MCP runtime, not just in unit tests.

### Step 11: Run the full check suite
- [x] Run `uv run check.py`
- [x] Verify all checks pass

**Why:** Ensures the new tool doesn't break any existing functionality like the chat endpoint or Gemini integration.

## Code Structure Preview

The addition will look like this:

```python
# After search_handbook, before the end of the file:

class GetMyExpenseClaimsInput(BaseModel):
    """Input validation for get_my_expense_claims: accepts no parameters."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.
    
    [Detailed docstring describing return format]
    """
    asker_id = asker_id_from(ctx)
    if not asker_id:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read CSV, filter, sort, return JSON
    ...
```

Total: approximately 35-40 lines including docstring and blank lines.
