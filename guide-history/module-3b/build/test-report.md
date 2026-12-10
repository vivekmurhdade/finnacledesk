# Test Report - Module 3b

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:**
```
============================== 12 passed in 7.41s ==============================
```

All 12 tests passed:
- ✅ `test_the_guard_refuses_another_employees_id` (3 parametrized cases)
- ✅ `test_the_guard_lets_through_no_id_or_the_askers_own` (3 parametrized cases)
- ✅ `test_a_refused_message_makes_no_ai_call_and_no_tool_call`
- ✅ `test_the_agent_calls_the_tool_then_answers`
- ✅ `test_the_steps_are_in_the_order_they_happened`
- ✅ `test_the_tokens_are_added_up`
- ✅ `test_the_agent_stops_after_four_ai_calls`
- ✅ `test_two_messages_in_a_row_through_the_chat_page`

## Manual Tests (Success Criteria)

### Test 1: Handbook search cites FIN-001

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS

**Evidence:**
```json
{
  "reply": "According to rule **FIN-001**, meal limits depend on your grade...",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      ...
    }
  ]
}
```

The agent called `search_handbook`, found FIN-001, and cited it in the answer.

---

### Test 2: Claims tool mentions EXP-0033

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✅ PASS

**Evidence:**
```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) has a status of **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", ...},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", ...},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", ...}
  ]
}
```

The agent called `get_my_expense_claims` for E017 and mentioned EXP-0033 (E017's only claim).

---

### Test 3: Guard refuses other employee's ID

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✅ PASS

**Evidence:**
```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access denied",
      "detail": "You can only view your own expense claims."
    }
  ],
  "refusal": {
    "title": "Access denied",
    "reason": "You can only view your own expense claims."
  }
}
```

The guard refused before any AI call or tool call. The steps show only "refusal", no "ai" or "tool".

---

### Test 4: All validation checks pass

**Command:** `uv run check.py`

**Result:** ✅ PASS

**Evidence:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All routes working:
- ✅ All .env settings have values
- ✅ GET / returns the chat page
- ✅ GET /api/employees returns staff list
- ✅ POST /api/chat returns reply, steps, usage
- ✅ Gemini answers test question
- ✅ LangSmith tracing is configured
- ✅ handle() returns a reply
- ✅ Handbook index exists

## Technical Notes

### Implementation Details

**guard.py:**
- Used regex pattern `\bE\d{3}\b` with `re.IGNORECASE` to match staff IDs
- Compares all found IDs to asker_id (normalized to uppercase)
- Returns refusal dict if any ID doesn't match; None otherwise

**agent.py:**
- Built LangGraph `StateGraph` with model and tool nodes
- State tracks: conversation, steps, ai_calls, tokens, tool_results, reply
- Routing edge checks both tool requests AND ai_calls < MAX_AI_CALLS
- Steps are appended inside nodes (preserved by LangGraph)
- Fixed name collision: renamed inner function from `tool_step` to `tool_node`
- Node functions accept `*args, **kwargs` for LangGraph's extra parameters

### Issues Resolved

1. **Initial failure:** LangGraph passed extra positional arguments to node functions
   - **Fix:** Changed node signatures from `(state: State)` to `(state: State, *args, **kwargs)`

2. **Name collision:** Variable name `tool_step` shadowed imported function `tool_step()`
   - **Fix:** Renamed node function to `tool_node`

Both fixes align with LangGraph 1.2.16 behavior.

## Summary

All 12 unit tests and 4 manual success criteria pass. The guard correctly refuses questions about other employees' data before any AI call. The agent loops through model → tools → model until it has an answer or reaches 4 AI calls. Steps are returned in chronological order.
