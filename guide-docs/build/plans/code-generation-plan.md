# Code Generation Plan - Module 1

## Steps

- [x] **Step 1:** Create a helper function inside `call_gemini()` that makes the actual API call. This function will:
  - Create the Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - Return the response object

- [x] **Step 2:** Wrap the helper function with tenacity's retry decorator using `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` so it retries up to 3 times with exponential backoff when any exception occurs.

- [x] **Step 3:** In the main function body, capture the start time using `time.time()`.

- [x] **Step 4:** Call the retry-wrapped helper function inside a try-except block to catch any exceptions after all retries are exhausted.

- [x] **Step 5:** Extract the reply text from the response. Use `getattr(response, 'text', '')` to safely get the text attribute, returning empty string if it doesn't exist.

- [x] **Step 6:** Extract the token counts from `response.usage_metadata` and build the usage_metadata dict with keys `input_tokens`, `output_tokens`, and `total_tokens`.

- [x] **Step 7:** Calculate the duration by subtracting the start time from the current time.

- [x] **Step 8:** Return the dict with `reply`, `usage_metadata`, and `duration`.

- [x] **Step 9:** In the except block, catch all exceptions and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`.

- [x] **Step 10:** Run `uv run pytest tests/test_module1.py` to verify all tests pass.

- [x] **Step 11:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test the live integration and verify token counts appear.

- [x] **Step 12:** Run `uv run check.py` to verify all system checks pass.
