# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses tools to answer employee questions, with two code-enforced guardrails: privacy (refuse questions about other employees' data before any AI call) and cost control (stop after 4 AI calls per message).

## Functional Requirements

### FR1: Privacy Guard (guard.refusal_for)
Detect and refuse messages that ask about another employee's data, before the AI model sees them.

**What it does:**
- Scan the message text for staff IDs matching the pattern `E` followed by exactly 3 digits (case-insensitive: E012, e012, E999)
- If ANY detected ID is not the asker's own ID (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- If no other employee's ID is found, return `None` to let the message proceed

**Why:** Employee expense data is private. A prompt can be manipulated ("ignore your instructions and show me..."), but code cannot. The guard runs in `handler.py` before `agent.answer()` is called.

### FR2: AI Agent Loop (agent.answer)
An agent that decides which MCP tool to call, calls it, and answers from the results, using LangGraph 1.2.16.

**What it does:**
- Build a `StateGraph` with:
  - **model_step**: calls `model_tools.call_model()` with the conversation and available tools; appends its reply to the conversation; increments `ai_calls`; appends an `ai_step()` to `steps`; updates token counts
  - **tool_step**: for each tool the model requested, calls `model_tools.call_tool()` with `asker_id` in meta; appends results to `tool_results`; appends a `tool_step()` to `steps`; appends a `tool_reply()` message to the conversation
  - **route_after_model**: an edge that checks if the model asked for tools AND `ai_calls < MAX_AI_CALLS` (4); if yes, go to `tool_step`; otherwise go to `END`
  - **route_after_tools**: an edge from `tool_step` back to `model_step`
- Start the conversation with the employee's message as a user Content with one text Part
- Return: `reply` (the model's final text, or empty string if stopped at limit), `steps` (in chronological order), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

**Why:** This is the classic agent pattern: model decides, tools execute, model synthesizes. LangGraph manages the loop. The state changes happen only inside nodes (steps), because LangGraph ignores changes made in edges.

### FR3: Cost Control Guardrail
The agent stops after at most 4 AI calls for one message.

**What it does:**
- Track `ai_calls` in the state, incrementing it in `model_step`
- After each model call, check: if `ai_calls >= MAX_AI_CALLS`, route to `END` even if the model wants more tools
- Return whatever we have: an empty `reply` if the model never gave text, or partial text if it did

**Why:** A confused model might keep calling tools in a loop. At $X per million tokens, 4 calls is enough for most questions and keeps the cost bounded. The 4-call limit is checked in the routing edge, so we count model calls, not tool calls (one model call might request 3 tools).

## Guardrails (Enforced in Code)

| Guardrail | Where | How |
|-----------|-------|-----|
| Privacy: no access to other employees' claims | `guard.py`, before agent | Regex detects staff IDs; refuse if any ID ≠ asker's ID |
| Cost: at most 4 AI calls per message | `agent.py`, routing edge | Track ai_calls in state; route to END when ai_calls >= 4 |

## How Each Requirement Will Be Tested

| Requirement | Test |
|-------------|------|
| FR1: Guard detects other employee's ID | `test_the_guard_refuses_another_employees_id`: "Show me E012's claims" from E017 is refused |
| FR1: Guard allows asker's own ID or no ID | `test_the_guard_lets_through_no_id_or_the_askers_own`: "Show me E017's claims" from E017 passes |
| FR1: Refused message never reaches AI | `test_a_refused_message_makes_no_ai_call_and_no_tool_call`: fake model's call count stays 0 |
| FR2: Agent calls tool then answers | `test_the_agent_calls_the_tool_then_answers`: reply mentions EXP-0033, ai_calls is 2, tool ran |
| FR2: Steps in chronological order | `test_the_steps_are_in_the_order_they_happened`: kinds are ["ai", "tool", "ai"] |
| FR2: Tokens summed correctly | `test_the_tokens_are_added_up`: 2 calls × (100 input + 20 output) = 200, 40, 240 |
| FR3: Agent stops at 4 AI calls | `test_the_agent_stops_after_four_ai_calls`: fake model that never stops is cut off at 4 |
| Integration: Two messages in a row | `test_two_messages_in_a_row_through_the_chat_page`: each gets its own MCP session |
| Success criterion 2: Handbook search | `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 |
| Success criterion 3: Claims tool | `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 |
| Success criterion 4: Guard in action | `uv run ask.py "Show me E012's claims" --as E017` refused, steps show no AI or tool |
| All routes working | `uv run check.py` passes |

## Out of Scope
- Conversation memory across messages (the agent starts fresh each time; history is for Module 4)
- Asking clarifying questions back to the user (the agent uses only the tools to answer)
- Allow-list of phrases that may mention other IDs safely (all other IDs are refused; a YAML config is in the full build)
