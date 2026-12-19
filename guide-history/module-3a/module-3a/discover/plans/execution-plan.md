# Execution Plan: Module 3a - The claims tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` - Add `get_my_expense_claims()` tool
**What changes:** Add the new tool function below the existing `search_handbook` tool.

**Why:** This is the only file we need to modify. The MCP server architecture means adding a tool is as simple as adding a decorated function.

**How it works:**
- Create empty Pydantic model `GetMyExpenseClaimsInput(BaseModel)` for input validation
- Implement `get_my_expense_claims(ctx: Context)` function decorated with `@mcp.tool()`
- Write comprehensive docstring describing return format for the AI model
- Read asker from `ctx.request_context.meta.asker_id` using getattr()
- If no asker, raise ValueError with metadata error message
- Read `data/expense_claims.csv` using csv.DictReader
- Filter claims where employee_id matches asker_id
- Sort by submitted_on descending (newest first)
- Build claim dicts with 8 fields (conditionally include decided_by only if present)
- Return JSON string using json.dumps()
- Log the call to stderr using logger.info()

## Tests to Run

All tests are in the locked file `tests/test_module3a.py`. We won't add new tests since the existing ones fully cover the requirements:

1. **`test_the_tool_exists()`** - Verifies the tool is registered with MCP server
2. **`test_an_employee_sees_only_their_own_claims()`** - E017 sees only EXP-0033
3. **`test_claims_come_newest_first()`** - E012's claims in correct order
4. **`test_each_claim_has_the_described_fields()`** - All required fields present
5. **`test_the_tool_takes_no_inputs()`** - Input schema is empty
6. **`test_a_call_with_no_asker_is_refused()`** - Error when meta.asker_id missing
7. **`test_an_unknown_employee_gets_no_claims()`** - E999 returns empty list

After implementation:
- Run `uv run pytest tests/test_module3a.py` to verify all tests pass
- Run `uv run tools_check.py --as E017` to verify E017 sees only their claim
- Run `uv run tools_check.py --as E012` to verify E012 sees their 2 claims
- Run `uv run check.py` to verify code quality

## What We Will Not Do

- **Not changing** any given code: `mcp_runtime.py`, test files, CSV data files
- **Not adding** new dependencies (all required libraries already pinned)
- **Not implementing** the agent that decides when to call this tool (that's Module 3b)
- **Not integrating** with the chat page yet (Module 3b handles that)
- **Not adding** authentication logic (the desk handles authentication; we just trust asker_id)
- **Not caching** CSV data (read fresh each time for simplicity in classroom environment)

