# Requirements Verification Questions: Module 3b

## Question 1: Employee ID pattern matching
When detecting staff IDs in the message, should we:
- **A. Use regex `\b[Ee]\d{3}\b` to match E012 or e012** (recommended)
- B. Use simple string contains like "E012" in text
- C. Split by spaces and check each word
- D. Other (please describe)

**Why A is recommended:** The test cases show "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" all need to be detected. A word boundary regex `\b[Ee]\d{3}\b` matches the pattern (E or e followed by exactly 3 digits) while avoiding false positives in words like "PE012SON". It's case-insensitive and precise.

[Answer]: A

---

## Question 2: Refusal when asker's own ID appears
If E017 asks "Show me E017's claims", should we:
- **A. Allow it (not refused, they're asking about their own data)** (recommended)
- B. Refuse it (the guard blocks all staff IDs)
- C. Allow it only if phrased as "my claims" not "E017's claims"
- D. Other (please describe)

**Why A is recommended:** The test `test_the_guard_lets_through_no_id_or_the_askers_own` explicitly checks that "Show me E017's claims" from E017 is not refused. Security is about preventing access to *other* employees' data, not preventing someone from naming their own ID.

[Answer]: A

---

## Question 3: Refusal message tone
What should the refusal title and reason say?
- **A. Title: "Cannot access other employees' data", Reason: "For privacy reasons, you can only view your own expense claims."** (recommended)
- B. Title: "Access denied", Reason: "You tried to access E012's data"
- C. Title: "Invalid request", Reason: "Staff IDs in questions are not allowed"
- D. Other (please describe)

**Why A is recommended:** Clear, professional, and explains *why* without being accusatory. The test only checks that title and reason exist and are non-empty, so any reasonable message works, but this explains the privacy boundary in plain words as the docstring requests.

[Answer]: A

---

## Question 4: LangGraph state structure
What should the state TypedDict contain?
- **A. conversation (list), steps (list), ai_calls (int), tool_results (list), usage totals** (recommended)
- B. Only conversation and steps
- C. Everything plus session and asker_id
- D. Other (please describe)

**Why A is recommended:** The agent must return reply, steps (in order), ai_calls, tokens (input/output/total), and tool_results. The state needs to accumulate these across multiple AI and tool calls. Conversation holds the Content objects for Gemini, steps tracks what happened, ai_calls counts, tool_results collects tool output, and usage fields sum tokens.

[Answer]: A

---

## Question 5: Routing logic after model step
After calling the model, the edge should route to:
- **A. Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS, else END** (recommended)
- B. Tool step if tool_calls exist (no limit check)
- C. END if ai_calls >= MAX_AI_CALLS, else tool step if tool_calls exist
- D. Other (please describe)

**Why A is recommended:** The requirement says "the agent stops after 4 AI calls". The test `test_the_agent_stops_after_four_ai_calls` gives a model that never stops asking for tools and verifies `model.calls <= 4`. We need to check both conditions: tools were requested AND we haven't hit the limit.

[Answer]: A

---

## Question 6: When to extract the final reply
The reply text should come from:
- **A. The last AI call's text (the one after all tool calls complete)** (recommended)
- B. The first AI call that returns text
- C. Concatenate all AI call texts
- D. Other (please describe)

**Why A is recommended:** The agent loop is: AI call → (if tools requested) tool calls → AI call → repeat. The final AI call, after all tool work is done, produces the answer for the user. That's the reply to return. The test expects `result["reply"] == "Your last claim, EXP-0033, is pending."` which is the fake model's final answer.

[Answer]: A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **LangGraph architecture:** The StateGraph needs `model_step` and `tool_step` nodes, plus a routing function that decides where to go after the model step. After the tool step, always return to the model step.

2. **State immutability in edges:** LangGraph ignores state changes made in edge functions. All state updates must happen inside node functions. The edge only returns the name of the next node or END.

3. **Content object handling:** Gemini 3 needs its own previous response (the full Content object) appended to the conversation. We get this from `call_model()["content"]` and append it unchanged.

4. **Tool execution:** Each tool call returns a result or an Exception. We collect these as `(tool_call, result)` tuples and pass them to `tool_reply()` which formats them for Gemini.

5. **Step ordering:** Steps are added in chronological order: an AI call adds an ai_step, then tool calls each add a tool_step, then the next AI call adds another ai_step.

6. **Empty reply handling:** If the agent hits MAX_AI_CALLS without getting a final answer, return `reply: ""`. The handler converts this to "I couldn't answer that here. Please contact the Finance team."

7. **No conversation history:** This module doesn't implement multi-turn conversations. Each message starts fresh with just the user's current question.

