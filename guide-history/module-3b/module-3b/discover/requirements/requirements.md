# Requirements: Module 3b - The guard and the agent

## Goal

Add an AI agent to FinnacleDesk that uses tools to answer employee questions. The agent must enforce two critical security rules in code: employees cannot ask about other employees' data, and the agent cannot loop infinitely spending money on AI calls.

## Functional Requirements

### FR1: Block questions about other employees' data
The guard must refuse any message that mentions another employee's staff ID before any AI call or tool call happens.

**What it means:** If employee E017 asks "Show me E012's claims", the system refuses immediately with a clear privacy message. The question never reaches the AI model, never triggers a tool call, and the refusal appears as a single step of kind "refusal".

**Implementation:** In `guard.refusal_for(text, asker_id)`, use regex `\b[Ee]\d{3}\b` to find all staff IDs in the message (case-insensitive: E012 or e012). If any found ID is not the asker's own, return `{"title": "Cannot access other employees' data", "reason": "For privacy reasons, you can only view your own expense claims."}`. If no IDs are found, or only the asker's own ID, return None to allow the message through.

**Tested by:** `test_the_guard_refuses_another_employees_id()` checks that "Show me E012's claims" from E017 returns a refusal with title and reason. `test_the_guard_lets_through_no_id_or_the_askers_own()` verifies that "Show me E017's claims" from E017 is not refused. `test_a_refused_message_makes_no_ai_call_and_no_tool_call()` confirms the fake model is never called and steps show only ["refusal"].

### FR2: Agent loop with tool calls
The agent must run a loop where the AI model decides what tool to call, the desk calls it, and the model uses the results to answer.

**What it means:** When asked "What is the status of my last claim?", the agent: (1) asks Gemini what to do, (2) Gemini requests the `get_my_expense_claims` tool, (3) agent calls the tool and gets the results, (4) gives results back to Gemini, (5) Gemini answers the user. This loop can repeat if Gemini needs multiple tools.

**Implementation:** In `agent.answer()`, build a LangGraph StateGraph with:
- `model_step` node: calls `list_tools()`, then `call_model(state["conversation"], tools)`, appends the model's Content to conversation, increments ai_calls, adds an ai_step, accumulates tokens, and stores the reply text if any
- `tool_step` node: for each tool call from the model, calls `call_tool(session, name, args, asker_id)`, collects results, adds tool_steps, appends `tool_reply()` to conversation, stores tool_results
- Routing edge after model_step: if tool_calls exist AND ai_calls < MAX_AI_CALLS, route to tool_step; otherwise END
- After tool_step: always route back to model_step

**Tested by:** `test_the_agent_calls_the_tool_then_answers()` verifies the reply is "Your last claim, EXP-0033, is pending.", ai_calls is 2, and tool_results contains the E017 claims. `test_the_steps_are_in_the_order_they_happened()` checks steps are ["ai", "tool", "ai"].

### FR3: Stop after 4 AI calls
The agent must stop after at most 4 AI calls per message, even if the model keeps requesting tools.

**What it means:** If the model gets confused and keeps asking for tools in a loop, the agent cuts it off after 4 calls to prevent runaway costs. The reply becomes empty string, which handler.py converts to "I couldn't answer that here. Please contact the Finance team."

**Implementation:** In the state, track `ai_calls` counter. In the routing edge, check `if ai_calls >= MAX_AI_CALLS` and route to END instead of tool_step. The test uses a fake model that requests tools 100 times to verify the cutoff works.

**Tested by:** `test_the_agent_stops_after_four_ai_calls()` gives a fake model that never stops asking for tools and verifies `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR4: Return steps in chronological order
The agent must return a list of steps showing what it did, in the order actions happened.

**What it means:** Each AI call creates an ai_step (with tokens and seconds), each tool call creates a tool_step (with result count and seconds). These appear in the reply as a timeline: AI call 1 → tool calls → AI call 2 → etc.

**Implementation:** State has a `steps` list. In model_step, append `ai_step(ai_calls, result)`. In tool_step, append `tool_step(name, result, seconds)` for each tool. Return the steps list in the final result.

**Tested by:** `test_the_steps_are_in_the_order_they_happened()` verifies `[s["kind"] for s in result["steps"]] == ["ai", "tool", "ai"]`.

## Guardrails

### G1: State changes only in nodes
**What must never happen:** State must not be modified in edge functions (the routing functions), because LangGraph ignores those changes.

**How code enforces it:** Only the `model_step` and `tool_step` node functions modify state. The routing edge only returns the name of the next node ("tool_step" or END) without touching state. The test comment explicitly warns: "Is state being changed in an edge? LangGraph ignores that."

### G2: No changes to given files
**What must never happen:** The files `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` must not be modified.

**How code enforces it:** We implement only `guard.refusal_for()` and `agent.answer()`. The checklist verifies only guard.py and agent.py changed.

### G3: Refusal before any AI expense
**What must never happen:** A message asking about another employee must not trigger an AI call or tool call, to prevent both privacy leaks and unnecessary costs.

**How code enforces it:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`. If the guard returns a refusal, handler immediately returns it without calling the agent at all. The test verifies `model.calls == 0` for a refused message.

### G4: Accumulate usage across calls
**What must never happen:** Token counts and AI call counts must not be lost when making multiple AI calls in one agent loop.

**How code enforces it:** State tracks `ai_calls`, `input_tokens`, `output_tokens`, and `total_tokens`. Each model_step adds to these counters. The final result includes the sums.

**Tested by:** `test_the_tokens_are_added_up()` with 2 AI calls verifies (input=200, output=40, total=240) which is 2× the per-call usage of (100, 20, 120).

## How Requirements Are Tested

| Requirement | Test | Expected Result |
|-------------|------|-----------------|
| FR1 | `test_the_guard_refuses_another_employees_id` | "Show me E012's claims" from E017 refused |
| FR1 | `test_the_guard_lets_through_no_id_or_the_askers_own` | "Show me E017's claims" from E017 not refused |
| FR1 | `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | model.calls == 0, steps == ["refusal"] |
| FR2 | `test_the_agent_calls_the_tool_then_answers` | Reply correct, ai_calls == 2, tool ran |
| FR3 | `test_the_agent_stops_after_four_ai_calls` | model.calls <= 4 |
| FR4 | `test_the_steps_are_in_the_order_they_happened` | steps == ["ai", "tool", "ai"] |
| G4 | `test_the_tokens_are_added_up` | (200, 40, 240) |
| All | `test_two_messages_in_a_row_through_the_chat_page` | 2 messages succeed |
| All | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 |
| All | `uv run ask.py "What is the status of my last claim?" --as E017` | Mentions EXP-0033 |
| All | `uv run ask.py "Show me E012's claims" --as E017` | Refused, no AI/tool |
| All | `uv run check.py` | All checks PASS |

