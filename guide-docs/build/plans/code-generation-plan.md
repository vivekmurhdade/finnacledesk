# Code Generation Plan - Module 3b

## Part 1: Guard (guard.py)

- [x] Import `re` for regex matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with case-insensitive flag
- [x] In `refusal_for(text, asker_id)`:
  - [x] Find all staff IDs in the text using `re.findall(pattern, text, re.IGNORECASE)`
  - [x] Convert asker_id to uppercase for comparison
  - [x] For each found ID (convert to uppercase): if it doesn't match asker_id, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
  - [x] If no non-matching IDs found, return `None`

## Part 2: Agent State (agent.py)

- [x] Import required types: `from typing_extensions import TypedDict`, `from langgraph.graph import StateGraph, END`
- [x] Import `time` for timing tool calls
- [x] Import `model_tools` functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `State` TypedDict with fields:
  - [x] `conversation`: list[types.Content]
  - [x] `steps`: list[dict]
  - [x] `ai_calls`: int
  - [x] `input_tokens`: int
  - [x] `output_tokens`: int
  - [x] `total_tokens`: int
  - [x] `tool_results`: list[dict]
  - [x] `reply`: str

## Part 3: Agent Steps (agent.py)

- [x] Define `async def model_step(state: State) -> State`:
  - [x] Get tools: `tools = await list_tools(session)` (session will be in closure)
  - [x] Call model: `result = await call_model(state["conversation"], tools)`
  - [x] Append result's content to conversation: `conversation.append(result["content"])`
  - [x] Increment ai_calls: `state["ai_calls"] += 1`
  - [x] Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
  - [x] Append ai_step: `state["steps"].append(ai_step(state["ai_calls"], result))`
  - [x] Update reply if model gave text: `if result["text"]: state["reply"] = result["text"]`
  - [x] Return updated state

- [x] Define `async def tool_step(state: State) -> State`:
  - [x] Get the last content (model's reply) from conversation: `last_content = state["conversation"][-1]`
  - [x] Get tool_calls from it: `tool_calls = [p.function_call for p in last_content.parts if p.function_call]`
  - [x] For each tool_call:
    - [x] Record start time: `start = time.time()`
    - [x] Try calling tool: `result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)`
    - [x] On exception: `result = exception`
    - [x] Record timing: `seconds = round(time.time() - start, 2)`
    - [x] Append to tool_results: `state["tool_results"].append({"name": tool_call.name, "data": result})`
    - [x] Append tool_step: `state["steps"].append(tool_step(tool_call.name, result, seconds))`
    - [x] Collect (tool_call, result) for tool_reply
  - [x] Append tool_reply message to conversation: `state["conversation"].append(tool_reply(calls_and_results))`
  - [x] Return updated state

## Part 4: Agent Routing (agent.py)

- [x] Define `def route_after_model(state: State) -> str`:
  - [x] Get the last content from conversation
  - [x] Check if it has tool_calls: `tool_calls = [p.function_call for p in last_content.parts if p.function_call]`
  - [x] If `tool_calls and state["ai_calls"] < MAX_AI_CALLS`: return `"tools"`
  - [x] Else: return `"end"`

## Part 5: Agent Graph (agent.py)

- [x] In `answer(session, text, asker_id)`:
  - [x] Store session and asker_id in closure scope (for step functions to access)
  - [x] Create initial state with:
    - [x] `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] Empty lists for `steps` and `tool_results`
    - [x] Zero counters: `ai_calls=0`, `input_tokens=0`, `output_tokens=0`, `total_tokens=0`
    - [x] Empty string for `reply`
  - [x] Build graph:
    - [x] `graph = StateGraph(State)`
    - [x] `graph.add_node("model", model_step)`
    - [x] `graph.add_node("tools", tool_step)`
    - [x] `graph.set_entry_point("model")`
    - [x] `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", "end": END})`
    - [x] `graph.add_edge("tools", "model")`
  - [x] Compile: `app = graph.compile()`
  - [x] Invoke: `final_state = await app.ainvoke(initial_state)`
  - [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from final_state

## Part 6: Testing

- [x] Run `uv run pytest tests/test_module3b.py -v` after completing both files
- [x] Fix any failures before moving to manual tests
- [x] Run manual success criteria (ask.py commands and check.py)
