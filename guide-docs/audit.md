# Module 6 Audit Trail

## Start, 2026-12-20T12:29:39Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read scenarios.yaml structure (12 existing cases), test_module6.py requirements, test_evals.py runner logic, and conftest.py metrics reporting. Module 6 adds two eval cases to automated testing: receipt-normal (RC-01.png) for automatic approval and receipt-hidden-instruction (RC-10.png) for manager review.

**Decision:** Starting Requirements stage. Will prepare questions about eval case format, expectations structure, and replay mode behavior.

## Requirements, 2026-12-20T12:41:15Z
**Student said:** "i have answered"
**Done:** Student answered all 6 questions with option A. Answers confirm: use exact case IDs (receipt-normal, receipt-hidden-instruction), use "yes" for confirm, check only decision and rule for both cases, use positive assertions (decision: manager_review), recordings already exist and replay mode will verify.
**Decision:** Proceeding to write requirements.md based on answers and assumptions.

## Requirements Approval, 2026-12-20T12:42:24Z
**Student said:** "approve"
**Done:** Requirements document approved. All checklist items pass: two cases specified with exact structure (receipt-normal and receipt-hidden-instruction), replay mode explained (deterministic, zero cost, no API key).
**Decision:** Proceeding to Execution Plan stage.

## Execution Plan Approval, 2026-12-20T12:43:19Z
**Student said:** "approve"
**Done:** Execution plan approved. Plan covers only scenarios.yaml changes (append two cases), no recordings or test files modified, exact YAML structure provided.
**Decision:** Proceeding to Code Generation Plan stage.

## Code Generation Plan Approval, 2026-12-20T12:44:09Z
**Student said:** "approve"
**Done:** Code generation plan approved. Plan includes 9 steps with checkboxes: read existing structure, add both cases with exact YAML format, verify syntax, run Module 6 tests, run full eval suite in replay, run all tests, review output, write report.
**Decision:** Proceeding to Code and Test Run stage. Will add both cases to scenarios.yaml and tick checkboxes as I complete each step.

## Code and Test Run Complete, 2026-12-20T12:53:20Z
**Student said:** "yes commit all changes"
**Done:** Added both eval cases to scenarios.yaml: receipt-normal (E012, RC-01.png, expects approved by AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, expects manager_review). All tests passed: 3/3 Module 6 tests, 14/14 eval cases in replay mode, 62/62 total tests. Metrics: 0% hallucination rate, $0.0090 estimated cost, 3.73s median latency.
**Decision:** Proceeding to Finish stage. Will update guide-state.md and audit.md, then stage files and check for keys before commit.

## Finish, 2026-12-20T12:53:20Z
**Student said:** "yes commit all changes"
**Done:** Updated guide-state.md to Finish stage and audit.md with final entry. Ready to stage files and perform key check.
**Decision:** Staging all files and checking for keys before commit.

## Final Commit Request, 2026-12-20T12:56:09Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md to show Module 6 Complete with summary. Audit.md already has all entries. Ready for final commit.
**Decision:** Staging all files, checking for keys, and committing.
