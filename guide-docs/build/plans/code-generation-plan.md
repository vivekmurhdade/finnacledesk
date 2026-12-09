# Code Generation Plan - Module 1: Gemini API Integration

## File: gemini_client.py

### Step 1: Define the retry-wrapped helper function
- [x] Create inner function `_make_api_call()` inside `call_gemini()`
- [x] Apply `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Function takes message_text and system_instruction as parameters
- [x] Creates `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Calls `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Returns the raw response object

### Step 2: Implement main function body - timing and call
- [x] Record start time using `time.time()`
- [x] Wrap the helper call in try-except block
- [x] In try block: call `_make_api_call(message_text, system_instruction)`
- [x] In except block: catch retry failure (tenacity.RetryError) and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 3: Extract and format the response
- [x] Extract reply text: use `getattr(response, 'text', '')` to safely get text or empty string
- [x] Extract usage metadata from `response.usage_metadata`:
  - `input_tokens` from `prompt_token_count`
  - `output_tokens` from `candidates_token_count`
  - `total_tokens` from `total_token_count`
- [x] Calculate duration: `time.time() - start_time`

### Step 4: Return the formatted result
- [x] Build and return dict with three keys:
  - `"reply"`: the extracted text (str)
  - `"usage_metadata"`: dict with input_tokens, output_tokens, total_tokens (all int)
  - `"duration"`: the elapsed time in seconds (float)

### Step 5: Verify implementation
- [x] Check that `@traceable` decorator line above function remains unchanged
- [x] Check that imports are sufficient (time, tenacity, genai already imported)
- [x] Check that no other files were modified

## Why This Approach

**Inner function with retry:** We apply the @retry decorator to an inner helper function rather than the main `call_gemini()` function. This preserves the @traceable decorator on the outer function and ensures timing includes all retry attempts.

**Simple error handling:** We catch tenacity's retry exhaustion and raise our custom GeminiAPIError. The handler.py module already knows how to convert this into a user-friendly message.

**Direct token mapping:** We read token counts directly from Gemini's usage_metadata and map them to our return format. No calculation or estimation happens.

**Total duration measurement:** By timing at the outer function level, we capture the complete operation including all retries and waits, giving an accurate picture of user-perceived latency.

## Expected Code Structure

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(...))
    def _make_api_call(msg, instruction):
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = client.models.generate_content(...)
        return response
    
    start_time = time.time()
    
    try:
        response = _make_api_call(message_text, system_instruction)
    except RetryError:
        raise GeminiAPIError("...")
    
    # Extract data
    reply = getattr(response, 'text', '')
    usage = response.usage_metadata
    duration = time.time() - start_time
    
    # Return formatted dict
    return {
        "reply": reply,
        "usage_metadata": {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        },
        "duration": duration
    }
```

## Import Requirements

Already present in gemini_client.py:
- `import time` ✓
- `from tenacity import retry, stop_after_attempt, wait_exponential` ✓
- `from google import genai` ✓
- `from google.genai import types` ✓
- `import os` ✓

Need to add:
- `from tenacity import RetryError` (for catching retry exhaustion)
