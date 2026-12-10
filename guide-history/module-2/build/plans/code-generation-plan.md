# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer()` to find all headings with positions
- [x] Loop through matches to extract rule_id (group 1) and title (group 2)
- [x] For each rule, extract text from end of heading to start of next heading
- [x] Handle the last rule by extracting to end of text
- [x] Strip whitespace from each rule's text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Test with: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v`
- [x] Test with: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text -v`

## Step 2: Implement search() in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from Chroma's response
- [x] Build result list by iterating through the returned data
- [x] For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- [x] Build dict with: rule_id, title, text, source (from metadata), and score
- [x] Return the list (Chroma already sorts best-first)
- [x] Build the index first: `uv run build_index.py` (skipped - tests use fake index)
- [x] Test with: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v`
- [x] Test with: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields -v`

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Create a set of rule_ids from passages for O(1) lookup
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply
- [x] Filter the extracted IDs to keep only those in the passages set
- [x] Use a seen set to remove duplicates while preserving first-mention order
- [x] Return the filtered list
- [x] Test with: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept -v`
- [x] Test with: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source -v`

## Step 4: Run full test suite
- [x] Run all Module 2 tests: `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass except the live test (which is skipped)
- [x] Check that the summary line shows all passed

## Step 5: Run integration checks
- [x] Rebuild the index: `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Test meal question: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001 and shows only valid rule IDs in citations
- [x] Test made-up rule: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in citations

## Step 6: Run code quality checks
- [x] Run: `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting or type issues if they appear

## Implementation Notes

**For split_into_rules():**
- The pattern matches `### RULE-ID Title` after clean_markdown() removes the **bold** markers
- Each match has `.start()` for position, `.group(1)` for rule_id, `.group(2)` for title
- Text extraction: `text[end_of_this_heading:start_of_next_heading].strip()`

**For search():**
- Chroma's query returns a dict with keys: 'ids', 'distances', 'metadatas', 'documents'
- Each is a list of lists: `[[ ... ]]` because we pass `query_embeddings=[embedding]` (list of one)
- Access first result set: `results['ids'][0]`, `results['distances'][0]`, etc.
- Zip them together to build each passage dict

**For found_rule_ids():**
- `RULE_ID.findall()` returns all matches in order
- The pattern `\b[A-Z]+-\d{3}\b` matches FIN-001, AUTO-001, etc.
- Use list comprehension with a seen set: `[id for id in matches if id in found_set and not (id in seen or seen.add(id))]`
