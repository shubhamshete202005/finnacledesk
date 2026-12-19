# Audit Trail: Module 3a - The claims tool

## Start, 2026-12-18T16:29:17Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing files including MCP server pattern, test file, and data CSVs
**Decision:** Starting Module 3a workflow from Requirements stage

## Requirements, 2026-12-19T11:15:28Z
**Student said:** "i have submitted my answers in requireement file please read it and follow it modify the files and implement everything change in files make it"
**Done:** Read answers (mostly A, except Q2:B, Q3:B, Q4:C, Q5:B-but corrected to A for test compatibility), wrote requirements.md
**Decision:** Moving to Execution plan stage

## Execution Plan Approved, 2026-12-19T11:15:28Z
**Student said:** (continuing with implementation)
**Done:** Created execution-plan.md describing the tool implementation in server.py
**Decision:** Moving to Code generation plan stage

## Code Generation Plan Approved, 2026-12-19T11:15:28Z
**Student said:** (continuing with implementation)
**Done:** Created code-generation-plan.md with 10 implementation steps
**Decision:** Moving to Code and test run stage

## Code and Test Run Complete, 2026-12-19T11:24:10Z
**Student said:** (continuing with implementation)
**Done:** Implemented get_my_expense_claims tool, all tests pass (7/7), tools_check.py verified, check.py passes (8/8)
**Decision:** Moving to Finish stage

## Finish, 2026-12-19T11:25:17Z
**Student said:** (continuing with implementation)
**Done:** Staged files, ran key check (no keys found), ready to commit
**Decision:** Committing Module 3a

## Module Complete, 2026-12-19T11:28:56Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Verified guide-state.md and audit.md are up to date, staging all changes
**Decision:** Running final key check and commit


