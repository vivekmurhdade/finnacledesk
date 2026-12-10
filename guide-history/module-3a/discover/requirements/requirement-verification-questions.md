# Requirements Verification Questions

## Question 1: Error handling for missing asker
When there is no asker_id in the request's _meta, what should the tool do?

**Options:**
- A. Raise ValueError with message "No asker_id in request metadata"
- B. Raise RuntimeError with message "asker_id is required"
- C. Return an empty list
- D. Other (please describe)

**Recommended:** A
**Why:** ValueError is the standard Python exception for incorrect argument values, and the message clearly states what's missing.

[Answer]:

---

## Question 2: Return format for claims
Each claim should be returned as a dictionary. Should we include all CSV columns, or only specific ones?

**Options:**
- A. All columns from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
- B. Only user-facing columns (exclude decided_by)
- C. Minimal set (claim_id, expense_date, vendor, amount, status)
- D. Other (please describe)

**Recommended:** A
**Why:** The tests check for 8 fields including submitted_on. Returning all data gives the AI model complete information to answer questions.

[Answer]:

---

## Question 3: Date field formats
The CSV has expense_date and submitted_on. How should dates be formatted in the JSON response?

**Options:**
- A. Keep as strings in YYYY-MM-DD format (as they appear in CSV)
- B. Convert to ISO 8601 datetime format
- C. Convert to Unix timestamps
- D. Other (please describe)

**Recommended:** A
**Why:** The task specifies "dates as YYYY-MM-DD" and the test expects "2026-12-07". Keep it simple.

[Answer]:

---

## Question 4: Empty result handling
When an employee has no claims (or the employee_id doesn't exist), what should the tool return?

**Options:**
- A. Empty list []
- B. null
- C. Error message
- D. Other (please describe)

**Recommended:** A
**Why:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is the most practical response.

[Answer]:

---

## Question 5: CSV file location
Where should the tool read the expense_claims.csv file from?

**Options:**
- A. Relative path: data/expense_claims.csv
- B. Absolute path constructed from PROJECT_FOLDER in mcp_runtime.py
- C. Use Path(__file__).parent.parent / "data" / "expense_claims.csv"
- D. Other (please describe)

**Recommended:** C
**Why:** The server runs from finnacle_mcp_server/ folder, so we need to go up one level. Using Path(__file__).parent.parent is reliable regardless of where the server is started from.

[Answer]:

---

## Question 6: Sort order for "newest first"
Which date field should determine "newest first"?

**Options:**
- A. expense_date (when the expense occurred)
- B. submitted_on (when the claim was submitted)
- C. Either is acceptable
- D. Other (please describe)

**Recommended:** B
**Why:** "Newest" for claims typically means most recently submitted. The test expects EXP-0031 (submitted 2026-12-02) before EXP-0027 (submitted 2026-11-21), confirming this is submitted_on.

[Answer]:

---

## Assumptions
Based on the task and given files, I'm assuming:

1. **Security first:** The asker_id MUST come from ctx.request_context.meta, never from tool arguments. This prevents any AI prompt injection from accessing other employees' data.

2. **No input parameters:** The Pydantic input model will be an empty BaseModel with no fields, enforcing that the tool accepts no arguments.

3. **Standard library for CSV:** We'll use Python's csv.DictReader to parse the claims file.

4. **Logging goes to stderr:** All logging will use logger.info() (which FastMCP directs to stderr), never print().

5. **Tool naming:** The tool name is exactly "get_my_expense_claims" as specified in the tests.

6. **MCP version:** We're using mcp 1.30.0 as pinned in pyproject.toml.

7. **Return type:** The tool returns a JSON string (like search_handbook does), not a Python dict, because MCP tools return strings.

Do these assumptions look correct? Any concerns before I write the requirements?
