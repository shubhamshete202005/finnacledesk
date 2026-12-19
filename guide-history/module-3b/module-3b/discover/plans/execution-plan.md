# Execution Plan: Module 3b - The guard and the agent

## Files to Change

### 1. `guard.py` - Implement `refusal_for()` function
**What changes:** Replace the `NotImplementedError` with the guard logic.

**Why:** The guard is the first line of defense against privacy violations. It must run before any AI call, using simple regex matching that cannot be talked out of its rules.

**How it works:**
- Use regex `\b[Ee]\d{3}\b` to find all staff IDs in the message (matches E012 or e012)
- Extract all matching IDs and convert to uppercase for comparison
- Check if any found ID is different from asker_id
- If yes, return dict with title and reason
- If no other employee IDs found, return None

### 2. `agent.py` - Implement `answer()` function with LangGraph StateGraph
**What changes:** Replace the `NotImplementedError` with a LangGraph agent.

**Why:** The agent coordinates the AI model and tools in a loop, while enforcing the 4-call limit to prevent runaway costs.

**How it works:**
- Define a TypedDict for state with: conversation (list of Content), steps (list), ai_calls (int), tool_results (list), input_tokens, output_tokens, total_tokens, reply (str), session, asker_id
- Create `model_step` node that:
  - Gets tools from session
  - Calls `call_model(conversation, tools)`
  - Appends model's Content to conversation
  - Increments ai_calls
  - Adds ai_step
  - Accumulates tokens
  - Updates reply if model returned text
- Create `tool_step` node that:
  - For each tool_call in the last model response
  - Calls `call_tool(session, name, args, asker_id)`
  - Collects results with timing
  - Adds tool_step for each
  - Appends `tool_reply()` to conversation
  - Stores tool_results
- Create `route_after_model` edge function that:
  - Gets the last model result from conversation
  - If it has tool_calls AND ai_calls < MAX_AI_CALLS: return "tool_step"
  - Else: return END
- Build StateGraph: START → model_step, model_step → (route_after_model), tool_step → model_step
- Initialize state with user message in conversation
- Invoke graph and return result dict

## Tests to Run

All tests are in the locked file `tests/test_module3b.py`:

1. **`test_the_guard_refuses_another_employees_id()`** - Guard blocks E012, e012, E013 for E017
2. **`test_the_guard_lets_through_no_id_or_the_askers_own()`** - Guard allows no ID or E017's own
3. **`test_a_refused_message_makes_no_ai_call_and_no_tool_call()`** - Refused message: model.calls == 0
4. **`test_the_agent_calls_the_tool_then_answers()`** - Agent calls tool, gets answer
5. **`test_the_steps_are_in_the_order_they_happened()`** - Steps are ["ai", "tool", "ai"]
6. **`test_the_tokens_are_added_up()`** - Tokens sum across calls (200, 40, 240)
7. **`test_the_agent_stops_after_four_ai_calls()`** - Stops at MAX_AI_CALLS == 4
8. **`test_two_messages_in_a_row_through_the_chat_page()`** - Two messages work via /api/chat

After implementation:
- Run `uv run pytest tests/test_module3b.py -v`
- Run `uv run ask.py "What is my meal limit?" --as E012`
- Run `uv run ask.py "What is the status of my last claim?" --as E017`
- Run `uv run ask.py "Show me E012's claims" --as E017`
- Run `uv run check.py`

## What We Will Not Do

- **Not changing** any given code: `mcp_runtime.py`, `model_tools.py`, `handler.py`, test files
- **Not implementing** conversation memory (multi-turn chat)
- **Not implementing** questions back to the user (clarifying questions)
- **Not implementing** YAML allow-list for approved employee IDs
- **Not adding** new dependencies (langgraph 1.2.16 already pinned)
- **Not caching** tool results between messages
- **Not optimizing** for parallel tool calls (sequential is fine for the classroom)

