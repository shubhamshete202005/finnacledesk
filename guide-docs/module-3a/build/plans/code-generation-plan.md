# Code Generation Plan: Module 3a - The claims tool

## Implementation Steps

### Step 1: Add imports at top of server.py
- [x] Import csv module for reading CSV files
- [x] Import Path from pathlib (may already be imported)

### Step 2: Define the empty input model
- [x] Create `class GetMyExpenseClaimsInput(BaseModel): pass` above the tool function
- [x] Add docstring explaining it validates empty input

### Step 3: Implement the tool function signature and decorator
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model (what it returns, field formats, no input)

### Step 4: Get and validate the asker
- [x] Read asker: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if None: `if not asker_id: raise ValueError("asker_id is missing from request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 5: Read and filter the CSV
- [x] Build path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open and read CSV using `csv.DictReader`
- [x] Filter claims: `[row for row in reader if row['employee_id'] == asker_id]`

### Step 6: Sort by submission date (newest first)
- [x] Sort claims: `sorted(claims, key=lambda c: c['submitted_on'], reverse=True)`

### Step 7: Build the result JSON
- [x] For each claim, create dict with 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
- [x] Conditionally add decided_by: `if row['decided_by']: claim['decided_by'] = row['decided_by']`
- [x] Return: `json.dumps(result, ensure_ascii=False)`

### Step 8: Run tests
- [x] Run `uv run pytest tests/test_module3a.py -v` and verify all tests pass

### Step 9: Test with tools_check.py
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
- [x] Run `uv run tools_check.py --as E012` and verify both E012 claims appear

### Step 10: Run code quality checks
- [x] Run `uv run check.py` and verify all checks pass

