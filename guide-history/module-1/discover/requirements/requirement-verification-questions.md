# Requirements Verification Questions - Module 1

## Question 1: Response Text Handling
When the Gemini response has no text (e.g., empty candidates), what should `call_gemini()` return for the "reply" field?

**Options:**
- A. Return an empty string `""` (recommended)
- B. Return None
- C. Raise GeminiAPIError
- D. Other (please describe)

**Recommendation:** A - Return an empty string, as the docstring specifies `"" if there is none`. This matches the handler's expectations.

[Answer]: A "Return the empty string as it is."

---

## Question 2: Error Types to Retry
Should we retry all exceptions from Gemini, or only specific ones (like network errors, 503 overload)?

**Options:**
- A. Retry all exceptions from generate_content() (recommended)
- B. Only retry specific exceptions (RuntimeError, network errors)
- C. Only retry HTTP 5xx errors
- D. Other (please describe)

**Recommendation:** A - Retry all exceptions during the generate_content() call. The test shows RuntimeError being retried, and in production, various transient errors can occur. After 3 attempts, we raise GeminiAPIError anyway.

[Answer]: B "Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them."

---

## Question 3: Duration Measurement
Should "duration" include only the successful call time, or the total time including all retry attempts?

**Options:**
- A. Total time including all retries (recommended)
- B. Only the successful call's time
- C. Average of all attempts
- D. Other (please describe)

**Recommendation:** A - Total elapsed time from when call_gemini() starts until it returns. The docstring says "the seconds the call took, including any retries," which is the most useful metric for understanding actual response time.

[Answer]: A  "Yes: the total time, including the retries and waits, as the docstring says."

---

## Question 4: GeminiAPIError Message
What detail should the GeminiAPIError message contain when all retries fail?

**Options:**
- A. Generic message like "Gemini API unavailable after 3 attempts" (recommended)
- B. Include the last exception's details
- C. List all attempt errors
- D. Other (please describe)

**Recommendation:** A - A simple, generic message. The task asks for "a short message," and handler.py displays a user-friendly version anyway. Including exception details could expose internal info.

[Answer]: A

---

## Question 5: Token Count Field Mapping
Should we validate that usage_metadata exists and has the expected fields, or assume it's always present?

**Options:**
- A. Assume usage_metadata is always present with all fields (recommended)
- B. Validate and provide defaults if missing
- C. Raise GeminiAPIError if fields are missing
- D. Other (please describe)

**Recommendation:** A - For Module 1, assume Gemini's response always includes usage_metadata with the standard fields. This keeps the code simple and matches the test expectations. If fields are missing, let it fail naturally so we can debug.

[Answer]: B "Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata."

---

## Question 6: Retry Wait Times
The task mentions tenacity with `wait_exponential(multiplier=1, min=1, max=4)`. Should we use these exact parameters?

**Options:**
- A. Use exactly: multiplier=1, min=1, max=4 (recommended)
- B. Use different parameters for faster/slower retry
- C. Use fixed wait times
- D. Other (please describe)

**Recommendation:** A - Use the suggested parameters exactly. They give us: 1st retry after ~1s, 2nd retry after ~2s, staying within the 1-4 second range. This is reasonable for API overload scenarios.

[Answer]: A "Yes: the total time, including the retries and waits, as the docstring says."

---

## Assumptions

Based on the task description and existing code, I'm making these assumptions:

1. **Gemini Client Initialization:** We create a new `genai.Client` instance inside `call_gemini()` each time it's called, using the API key from the environment variable.

2. **Model Name:** We use the `MODEL_NAME` constant already defined in gemini_client.py ("gemini-3.5-flash-lite").

3. **Config Structure:** We pass system_instruction via `types.GenerateContentConfig(system_instruction=system_instruction)` as shown in the task rules.

4. **Response Access:** The response object has a `.text` attribute for the reply and a `.usage_metadata` object with `prompt_token_count`, `candidates_token_count`, and `total_token_count` attributes.

5. **Return Format:** The function returns a dict with three keys: "reply" (str), "usage_metadata" (dict with "input_tokens", "output_tokens", "total_tokens"), and "duration" (float).

6. **Traceable Decorator:** The `@traceable` decorator is already applied and should not be modified. It will automatically pick up the usage_metadata from our returned dict.

7. **No Logging Required:** While the module has logging set up, the task doesn't specify logging within call_gemini(), so we'll keep it simple and let errors propagate.

8. **Environment:** The GEMINI_API_KEY is already in .env and loaded via `load_dotenv()` at the module level.
