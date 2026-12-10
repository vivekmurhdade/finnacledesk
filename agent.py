"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing_extensions import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """Agent state: conversation, tracking, and results."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str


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
    
    # Define steps as closures so they can access session and asker_id
    async def model_step(state: State, *args, **kwargs) -> State:
        """Call the AI model with available tools."""
        # Get available MCP tools
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], tools)
        
        # Append model's reply to conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call count
        state["ai_calls"] += 1
        
        # Add tokens
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Append step for tracking
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Update reply if model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    async def tool_node(state: State, *args, **kwargs) -> State:
        """Execute the tools the model requested."""
        # Get the last content (model's reply) from conversation
        last_content = state["conversation"][-1]
        
        # Extract tool calls
        tool_calls = [p.function_call for p in last_content.parts if p.function_call]
        
        # Execute each tool
        calls_and_results = []
        for tool_call in tool_calls:
            start = time.time()
            try:
                # Call the MCP tool
                result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)
            except Exception as e:
                # If tool fails, capture the exception
                result = e
            
            seconds = round(time.time() - start, 2)
            
            # Track the result
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": tool_call.name, "data": result})
            
            # Append step for tracking
            state["steps"].append(tool_step(tool_call.name, result, seconds))
            
            # Collect for tool_reply
            calls_and_results.append((tool_call, result))
        
        # Append tool reply message to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    def route_after_model(state: State) -> str:
        """Decide whether to call tools or end."""
        # Get the last content from conversation
        last_content = state["conversation"][-1]
        
        # Check if model requested tools
        tool_calls = [p.function_call for p in last_content.parts if p.function_call]
        
        # Route to tools if model asked for them AND we haven't hit the limit
        if tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools"
        else:
            return "end"
    
    # Build the graph
    graph = StateGraph(State)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edge from model
    graph.add_conditional_edges(
        "model",
        route_after_model,
        {"tools": "tools", "end": END}
    )
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Run the agent
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
