# Requirements - Module 1: The Gemini Call

## Goal
Fill in the `call_gemini()` function so FinnacleDesk can send employee questions to Google's Gemini API and receive answers with accurate token counts for cost tracking and observability through LangSmith.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts a message text and system instruction, sends them to Gemini using the specified API format, and returns the model's reply text. If Gemini returns no text, return an empty string `""` as the docstring specifies (the handler layer can add friendly messages if needed).

**Test:** The test `test_it_returns_the_answer()` verifies that the reply text comes back in the result dict.

### FR2: Return real token counts from the response
Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata` and return them as `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or calculate these—they must come from Gemini's response, because LangSmith uses them to compute cost.

**Test:** The test `test_it_returns_the_real_token_counts()` checks that the counts match what the response contains, not invented numbers.

### FR3: Return the duration of the call
Measure the time from when the function starts to when it finishes (including any retries and waits), and return it as `duration` in seconds as a float or int.

**Test:** The test `test_it_reports_how_long_the_call_took()` checks that duration is a number >= 0.

### FR4: Use the specified API call format
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the instructions for Gemini's behavior)

**Test:** The test `test_it_sends_the_question_and_the_instruction()` verifies the model name, contents, and config are passed correctly.

### FR5: Retry failed calls with exponential backoff
If a call raises any exception, retry it. Allow up to 3 attempts total, waiting a bit longer each time (minimum 1 second, maximum 4 seconds, using exponential backoff). Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** The test `test_a_failure_is_retried()` checks that a failure triggers a second attempt, and `test_it_gives_up_after_three_attempts()` verifies we stop at 3 attempts.

### FR6: Raise GeminiAPIError after all retries fail
If all 3 attempts fail, raise `GeminiAPIError` (already defined) with a short, generic message like "Gemini API unavailable after 3 attempts". The handler catches this and shows a friendly message to the user.

**Test:** The test `test_it_gives_up_after_three_attempts()` checks that `GeminiAPIError` is raised after 3 failures.

## Guardrails

### G1: API key stays in .env
The key is read from the environment using `os.getenv("GEMINI_API_KEY")`. It is never logged, printed to stdout/stderr, or written into any file.

**Enforcement:** The code only reads the key via `os.getenv()` and passes it directly to the client. No logger or print statement references the key. At finish, we run the key check command on staged files to verify no key leaked into the code.

### G2: Preserve the @traceable decorator
The `@traceable` line above the function must stay exactly as given. LangSmith reads the token counts from the dict we return and records the cost. Changing or removing the decorator would break observability.

**Enforcement:** We write code inside the function only; the decorator line is untouched. The test run will show whether tracing still works.

### G3: Return structure matches what handler.py expects
The handler expects a dict with three keys: `reply` (string), `usage_metadata` (dict with `input_tokens`, `output_tokens`, `total_tokens`), and `duration` (number). Returning a different structure would crash the handler.

**Enforcement:** The return statement builds exactly this dict structure. The locked tests verify the structure, and the integration test through `check.py` will show whether the handler can process it.

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes every check
