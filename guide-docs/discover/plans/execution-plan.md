# Execution Plan - Module 1

## What Will Change

### File: `gemini_client.py`
**Current state:** The `call_gemini()` function body raises `NotImplementedError`.

**Change:** Fill in the function body to:
1. Record the start time
2. Create the Gemini client with the API key from the environment
3. Use tenacity's `@retry` decorator (applied inside the function as a wrapper) to call `generate_content()` with up to 3 attempts and exponential backoff
4. Extract the reply text (or empty string if none)
5. Read the three token counts from `usage_metadata`
6. Calculate the duration
7. Return the dict with `reply`, `usage_metadata`, and `duration`
8. Raise `GeminiAPIError` if all retries fail (tenacity handles this by re-raising the last exception, which we catch and convert)

The imports, constants, error class, logger setup, and the `@traceable` decorator all stay exactly as they are.

## What Will NOT Change

### Given Files (Locked)
- `handler.py` - Calls `call_gemini()` and formats responses
- `main.py` - FastAPI server for the web interface
- `ask.py` - CLI tool for terminal testing
- `check.py` - Validation script
- `ui/` directory - Chat page frontend
- `tests/test_module1.py` - Locked test file
- `pyproject.toml` - Dependencies and pytest config
- `.env` - API keys (never opened or modified)

### Within `gemini_client.py`
- All imports stay as written
- `MODEL_NAME` constant stays as `"gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition stays unchanged
- Logger configuration stays unchanged
- The `@traceable` decorator line above `call_gemini()` stays exactly as written
- The function signature `def call_gemini(message_text: str, system_instruction: str) -> dict:` stays unchanged
- The docstring stays unchanged

## Tests to Run

### Unit Tests
`uv run pytest tests/test_module1.py` - All tests in the locked test file must pass. The live test is skipped unless `RUN_LIVE=1` is set.

### Integration Test via CLI
`uv run ask.py "What is FinnacleDesk?" --as E012` - Must print a JSON response with a reply and token counts > 0.

### Full System Check
`uv run check.py` - All 7 checks must pass, including:
- Environment settings loaded
- Chat page serves
- Employees endpoint works
- Chat endpoint returns reply, steps, usage
- Gemini API responds
- LangSmith tracing configured
- Handler function returns a reply

## Scope
This is one unit of work: implement the `call_gemini()` function body. No other features, no refactoring, no additional files unless we add an optional extra test file (which is not required).
