# Requirement Verification Questions - Module 3b

## Q1: Staff ID pattern matching
When detecting staff IDs in a message, which approach should the guard use?

**A.** Match the exact pattern `E` followed by exactly 3 digits, case-insensitive (e.g., E012, e012, E999)  
**B.** Match `E` followed by 2 or more digits, case-insensitive (e.g., E12, E012, E0012)  
**C.** Match `E` followed by any number of digits, only uppercase  
**D.** Other (please describe)

**Recommended:** A - The employee CSV shows all IDs follow E### format (3 digits), and the test uses E012/e012. This is specific enough to avoid false positives.

[Answer]: A

---

## Q2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's and E013's claims"), what should the guard do?

**A.** Refuse if ANY mentioned ID is not the asker's  
**B.** Refuse only if ALL mentioned IDs are not the asker's  
**C.** Allow it if at least one ID matches the asker's  
**D.** Other (please describe)

**Recommended:** A - Stricter privacy: if the message mentions even one other employee's ID, refuse it. This prevents "What about E012's claims and mine?" type of questions.

[Answer]: A

---

## Q3: Refusal message wording
What should the refusal title and reason say to the employee?

**A.** Title: "Access denied", Reason: "You can only view your own expense claims."  
**B.** Title: "Privacy policy", Reason: "Questions about other employees' data are not allowed."  
**C.** Title: "Not permitted", Reason: "You cannot ask about another employee's information."  
**D.** Other (please describe)

**Recommended:** A - Clear and direct. The word "access" is familiar in systems, and the reason tells them exactly what they can do instead.

[Answer]: A

---

## Q4: Agent behavior when hitting the 4-call limit
If the agent reaches 4 AI calls without getting a final answer, what should it return?

**A.** An empty reply `""` with the 4 steps it did complete  
**B.** A message like "I couldn't complete this. Please contact Finance." with the steps  
**C.** The last partial text from the model (even if it's not a real answer) with the steps  
**D.** Other (please describe)

**Recommended:** A - The test expects `reply` to be empty when stopped at the limit, and `handler.py` already has a fallback that shows "I couldn't answer that here. Please contact the Finance team." when the reply is empty. The steps show what happened.

[Answer]: A

---

## Q5: State management in the agent
What fields should the agent's state TypedDict track?

**A.** conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)  
**B.** Only conversation and reply; compute everything else at the end  
**C.** conversation, reply, ai_calls; derive steps from conversation  
**D.** Other (please describe)

**Recommended:** A - The return value needs reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results. Tracking them in state as we go is cleaner than trying to reconstruct at the end.

[Answer]: A

---

## Q6: LangGraph edge routing logic
After the model step, when should the edge route to the tool step vs END?

**A.** Route to tools if model asked for tools AND ai_calls < MAX_AI_CALLS; otherwise END  
**B.** Route to tools only if model asked for tools (ignore ai_calls limit in the edge)  
**C.** Route to tools if ai_calls < MAX_AI_CALLS, regardless of whether model asked for tools  
**D.** Other (please describe)

**Recommended:** A - The agent must stop after 4 AI calls (not tool calls). Check both conditions: does the model want tools, and have we used fewer than 4 AI calls? The model step increments ai_calls, so checking `< MAX_AI_CALLS` after the step means "can we do another round?"

[Answer]: A

---

## Assumptions

1. **Case-insensitive matching:** Staff IDs can be typed as E012 or e012; both should be detected.
2. **Exact ID match for the asker:** `guard.refusal_for("Show me e017's claims", "E017")` should NOT refuse, even though the case differs.
3. **LangGraph 1.2.16 API:** Use `StateGraph`, `add_node`, `add_edge`, `add_conditional_edges`, and `compile()` as documented for version 1.2.16.
4. **Tool results format:** `tool_results` is a list of `{"name": tool_name, "data": result}` for handler's citation logic.
5. **No conversation memory yet:** The agent starts fresh with only the user's current message; history is for a future module.
6. **Steps must be in order:** Append to the `steps` list inside each node as work happens, so they stay chronological.
