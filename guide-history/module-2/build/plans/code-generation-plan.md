# Code Generation Plan: Module 2 - RAG over the handbook

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with positions
- [x] Loop through matches with index to get current and next positions
- [x] For each match, extract rule_id from group(1) and title from group(2)
- [x] Calculate text_start as match.end() (after the heading line)
- [x] Calculate text_end as next match's start, or len(text) for the last rule
- [x] Extract rule text as `text[text_start:text_end].strip()`
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to vectorize the question
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `result = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids from result['ids'][0], distances from result['distances'][0], metadatas from result['metadatas'][0]
- [x] Loop through zipped (id, distance, metadata) tuples
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict with rule_id from metadata, title, text, source, and score
- [x] Append to passages list
- [x] Return passages list (already in best-first order from Chroma)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply: `mentioned_ids = RULE_ID.findall(reply)`
- [x] Build set of valid IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Filter mentioned IDs to keep only valid ones, preserving order
- [x] Use `list(dict.fromkeys(id for id in mentioned_ids if id in valid_ids))` to deduplicate
- [x] Return the filtered list

### Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all non-live tests pass
- [x] Check test output shows "6 passed, 1 skipped" (live test skipped)

### Step 5: Build the real index
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created with the index

### Step 6: Test end-to-end with CLI
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Verify citations list only contains rule IDs mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (it doesn't exist in handbook)

### Step 7: Run code quality checks
- [x] Run `uv run check.py` and verify all checks pass

