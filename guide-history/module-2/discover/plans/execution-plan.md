# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Add split_into_rules()
**Current state:** Function raises NotImplementedError  
**What changes:** Implement the function to parse the cleaned handbook text and extract 12 rules  
**Why:** This creates the individual passages that get embedded and stored in the vector index

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of current heading to start of next heading (or end of text)
- Strip whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

### 2. `handbook_search.py` - Add search()
**Current state:** Function raises NotImplementedError  
**What changes:** Implement the function to find TOP_K closest passages to a question  
**Why:** This is the core RAG retrieval step that finds relevant handbook rules

**Implementation approach:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from Chroma's response format
- For each result, build a dict with rule_id, title, text, source (from metadata) and score
- Calculate score as `max(0.0, min(1.0, 1 - distance))`
- Return list sorted best-match first (Chroma already returns sorted)

### 3. `handbook_search.py` - Add found_rule_ids()
**Current state:** Function raises NotImplementedError  
**What changes:** Implement the function to filter rule IDs from reply to only those found by search  
**Why:** This prevents hallucinated rule IDs from appearing as sources

**Implementation approach:**
- Create a set of rule IDs from passages for fast lookup
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Filter to keep only IDs that exist in the passages set
- Remove duplicates while preserving order of first mention
- Return the filtered list

## Tests to Write

No new test files needed. All requirements are covered by the existing `tests/test_module2.py`:
- `test_the_handbook_splits_into_its_12_rules()` - validates split_into_rules()
- `test_each_rule_has_its_id_title_and_text()` - validates rule content extraction
- `test_the_closest_rule_comes_first()` - validates search() ordering and scoring
- `test_passages_are_best_first_with_all_their_fields()` - validates search() output format
- `test_only_rule_ids_the_search_found_are_kept()` - validates found_rule_ids() filtering
- `test_a_made_up_rule_is_never_shown_as_a_source()` - validates end-to-end integration

## What We Will Not Do

1. **Not changing any given functions:** The download, cleaning, embedding, and storing in `build_index.py` remain as-is. The `open_collection()` and `embed_question()` helpers in `handbook_search.py` are used as given.

2. **Not changing handler, UI, or main:** Module 1's `handler.py`, `main.py`, and `ui/` files are unchanged. They already have the integration code for Module 2.

3. **Not modifying the locked test file:** `tests/test_module2.py` stays exactly as-is. Any additional tests would go in a new file (but none are needed).

4. **Not adding error handling in search():** The existing architecture handles missing index through `open_collection()` raising `FileNotFoundError`, which `handler.py` catches.

5. **Not changing dependencies:** `chromadb` stays at version 1.5.9 as pinned in `pyproject.toml`.

## Order of Implementation

1. **First:** Implement `split_into_rules()` in `build_index.py`
   - Can test immediately with `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
   - Independent of the other functions

2. **Second:** Implement `search()` in `handbook_search.py`
   - Requires a built index, so run `uv run build_index.py` first
   - Can test with the fake_index fixture tests

3. **Third:** Implement `found_rule_ids()` in `handbook_search.py`
   - Pure Python function, no external dependencies
   - Can test with `test_only_rule_ids_the_search_found_are_kept()`

4. **Finally:** Run full test suite and integration checks
   - `uv run pytest tests/test_module2.py` (all tests)
   - `uv run build_index.py` (should show "Rules indexed: 12")
   - `uv run ask.py` commands to verify end-to-end behavior
   - `uv run check.py` for code quality

This order allows incremental testing and validation at each step.
