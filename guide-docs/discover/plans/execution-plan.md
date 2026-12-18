# Execution Plan: Module 2 - RAG over the handbook

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()` function
**What changes:** Implement the `split_into_rules(text)` function that currently raises `NotImplementedError`.

**Why:** This function parses the cleaned handbook text into individual rule passages. It uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`, extracts rule_id and title from the regex groups, and captures text between consecutive headings.

**How it works:** 
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Slice text from the end of current heading to the start of next heading (or end of document)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

### 2. `handbook_search.py` - Add `search()` function
**What changes:** Implement the `search(question)` function that currently raises `NotImplementedError`.

**Why:** This function performs semantic search over the handbook index. It converts the question to a vector, queries Chroma for the TOP_K nearest neighbors, and returns passages with similarity scores.

**How it works:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas)
- For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- Build passage dict with rule_id, title, text, source (from metadata) and score
- Return list of passages

### 3. `handbook_search.py` - Add `found_rule_ids()` function
**What changes:** Implement the `found_rule_ids(reply, passages)` function that currently raises `NotImplementedError`.

**Why:** This function filters rule IDs to show only those that the search actually found. It prevents fabricated rule IDs (like FIN-099) from appearing as sources.

**How it works:**
- Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- Filter the reply's IDs to keep only those in the valid set
- Preserve order of first occurrence (use dict.fromkeys() to deduplicate while keeping order)
- Return list of filtered IDs

## Tests to Run

All tests are in the locked file `tests/test_module2.py`. We won't add new tests since the existing ones fully cover the requirements:

1. **`test_the_handbook_splits_into_its_12_rules()`** - Verifies we get exactly 12 rules with valid IDs
2. **`test_each_rule_has_its_id_title_and_text()`** - Checks FIN-001 structure and boundaries
3. **`test_the_closest_rule_comes_first()`** - Verifies search returns best match first with score > 0.99
4. **`test_passages_are_best_first_with_all_their_fields()`** - Checks sorting and field completeness
5. **`test_only_rule_ids_the_search_found_are_kept()`** - Verifies FIN-099 filtered out
6. **`test_a_made_up_rule_is_never_shown_as_a_source()`** - Full integration test through handler
7. **`test_live_the_meal_question_finds_fin_001()`** - Live test (skipped unless RUN_LIVE=1)

After implementation:
- Run `uv run pytest tests/test_module2.py` (live test will be skipped)
- Run `uv run build_index.py` to build the real index (should show "Rules indexed: 12")
- Run `uv run ask.py "What is my meal limit?" --as E012` to test end-to-end
- Run `uv run check.py` to verify code quality

## What We Will Not Do

- **Not changing** any given code: download logic, embedding calls, Chroma storage, `open_collection()`, `embed_question()`, `handler.py`, `main.py`, UI, or locked tests
- **Not adding** new dependencies (chromadb 1.5.9 is already pinned)
- **Not modifying** the handbook format or `RULE_ID_PATTERN`
- **Not implementing** conversation history support (Module 2 searches current question only)
- **Not building** a UI feature to show confidence scores (handler.py already does this)
- **Not adding** logging beyond what exists (the given code already logs appropriately)

