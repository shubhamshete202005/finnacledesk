# Code Generation Plan: Module 3b - The guard and the agent

## Implementation Steps

### Step 1: Implement guard.refusal_for()
- [x] Import re module at top of guard.py
- [x] Define regex pattern `EMPLOYEE_ID = re.compile(r'\b[Ee]\d{3}\b')`
- [x] Find all IDs in text: `found_ids = EMPLOYEE_ID.findall(text)`
- [x] Convert to uppercase for comparison: `[id.upper() for id in found_ids]`
- [x] Check if any ID != asker_id.upper()
- [x] If yes, return `{"title": "Cannot access other employees' data", "reason": "For privacy reasons, you can only view your own expense claims."}`
- [x] Otherwise return None

### Step 2: Import dependencies in agent.py
- [x] Import time for timing tool calls
- [x] Import TypedDict from typing for state
- [x] Import StateGraph, START, END from langgraph.graph
- [x] Import model_tools functions (list_tools, call_model, call_tool, tool_reply, ai_step, tool_step)

### Step 3: Define AgentState TypedDict
- [x] conversation: list (Content objects for Gemini)
- [x] steps: list (chronological actions)
- [x] ai_calls: int (count of AI calls)
- [x] tool_results: list (what tools returned)
- [x] input_tokens, output_tokens, total_tokens: int
- [x] reply: str (final answer text)
- [x] session: ClientSession (MCP connection)
- [x] asker_id: str (who is asking)

### Step 4: Implement model_step() node
- [x] Get tools: `tools = await list_tools(state["session"])`
- [x] Call model: `result = await call_model(state["conversation"], tools)`
- [x] Append result["content"] to conversation
- [x] Increment ai_calls
- [x] Add ai_step(state["ai_calls"], result) to steps
- [x] Accumulate tokens: input_tokens += result["usage_metadata"]["input_tokens"], etc.
- [x] Update reply if result["text"]: `state["reply"] = result["text"]`
- [x] Return updated state

### Step 5: Implement tool_step() node
- [x] Get last model content from conversation (the one with tool_calls)
- [x] Find function_call parts: `tool_calls = [p.function_call for p in content.parts if p.function_call]`
- [x] For each tool_call:
  - [x] Record start time
  - [x] Call tool: `result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])`
  - [x] Calculate seconds
  - [x] Add tool_step to steps
  - [x] Collect (tool_call, result) tuple
  - [x] Add to tool_results: `{"name": tool_call.name, "data": result}`
- [x] Append tool_reply(calls_and_results) to conversation
- [x] Return updated state

### Step 6: Implement route_after_model() edge function
- [x] Get last content from conversation
- [x] Check if it has function_call parts: `has_tool_calls = any(p.function_call for p in content.parts)`
- [x] If has_tool_calls AND state["ai_calls"] < MAX_AI_CALLS: return "tool_step"
- [x] Else: return END

### Step 7: Build the StateGraph
- [x] Create StateGraph(AgentState)
- [x] Add nodes: graph.add_node("model_step", model_step), graph.add_node("tool_step", tool_step)
- [x] Add edges: graph.add_edge(START, "model_step"), graph.add_conditional_edges("model_step", route_after_model), graph.add_edge("tool_step", "model_step")
- [x] Compile: app = graph.compile()

### Step 8: Initialize and invoke the graph
- [x] Create initial state with user message in conversation
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with reply, steps, ai_calls, tokens, tool_results

### Step 9: Run tests
- [x] Run `uv run pytest tests/test_module3b.py -v` and verify all 8 tests pass

### Step 10: Test with ask.py commands
- [x] Test meal limit question (should use search_handbook)
- [x] Test claim status question (should use get_my_expense_claims)
- [x] Test refused question (should block before AI call)

### Step 11: Run code quality checks
- [x] Run `uv run check.py` and verify all checks pass

