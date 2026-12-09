# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only verified sources—never made-up rule IDs.

## Functional Requirements

### FR1: Split handbook into individual rule passages
The system must parse the Finance handbook and extract each rule as a separate passage for indexing.

**Details:**
- Each rule starts with a heading matching the pattern `### RULE-ID Title` (e.g., `### FIN-001 Meals`)
- Extract: rule_id (`FIN-001`), title (`Meals`), text (everything from the heading's end to the next heading or end of file)
- Create full_content as `{rule_id} {title}\n\n{text}` for embedding
- Ignore headings that don't match the rule pattern (section headers)
- Strip leading/trailing whitespace from text, preserve internal formatting

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are extracted. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has its title, text with "2,500", and doesn't include FIN-003's content.

### FR2: Search handbook by semantic similarity
Given a question, the system must find the most relevant rule passages using embedding-based similarity.

**Details:**
- Embed the question using Gemini's embedding model (task type: RETRIEVAL_QUERY)
- Query the Chroma collection (cosine distance metric) for the top 5 closest passages
- Return passages sorted best-match first, each with: rule_id, title, text, source, and score
- Score is `max(0.0, min(1.0, 1 - distance))` where distance is Chroma's cosine distance
- Return all available results if fewer than 5 rules exist in the index

**Test:** `test_the_closest_rule_comes_first()` verifies the best match is first with score > 0.99 for identical vectors. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order, scores between 0 and 1, and all required fields present.

### FR3: Filter citations to verified rule IDs only
The system must show as sources only rule IDs that both appear in the search results AND are mentioned in Gemini's reply.

**Details:**
- Scan the reply for all rule IDs matching pattern `[A-Z]+-\d{3}`
- Keep only IDs that appear in the search's passages list
- Return them in the order they first appear in the reply (no duplicates)
- If the reply mentions FIN-099 but the search never found it, FIN-099 is excluded

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that FIN-099 is filtered out when only FIN-001 and FIN-003 were found. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms the full integration: when handler receives a reply mentioning both FIN-001 (found) and FIN-099 (made up), only FIN-001 appears in citations.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A made-up rule ID appearing in the citations list.

**How code enforces it:** The `found_rule_ids()` function acts as a filter: it only returns IDs that exist in the passages list from the search. Even if Gemini invents FIN-099, the function drops it because it's not in the search results.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` directly tests this by having Gemini mention FIN-099, then verifying citations contain only FIN-001.

### G2: Preserve existing functionality
**What must never happen:** Breaking Module 1's basic chat features or the given helper functions.

**How code enforces it:** Only three functions are modified (`split_into_rules`, `search`, `found_rule_ids`). All other files remain unchanged: `handler.py`, `main.py`, `ui/`, the embedder, the downloader, and the locked test file.

**Test:** `uv run check.py` verifies no imports are broken and code quality is maintained. The existing Module 1 behavior (asking Gemini without handbook) still works when the index doesn't exist.

### G3: No secrets exposed
**What must never happen:** API keys appearing in code, logs, or test output.

**How code enforces it:** All keys stay in `.env` and are loaded via `load_dotenv()`. Code never reads, prints, or logs `.env` contents. The test suite uses a fake embedder for most tests, requiring no key.

**Test:** At Finish stage, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for key patterns.

## Testing Summary

| Requirement | Test | Expected Result |
|-------------|------|-----------------|
| FR1: Split rules | `test_the_handbook_splits_into_its_12_rules` | 12 rules extracted with valid IDs |
| FR1: Rule content | `test_each_rule_has_its_id_title_and_text` | FIN-001 has title, "2,500" in text, stops before FIN-003 |
| FR2: Best match first | `test_the_closest_rule_comes_first` | Closest passage is first, score > 0.99 |
| FR2: Search results | `test_passages_are_best_first_with_all_their_fields` | Scores descending, 0-1 range, all fields present |
| FR3: Filter made-up IDs | `test_only_rule_ids_the_search_found_are_kept` | FIN-099 excluded when not in passages |
| G1: No hallucinated sources | `test_a_made_up_rule_is_never_shown_as_a_source` | Citations contain only FIN-001, not FIN-099 |
| Integration | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| Integration | `uv run ask.py "What is my meal limit?"` | Cites FIN-001 |
| G2: Code quality | `uv run check.py` | All checks PASS |
