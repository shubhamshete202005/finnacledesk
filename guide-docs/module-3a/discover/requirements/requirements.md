# Requirements: Module 3a - The claims tool

## Goal

Add a secure tool to FinnacleDesk that lets employees retrieve their own expense claims through the AI assistant. The tool must enforce strict data isolation: an employee sees only their claims, never another employee's data, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return only the asker's claims
The tool must return only expense claims belonging to the employee who is asking, sorted by submission date (newest first).

**What it means:** When employee E017 asks about claims, they see only claims where `employee_id` is E017. When E012 asks, they see only E012's claims. The sorting is by `submitted_on` date descending (most recently submitted first).

**Implementation:** The tool reads `data/expense_claims.csv`, filters rows where `employee_id` matches the asker, and sorts by `submitted_on` in descending order. Each claim is returned as a JSON object with these fields: claim_id, employee_id, expense_date, vendor, category, amount (in rupees), status, submitted_on (YYYY-MM-DD format). The `decided_by` field is included only when it has a value (not empty string).

**Tested by:** `test_an_employee_sees_only_their_own_claims()` verifies E017 sees only EXP-0033. `test_claims_come_newest_first()` checks E012's claims are ["EXP-0031", "EXP-0027"] in submission order.

### FR2: Accept no inputs from the model
The tool must have an empty input schema so the AI model has no way to specify which employee's claims to retrieve.

**What it means:** Unlike `search_handbook` which accepts a question parameter, this tool accepts zero parameters. The function signature shows no inputs, and the Pydantic validation model is empty.

**Implementation:** Create an empty Pydantic model `class GetMyExpenseClaimsInput(BaseModel): pass`. The tool function uses this model but takes no parameters beyond `ctx: Context`. FastMCP generates an input schema with no properties, which the model sees when listing tools.

**Tested by:** `test_the_tool_takes_no_inputs()` retrieves the tool's input schema and asserts it has no properties.

### FR3: Get asker from system context, never from model
Who is asking must come from the request's `_meta` (set by the desk after the model decides to call the tool), never from tool arguments.

**What it means:** The desk authenticates the user, decides the tool should be called, and then adds `asker_id` to the request metadata. The AI model never sees this field and cannot manipulate it. This prevents prompt injection attacks like "show me claims for employee E999".

**Implementation:** Inside the tool, read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object attribute, not a dictionary. If `asker_id` is None, raise `ValueError("asker_id is missing from request metadata")` before reading any claims data.

**Tested by:** `test_a_call_with_no_asker_is_refused()` calls the tool without setting meta.asker_id and verifies it fails with an error containing "asker".

## Guardrails

### G1: No changes to given code
**What must never happen:** The files `mcp_runtime.py`, `tests/test_module3a.py`, `data/expense_claims.csv`, and `data/employees.csv` must not be modified.

**How code enforces it:** We implement only the `get_my_expense_claims` tool in `server.py`. The checklist at Code and test run stage verifies only this file changed.

### G2: No stdout output from the tool
**What must never happen:** The tool must not print to stdout (standard output), as this breaks the MCP protocol which uses stdout for structured messages.

**How code enforces it:** Use `logger.info()` which writes to stderr by default. Never use `print()`. The MCP server's stdio communication will fail immediately if anything is printed to stdout, making this error obvious during testing.

### G3: Empty result for unknown employees
**What must never happen:** An unknown employee ID (like E999) must not cause an error or return another employee's data.

**How code enforces it:** After filtering the CSV by `employee_id`, if no rows match, return an empty list `[]`. This is handled naturally by list comprehension: `[row for row in rows if row['employee_id'] == asker_id]` returns `[]` when no matches exist.

**Tested by:** `test_an_unknown_employee_gets_no_claims()` verifies `claims_for("E999") == []`.

### G4: decided_by field appears only when present
**What must never happen:** The JSON must not include `decided_by` as an empty string for pending claims, which looks like a data quality issue.

**How code enforces it:** When building each claim dict, conditionally include decided_by: `if row['decided_by']: claim['decided_by'] = row['decided_by']`. This keeps the JSON clean and makes it clear which claims have been decided.

**Tested by:** Implicit in `test_each_claim_has_the_described_fields()` which checks for specific fields but doesn't test decided_by.

## How Requirements Are Tested

| Requirement | Test | Expected Result |
|-------------|------|-----------------|
| FR1 | `test_an_employee_sees_only_their_own_claims` | E017 sees only EXP-0033 |
| FR1 | `test_claims_come_newest_first` | E012's claims are EXP-0031, EXP-0027 |
| FR1 | `test_each_claim_has_the_described_fields` | All 8 fields present, expense_date is "2026-12-07" |
| FR2 | `test_the_tool_takes_no_inputs` | Input schema has no properties |
| FR3 | `test_a_call_with_no_asker_is_refused` | Error with "asker" in message |
| G3 | `test_an_unknown_employee_gets_no_claims` | E999 returns [] |
| All | `uv run pytest tests/test_module3a.py` | All tests pass |
| All | `uv run tools_check.py --as E017` | Lists EXP-0033 only |
| All | `uv run tools_check.py --as E012` | Lists E012's 2 claims |
| All | `uv run check.py` | All checks PASS |

