# Requirements Verification Questions: Module 2

## Question 1: Rule text boundaries
When splitting the handbook, should a rule's text include:
- **A. Only the paragraph(s) between its heading and the next heading** (recommended)
- B. The heading text itself plus the paragraphs
- C. Everything up to the next rule with the same prefix (e.g., FIN-001 to FIN-003)
- D. Other (please describe)

**Why A is recommended:** The tests show that FIN-001's text should contain "2,500" but not "FIN-003", confirming the text is only the content between headings. The heading's information goes into separate rule_id and title fields.

[Answer]: A



## Question 2: Score calculation safety
When converting Chroma's cosine distance to a score (1 - distance), should we:
- **A. Clamp the result to [0.0, 1.0] using max(0, min(1, score))** (recommended)
- B. Trust that Chroma always returns distances in [0, 1]
- C. Raise an error if the score falls outside [0, 1]
- D. Other (please describe)

**Why A is recommended:** Floating-point arithmetic can produce values slightly outside [0, 1] due to rounding. Clamping ensures the score is always in the expected range without failing on tiny numerical errors.

[Answer]: A

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply that match the search results, should we:
- **A. Keep the first occurrence order from the reply** (recommended)
- B. Sort them alphabetically (FIN-001, FIN-003, FIN-007)
- C. Sort them by search score (best match first)
- D. Other (please describe)

**Why A is recommended:** The requirement says "in the order the reply first names them", which preserves the AI's natural flow of explanation. This matches how citations appear in academic writing.

[Answer]: A

---

## Question 4: Multiple mentions of the same rule
If the reply mentions FIN-001 three times, should `found_rule_ids()` return:
- **A. FIN-001 once, at the position of its first mention** (recommended)
- B. FIN-001 three times
- C. FIN-001 once, at the position of its last mention
- D. Other (please describe)

**Why A is recommended:** The requirement says "in the order the reply first names them", implying unique IDs. The test shows ["FIN-001"] not ["FIN-001", "FIN-001"], and handler.py treats the result as a list of unique IDs.

[Answer]: A

---

## Question 5: Empty search results
If the search finds no passages (empty index or query error), should `found_rule_ids()` be called with an empty list, and should it:
- **A. Return an empty list []** (recommended)
- B. This situation won't happen (search always returns TOP_K results)
- C. Raise an exception
- D. Other (please describe)

**Why A is recommended:** handler.py checks `if passages:` before calling `found_rule_ids()`, so an empty passages list is handled. Returning [] is the safest behavior for defensive programming.

[Answer]:A 

---

## Question 6: Whitespace in rule text
When extracting a rule's text between headings, should we:
- **A. Strip leading/trailing whitespace but preserve internal formatting** (recommended)
- B. Keep all whitespace exactly as in the source
- C. Normalize all whitespace to single spaces
- D. Other (please describe)

**Why A is recommended:** The requirement says "with spaces trimmed", and clean text improves embedding quality. Internal formatting (line breaks, bullet points) should be preserved for readability.

[Answer]: A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The handbook format is stable:** Rules are marked with `### **RULE-ID Title**` as matched by `RULE_ID_PATTERN`.

2. **Chroma is configured correctly:** The given code creates the collection with `{"hnsw:space": "cosine"}`, so the query returns cosine distances.

3. **TOP_K is sufficient:** The constant `TOP_K = 5` in `handbook_search.py` is enough passages for most questions. Chroma might return fewer if the index has fewer items.

4. **Case-sensitive rule IDs:** The pattern `\b[A-Z]+-\d{3}\b` matches uppercase only (FIN-001, not fin-001).

5. **Full_content format:** The test shows `full_content` should be `"{rule_id} {title}\n\n{text}"` with two newlines between title and text.

6. **No conversation history:** Module 2 doesn't use message history when searching (handler.py passes `message_text` directly to `search()`).

