# Execution Plan - Module 3b

## Overview
This module adds two functions: a privacy guard that refuses questions about other employees' data, and an AI agent loop that uses tools to answer. Both enforce their rules in code, not prompts.

## Files to Change

### 1. guard.py
**What:** Fill in `refusal_for(text, asker_id)`

**How:**
- Use a regex to find all staff IDs in the text: `r'\bE\d{3}\b'` with `re.IGNORECASE`
- Compare each found ID to `asker_id` (case-insensitive)
- If any ID doesn't match, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- If all IDs match the asker (or no IDs found), return `None`

**Why:** This runs before the agent, so refused messages never reach the AI model or any tool.

### 2. agent.py
**What:** Fill in `answer(session, text, asker_id)`

**How:**
- Import `langgraph.graph` (`StateGraph`, `END`) and `typing_extensions.TypedDict`
- Define a `State` TypedDict with: `conversation` (list of `types.Content`), `steps` (list of dict), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list of dict), `reply` (str)
- Build a `StateGraph[State]` with:
  - **model_step(state)**: gets tools with `await list_tools(session)`, calls `await call_model(state["conversation"], tools)`, appends result's content to conversation, increments ai_calls, adds tokens, appends `ai_step()` to steps, updates reply if model gave text; returns updated state
  - **tool_step(state)**: for each tool_call from the last model reply, calls `await call_tool(session, name, args, asker_id)`, appends `{"name": name, "data": result}` to tool_results, appends `tool_step()` to steps; appends `tool_reply(calls_and_results)` to conversation; returns updated state
  - **route_after_model(state)**: if last content has tool_calls AND `state["ai_calls"] < MAX_AI_CALLS`, return `"tools"`; else return `"end"`
- Add edges: START → model_step, model_step → (conditional: tools or END), tool_step → model_step
- Compile the graph, invoke with initial state (conversation starts with user's message), return the final state's fields

**Why:** LangGraph manages the loop. State changes in nodes (steps) are preserved; changes in edges are ignored. This is the standard agent pattern: model decides, tools execute, model synthesizes.

## Order of Work

1. **guard.py** first: it's simpler (one function, regex matching) and has no dependencies on the agent
2. **agent.py** second: depends on understanding LangGraph's StateGraph API
3. Run tests after each file to catch issues early

## Test Strategy

**Unit tests (tests/test_module3b.py):**
- Guard: 2 tests for refusing/allowing messages, 1 test that refused messages never reach the model
- Agent: 4 tests for the loop (tool calling, step order, token counting, 4-call limit)
- Integration: 1 test for two messages in a row through the chat route

**Manual tests (success criteria):**
- `ask.py "What is my meal limit?" --as E012`: should cite FIN-001 (handbook search works)
- `ask.py "What is the status of my last claim?" --as E017`: should mention EXP-0033 (claims tool works)
- `ask.py "Show me E012's claims" --as E017`: should refuse with no AI or tool call in steps
- `check.py`: all routes and env settings working

**Why this order:** Unit tests catch logic errors, manual tests prove the full flow works.

## What We Will Not Build

- **Conversation memory:** The agent starts fresh with each message; conversation history across messages is Module 4
- **Clarifying questions:** The agent uses only the tools; asking the user back is a future enhancement
- **Allow-list for safe phrases:** A YAML config that lets certain phrases (like "What's the policy for E-grade employees?") through even though they contain E### patterns; this is in the full build, not this module
- **Logging or analytics:** Just the basic LangSmith tracing that `call_model()` already does
- **Custom error messages per tool failure:** Tool errors get a generic "failed" step; detailed error handling is polish for later

## Dependencies

- `langgraph==1.2.16` (already in pyproject.toml)
- `google-genai` (already installed, used by model_tools.py)
- Python 3.12+ with `typing_extensions.TypedDict` (already the project's requirement)

## Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| State changes in edges are ignored by LangGraph | Do all state updates inside nodes (steps); edges only return a string for routing |
| Async context: session needs await | Mark all step functions as `async def`; LangGraph supports async nodes |
| Regex false positives (e.g., "E123" in an expense code) | Use `\b` word boundaries: `\bE\d{3}\b` only matches E### as a separate word |
| ai_calls vs tool_calls confusion | Count model calls, not tool calls: increment ai_calls in model_step, check it in routing |
