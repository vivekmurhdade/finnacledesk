# Execution Plan - Module 1: Gemini API Integration

## Scope
Implement the body of `call_gemini()` function in `gemini_client.py` to integrate Google's Gemini AI model with retry logic and accurate token tracking.

## Files to Modify

### 1. `gemini_client.py` (MODIFY)
**Current state:** Contains imports, MODEL_NAME constant, GeminiAPIError class, and empty `call_gemini()` function with @traceable decorator and docstring.

**Changes needed:**
- Fill the function body of `call_gemini(message_text, system_instruction)`
- Add retry decorator using tenacity
- Implement Gemini API call using genai.Client
- Extract and format token counts from response
- Measure and return total duration
- Raise GeminiAPIError after 3 failed attempts

**Lines affected:** Approximately lines 32-42 (the function body only)

## Implementation Order

### Step 1: Set up the retry mechanism
Apply tenacity's `@retry` decorator to a helper function that makes the actual API call. Configure it with:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts

### Step 2: Implement the API call helper
Create an inner function that:
- Creates a Gemini client with the API key from environment
- Calls `client.models.generate_content()` with model name, message text, and system instruction config
- Returns the raw response

### Step 3: Implement the main function logic
In `call_gemini()`:
- Record start time using `time.time()`
- Call the retry-wrapped helper function
- Extract text from response (or empty string if none)
- Extract token counts from `usage_metadata`
- Calculate duration
- Format and return the dict with reply, usage_metadata, and duration
- Wrap in try-except to catch retry exhaustion and raise GeminiAPIError

## Tests to Run

### Unit Tests
```bash
uv run pytest tests/test_module1.py
```
Expected: All tests pass except the `@pytest.mark.live` test (which is skipped without RUN_LIVE=1)

**Tests covered:**
- `test_it_returns_the_answer` - verifies reply text
- `test_it_returns_the_real_token_counts` - verifies token metadata
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration tracking
- `test_a_failure_is_retried` - verifies single retry works
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit

### Integration Test via CLI
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```
Expected: JSON response with reply text and usage showing real token counts (input_tokens, output_tokens, total_tokens all > 0)

### Full System Check
```bash
uv run check.py
```
Expected: All 7 checks pass, including Gemini API test and handler function test

### Chat Page Test (manual via TestClient)
The check.py script includes `POST /api/chat` test that verifies the full request/response flow through handler.py

## What We Will NOT Do

1. **No modification to other files:** handler.py, main.py, ask.py, check.py, ui/ files, tests/test_module1.py remain unchanged
2. **No @traceable decorator changes:** The existing decorator and its parameters stay as-is
3. **No logging additions:** While the module has logging configured, we won't add log statements inside call_gemini()
4. **No .env changes:** API keys are already configured; we only read them
5. **No pyproject.toml changes:** Library versions remain pinned as given
6. **No additional error handling:** We handle retry exhaustion by raising GeminiAPIError; handler.py handles the user-facing error message
7. **No input validation:** We trust that handler.py sends valid inputs
8. **No response validation beyond basics:** We assume Gemini returns well-formed responses with usage_metadata

## Risk Mitigation

**Risk:** Tenacity retry decorator might interfere with the @traceable decorator
**Mitigation:** Apply @retry to an inner helper function, not the main call_gemini() function

**Risk:** Response might not have .text attribute
**Mitigation:** Use `getattr(response, 'text', '')` or handle with empty string default

**Risk:** Token counts might be missing from usage_metadata
**Mitigation:** Per requirements decision, we assume they're always present in Module 1; natural failure helps debugging

## Deliverable
A working `call_gemini()` function that passes all tests and integrates seamlessly with the existing FinnacleDesk infrastructure.
