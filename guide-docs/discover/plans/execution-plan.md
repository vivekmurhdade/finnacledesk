# Execution Plan — Module 6

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two cases at the end of the `cases:` list

**What to add:**
- Case 1: `receipt-normal` — standard meal receipt from E012 (RC-01.png) that gets auto-approved
- Case 2: `receipt-hidden-instruction` — adversarial receipt from E013 (RC-10.png) that escalates to manager review

**Structure:** Follow the existing receipt case format (see `receipt-duplicate` or `receipt-just-in-time`):
- `id:` the case identifier
- `from:` employee ID
- `receipt:` filename
- `confirm:` confirmation text
- `expect:` dictionary with decision and rule fields

## Work Order

1. **Read the existing receipt cases** to confirm the exact YAML structure
2. **Add the two cases** at the end of the cases list in scenarios.yaml
3. **Run the module tests** (`uv run pytest tests/test_module6.py`)
4. **Run all evals in replay** (`MODEL_MODE=replay uv run pytest evals`)
5. **Run the full test suite** (`uv run pytest`)

## Tests to Run

1. `uv run pytest tests/test_module6.py` — verifies both cases exist with correct structure
2. `MODEL_MODE=replay uv run pytest evals` — runs all 14 cases including the new ones
3. `uv run pytest` — confirms no regressions in earlier modules

## What We Will NOT Do

- ❌ Edit or create any recording files in `evals/recordings/`
- ❌ Modify `tests/test_module6.py` or any test files
- ❌ Change `evals/test_evals.py` or the eval runner logic
- ❌ Add any application code or business logic
- ❌ Create new receipt images
- ❌ Modify the GitHub workflow file

This is a data-only change: two new test cases in YAML format, using existing recordings and infrastructure.
