"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """The agent's state as it loops through model and tool calls."""
    conversation: list  # Content objects for Gemini
    steps: list  # chronological actions (ai_step, tool_step)
    ai_calls: int  # count of AI calls
    tool_results: list  # what tools returned: [{"name": str, "data": any}]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str  # final answer text
    session: ClientSession  # MCP connection
    asker_id: str  # who is asking


async def model_step_node(state: AgentState) -> AgentState:
    """Call the AI model. It decides what to do: answer directly or request tools."""
    # Get available tools from MCP server
    tools = await list_tools(state["session"])
    
    # Call the model with the conversation so far
    result = await call_model(state["conversation"], tools)
    
    # Append the model's own reply to conversation (Gemini 3 needs this)
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add step showing what we did
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate tokens
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Update reply if model returned text (the final answer)
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step_node(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Get the last content from conversation (the model's reply with tool requests)
    last_content = state["conversation"][-1]
    
    # Find all tool calls in that content
    tool_calls = [p.function_call for p in last_content.parts if p.function_call]
    
    # Execute each tool
    calls_and_results = []
    for tool_call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Add step showing what we did
        state["steps"].append(make_tool_step(tool_call.name, result, seconds))
        
        # Collect for tool_reply
        calls_and_results.append((tool_call, result))
        
        # Store tool result
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": tool_call.name, "data": result})
    
    # Append tool results to conversation for Gemini
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step: tool execution or end."""
    # Get the last content from conversation (the model's latest reply)
    last_content = state["conversation"][-1]
    
    # Check if it has tool calls
    has_tool_calls = any(p.function_call for p in last_content.parts if p.function_call)
    
    # Route to tool step if model wants tools AND we haven't hit the limit
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tool_step"
    
    # Otherwise end (model gave final answer or we hit the call limit)
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step_node)
    graph.add_node("tool_step", tool_step_node)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state with the user's message
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "session": session,
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

