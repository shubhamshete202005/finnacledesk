# Requirements: Module 2 - RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions from the company handbook instead of Gemini's general knowledge. This ensures every answer is grounded in actual company policy, and only real handbook rules appear as sources.

## Functional Requirements

### FR1: Split handbook into rule passages
The handbook must be parsed into individual rules, one passage per rule.

**What it means:** Each rule (like FIN-001, FIN-003, AUTO-001) becomes a separate searchable passage with its ID, title, and text content.

**Implementation:** The `split_into_rules(text)` function in `build_index.py` uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`, extracts the rule ID (FIN-001) and title (Meals), and captures text from the end of that heading to the start of the next heading. Each rule returns a dict with `rule_id`, `title`, `text` (content only, whitespace trimmed), and `full_content` formatted as `"{rule_id} {title}\n\n{text}"` for embedding.

**Tested by:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003", proving text boundaries are correct.

### FR2: Search by meaning with scored passages
A question must find the TOP_K most relevant handbook passages using semantic similarity (embeddings and cosine distance).

**What it means:** When a user asks "What is my meal limit?", the system converts the question to a vector (embedding), compares it to all rule embeddings in the Chroma index, and returns the 5 closest matches ranked by relevance.

**Implementation:** The `search(question)` function in `handbook_search.py` calls `embed_question()` to vectorize the question, calls `open_collection()` to access the Chroma index, then queries for the TOP_K nearest neighbors. Each result gets a score from 0 to 1, calculated as `max(0.0, min(1.0, 1 - distance))` where distance is Chroma's cosine distance. Results are returned best-first with fields: `rule_id`, `title`, `text`, `source`, and `score`.

**Tested by:** `test_the_closest_rule_comes_first()` checks that the fake embedder correctly identifies FIN-003 as the top match with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms results are sorted by score (descending), all scores are in [0, 1], and all required fields are present.

### FR3: Filter out fabricated rule IDs
Only rule IDs that the search actually found may appear as sources in the desk's response.

**What it means:** If Gemini's reply mentions FIN-099 (which doesn't exist in the handbook), that ID must not appear in the citations list shown to the user. This prevents the desk from endorsing made-up policies.

**Implementation:** The `found_rule_ids(reply, passages)` function in `handbook_search.py` extracts all rule IDs from the reply text using the `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`), filters to keep only IDs present in the passages list, and returns them in the order they first appear in the reply (duplicates removed).

**Tested by:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out but FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` runs through the full handler flow and confirms only FIN-001 appears in citations, not FIN-099.

## Guardrails

### G1: No changes to given code
**What must never happen:** The download logic, embedding calls, Chroma storage in `build_index.py`, the helper functions `open_collection()` and `embed_question()` in `handbook_search.py`, `handler.py`, `main.py`, the UI, and the locked test file `tests/test_module2.py` must not be modified.

**How code enforces it:** We implement only the three explicitly marked functions (`split_into_rules()`, `search()`, `found_rule_ids()`). The checklist at Code and test run stage verifies no other files changed. If we need different behavior, we raise it as a question rather than modifying given code.

### G2: No API keys in code or logs
**What must never happen:** The Gemini API key or any other secret must never be printed to the console, logged, or committed to version control.

**How code enforces it:** Keys stay in `.env` (which is in `.gitignore`). The code reads `os.getenv("GEMINI_API_KEY")` but never prints it. At Finish stage, the key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` runs on staged files and must find nothing.

### G3: Index must exist before search
**What must never happen:** Calling `search()` when the Chroma index doesn't exist must not crash with a confusing error; it must raise a clear `FileNotFoundError`.

**How code enforces it:** `open_collection()` checks if `CHROMA_DATA_DIR` exists and raises `FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")` if not. This tells the user exactly what to do.

### G4: Score range is always [0, 1]
**What must never happen:** A passage's score must never be negative or above 1, even if floating-point rounding produces values like -0.0001 or 1.00001.

**How code enforces it:** The score calculation clamps the result: `max(0.0, min(1.0, 1 - distance))`. This guarantees the score is always in the valid range that the UI and tests expect.

## How Requirements Are Tested

| Requirement | Test | Expected Result |
|-------------|------|-----------------|
| FR1 | `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` | PASSED: 12 rules with valid IDs |
| FR1 | `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` | PASSED: FIN-001 has "2,500", no "FIN-003" |
| FR2 | `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` | PASSED: FIN-003 first, score > 0.99 |
| FR2 | `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` | PASSED: sorted scores, all fields present |
| FR3 | `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` | PASSED: FIN-001 kept, FIN-099 filtered |
| FR3 | `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` | PASSED: only FIN-001 in citations |
| G2 | `git diff --cached --name-only \| xargs grep -lsE "AIza..."` | No output (keys not found) |
| G3 | `uv run pytest tests/test_module2.py` (with no index) | Clear error message about missing index |
| All | `uv run build_index.py` | "Rules indexed: 12" |
| All | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 |
| All | `uv run check.py` | All checks PASS |

