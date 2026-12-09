# Requirements - Module 1: Gemini API Integration

## Goal
Implement `call_gemini()` in `gemini_client.py` to send user messages to Google's Gemini AI model and return responses with accurate token usage data. The function must handle transient API failures through automatic retries and report timing metrics for LangSmith cost tracking.

## Functional Requirements

### FR1: Gemini API Communication
The function must call Google's Gemini API using the official `google-genai` SDK. It creates a client with the API key from the GEMINI_API_KEY environment variable, sends the message text with a system instruction, and returns Gemini's text response.

**Test:** `test_it_returns_the_answer()` and `test_it_sends_the_question_and_the_instruction()` verify the function sends the correct model, message, and system instruction, and returns Gemini's reply text.

### FR2: Accurate Token Usage Reporting
The function must read token counts directly from Gemini's response metadata (prompt_token_count, candidates_token_count, total_token_count) and return them in the specified format. Token counts must never be estimated or invented, as they determine billing costs tracked in LangSmith.

**Test:** `test_it_returns_the_real_token_counts()` verifies the function returns a usage_metadata dict with input_tokens, output_tokens, and total_tokens matching Gemini's actual counts.

### FR3: Automatic Retry with Exponential Backoff
When Gemini returns an error (such as 503 overload), the function must retry automatically. It attempts the call up to 3 times total, waiting progressively longer between attempts (1-4 seconds using exponential backoff). After 3 failed attempts, it raises GeminiAPIError with a brief message.

**Test:** `test_a_failure_is_retried()` verifies a single failure triggers one retry, and `test_it_gives_up_after_three_attempts()` verifies the function makes exactly 3 attempts before raising GeminiAPIError.

### FR4: Response Timing Measurement
The function must measure and return the total elapsed time from when it starts until it returns a result, including any retry delays. This timing helps monitor API performance and latency.

**Test:** `test_it_reports_how_long_the_call_took()` verifies the function returns a numeric duration value >= 0.

### FR5: Error Handling
When all retry attempts fail, the function raises GeminiAPIError (a custom exception already defined in gemini_client.py). The handler module catches this and shows users a friendly error message instead of technical details.

**Test:** `test_it_gives_up_after_three_attempts()` verifies GeminiAPIError is raised after 3 failures.

## Guardrails

### G1: API Key Security
The API key must only be read from the .env file through the environment variable. The key must never appear in logs, error messages, function returns, or any source file.

**Enforcement:** Code reads the key once via `os.getenv("GEMINI_API_KEY")`. The key check at Finish stage scans all staged files for API key patterns and must find nothing. The .env file is in .gitignore and never opened by code.

### G2: Preserve Existing Infrastructure
The given files (handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py) and the `@traceable` decorator must not be modified. Only the body of `call_gemini()` changes.

**Enforcement:** Code changes are limited to filling the function body in gemini_client.py. The checklist verifies no other files changed. The @traceable decorator remains on line above call_gemini() to send telemetry to LangSmith.

### G3: Library Version Stability
The pinned versions in pyproject.toml must remain unchanged. These versions are tested and known to work together.

**Enforcement:** pyproject.toml is not modified. If a version seems incorrect, we verify against PyPI rather than changing it.

## Return Value Specification

The function returns a dict with exactly three keys:

```python
{
    "reply": str,              # The response text, or "" if none
    "usage_metadata": {        # Token counts from Gemini
        "input_tokens": int,   # prompt_token_count
        "output_tokens": int,  # candidates_token_count
        "total_tokens": int    # total_token_count
    },
    "duration": float          # Total seconds including retries
}
```

## Implementation Approach

1. **Initialize timing:** Record start time
2. **Create Gemini client:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
3. **Call with retry:** Wrap the API call in tenacity retry decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
4. **Extract response:** Read `.text` and `.usage_metadata` from the response
5. **Calculate duration:** Measure total elapsed time
6. **Return formatted dict:** Map Gemini's field names to our return structure

If Gemini returns no text, we return empty string. If all 3 attempts fail, we raise GeminiAPIError with a generic message like "Gemini API unavailable after 3 attempts".
