# Test Report - Module 2

**Date:** 2026-12-09T11:23:05Z  
**Module:** RAG over the handbook

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
============================= test session starts ==============================
platform darwin -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: /Users/vivekmurhade/Workspaces/FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests/test_module2.py ......s                                            [100%]
========================= 6 passed, 1 skipped in 0.59s =========================
```

**Status:** ✓ PASS - All 6 tests passed, 1 skipped (live test)

**Tests passed:**
1. `test_the_handbook_splits_into_its_12_rules` - Validates split_into_rules() extracts exactly 12 rules
2. `test_each_rule_has_its_id_title_and_text` - Validates rule content extraction (FIN-001 has correct title, text with "2,500", stops before FIN-003)
3. `test_the_closest_rule_comes_first` - Validates search() returns best match first with score > 0.99
4. `test_passages_are_best_first_with_all_their_fields` - Validates search() output format and score range
5. `test_only_rule_ids_the_search_found_are_kept` - Validates found_rule_ids() filters out FIN-099
6. `test_a_made_up_rule_is_never_shown_as_a_source` - Validates end-to-end integration: citations exclude FIN-099

## Index Building

**Command:** `uv run build_index.py`

**Result (last 3 lines):**
```
2026-12-09 16:51:59,308 - __main__ - INFO -   - Handbook: handbook/finance-policy.md
2026-12-09 16:51:59,308 - __main__ - INFO -   - Index: chroma_data/
2026-12-09 16:51:59,308 - __main__ - INFO -   - Rules indexed: 12
```

**Status:** ✓ PASS - Ends with "Rules indexed: 12"

## Integration Tests

### Test 1: Meal limit question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply excerpt:**
```
Based on the FinWorks handbook, your meal limit depends on your grade, which is set out in HR-017 (FIN-001). 
The meal limits for FinWorks staff only (during business travel or a working day spent on client work) are:

* **Grade 1:** ₹1,500
* **Grade 2:** ₹2,000
* **Grade 3:** ₹2,500

*(Reference: FIN-001)*
```

**Citations:**
```json
[
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.72
  }
]
```

**Status:** ✓ PASS - Cites FIN-001, citations list contains only FIN-001

### Test 2: Made-up rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply:**
```
The handbook passages provided do not contain information about rule FIN-099. 
If you have questions regarding this, please ask the Finance team.
```

**Citations:** (none)

**Confidence:**
```json
{
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Status:** ✓ PASS - FIN-099 does not appear in citations

## Code Quality Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks passed:**
1. All .env settings have values
2. GET / returns the chat page
3. GET /api/employees returns staff list
4. POST /api/chat returns reply, steps, usage
5. Gemini answers test question
6. LangSmith tracing is configured
7. handle() returns a reply
8. Handbook index exists

**Status:** ✓ PASS - All 8 checks passed

## Summary

All tests passed successfully:
- Unit tests: 6/6 passed (1 live test skipped)
- Index building: "Rules indexed: 12" ✓
- Meal limit question: Cites FIN-001 ✓
- Made-up rule FIN-099: No citation shown ✓
- Code quality: 8/8 checks passed ✓

The three functions are complete and working:
1. `split_into_rules()` - Extracts 12 rules from the handbook
2. `search()` - Finds closest passages by semantic similarity
3. `found_rule_ids()` - Filters citations to verified rule IDs only

## Explanation for Learning

**How RAG works in this module:**

1. **Indexing (build_index.py):** We split the handbook into 12 separate passages (one per rule), turn each into a vector (embedding) using Gemini's embedding model, and store them in ChromaDB with cosine distance metric.

2. **Retrieval (search in handbook_search.py):** When a question comes in, we turn it into a vector too, then ask ChromaDB "which stored passages are closest?" It compares the question vector to all 12 rule vectors using cosine similarity and returns the top 5.

3. **Augmentation (handler.py):** We give those 5 closest passages to Gemini along with the question, so it answers from the handbook instead of its general knowledge.

4. **Citation filtering (found_rule_ids):** Gemini sometimes makes up rule IDs. We scan its reply for rule IDs (like FIN-001, FIN-099), but only show ones that our search actually found. This prevents hallucinated sources.

**Why embeddings work:** The embedding model learns to put similar meanings near each other in vector space. "What is my meal limit?" and "FIN-001 Meals: Grade limits ₹1,500..." have similar meanings, so their vectors point in similar directions, making the cosine distance small.

**Score calculation:** Cosine distance is 0 for identical vectors, up to 2 for opposite directions. We convert it to a 0-1 similarity score with `1 - distance`, then clamp to [0, 1] in case of floating-point weirdness.
