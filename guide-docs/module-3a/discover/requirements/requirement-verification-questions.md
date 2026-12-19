# Requirements Verification Questions: Module 3a

## Question 1: Empty input validation approach
How should we ensure the tool accepts no inputs?
- **A. Use an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`** (recommended)
- B. Don't use a Pydantic model at all; the function signature handles it
- C. Use a Pydantic model with `extra="forbid"` explicitly set
- D. Other (please describe)

**Why A is recommended:** Following the pattern from `search_handbook`, each tool has an input model. An empty BaseModel naturally accepts no fields and will fail if the model tries to pass any. This is explicit and matches the existing pattern.

[Answer]: 

---

## Question 2: Error message when asker is missing
If `asker_id` is None (no asker in _meta), what should the error say?
- **A. "No asker identified. This tool requires authentication."** (recommended)
- B. "asker_id is missing from request metadata"
- C. "Unauthorized: missing employee ID"
- D. Other (please describe)

**Why A is recommended:** Clear and user-friendly. The test checks that "asker" appears in the message (lowercase), and this explains the security requirement without exposing implementation details.

[Answer]: B

---

## Question 3: Sorting order for claims
The requirement says "newest first". Should this be by:
- **A. expense_date (when the expense occurred)** (recommended)
- B. submitted_on (when the claim was filed)
- C. Either is acceptable as long as it's consistent
- D. Other (please describe)

**Why A is recommended:** The test shows E012's claims as ["EXP-0031", "EXP-0027"] which matches sorting by expense_date descending (2026-12-02 before 2026-11-20). This is also more useful for users reviewing their spending.

[Answer]: B

---

## Question 4: Handling of decided_by field
The CSV has a `decided_by` field that's empty for pending claims. Should we:
- **A. Include it as-is (empty string for pending claims)** (recommended)
- B. Convert empty strings to None/null in the JSON
- C. Only include the field when it has a value
- D. Other (please describe)

**Why A is recommended:** The test checks for specific fields but doesn't test decided_by handling. Including all fields consistently makes the data structure predictable. The status field already tells you if it's pending.

[Answer]: C

---

## Question 5: Return type for no claims
If an employee has no claims (like E999 in the test), should we return:
- **A. An empty list []** (recommended)
- B. null
- C. An error message
- D. Other (please describe)

**Why A is recommended:** The test explicitly checks `assert claims_for("E999") == []`, expecting an empty list. This is also the most sensible API design for "zero results".

[Answer]: B

---

## Question 6: CSV file location
Should the tool:
- **A. Read from `data/expense_claims.csv` relative to PROJECT_FOLDER** (recommended)
- B. Use an absolute path
- C. Make the path configurable via environment variable
- D. Other (please describe)

**Why A is recommended:** The existing code has `PROJECT_FOLDER = Path(__file__).parent.absolute()` and the CSV is in `data/` subdirectory. This keeps everything portable and matches the project structure.

[Answer]: A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **MCP Server architecture:** The tool runs in a separate process (the MCP server) started by `mcp_runtime.py`. The server communicates over stdio, so we must never print to stdout.

2. **Context propagation:** `mcp_runtime.py` passes `asker_id` in the request's `_meta` using `call_tool(session, name, arguments, asker_id)`. The tool reads it via `ctx.request_context.meta`.

3. **Tool registration:** Using `@mcp.tool()` decorator automatically registers the tool. FastMCP generates the input schema from the function signature and Pydantic model.

4. **CSV format stability:** The CSV has 9 fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) in a fixed order.

5. **Data type handling:** Amounts are integers (rupees without paisa), dates are strings in YYYY-MM-DD format, and all other fields are strings.

6. **No database:** We read directly from the CSV file each time. This is intentional for the classroom environment (no database setup required).

7. **Security boundary:** The asker_id comes from the request context (authenticated by the desk), never from AI-generated tool arguments. This is the core security guarantee.

