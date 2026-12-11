# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.  - UI: The page where users ask questions and see answers.
    - Server: Connects the website to the backend.
    - Handler: Takes the question and manages the process and errors.
    - Gemini Client: Sends questions to Gemini and gets answers, retries if it fails, and tracks token usage.
    - LangSmith: Tracks API calls and their cost.
    - .env: Keeps API keys safe.

     module 3a: 
    Architecture of FinnacleDesk is modular:
    - Chat Interface: To receive requests from employees.
    - handler.py: For processing user input messages.
    - mcp_runtime.py: For connecting to MCP tools and passing identity metadata.
    - server.py: To expose functions such as search_handbook and get_my_expense_claims.
    - CSV files: To store employee and expense claim information.

    module 3b: 
    It uses a privacy guard and LangGraph agent. Separate model and tool steps make execution modular, testable, and easier to control.

    module 6: We have evaluation scenarios, a runner, Gemini replies recording, and GitHub Actions CI. Each element provides a separation of test case definition, test execution, playback, and validation, making testing consistent and reliable.


2. 
     Gemini responses are taken from recordings, and expected outcomes are predetermined. Evaluations check for correct decision-making and rules enforcement, hallucinations, and consistency.

3. module 3a:
    Agent is not able to access the expense claims of other employees or select an employee ID.

    Compliance:
    - The tool takes no input from the model.
    - Identity is derived from request metadata trusted.
    - Claims are filtered based on authenticated employee ID.
    - Lack of identity results in an error.
    - Validation by Pydantic that the tool has no input fields.

    module 3b :
    It cannot access other employees' claims or exceed 4 AI calls. Code checks staff IDs before AI execution and limits calls through graph routing.

    module 4: 
    The AI system is not able to accept or deny any claim. The system is governed by strict policies of python (FIN-001, FIN-003, FIN-008).

    module 5: 
    The agent cannot auto-approve out-of-policy claims or forge manager decisions. Such claims are held in manager_review for human approval through HMAC-SHA256 signed links using data/approval.key. A guarded SQL UPDATE ensures only the first manager decision is recorded.




4. 
   If Gemini fails, it tries again 3 times with a short wait. If it still doesn't work, it shows a friendly error message instead of crashing.


5.
   Only the user's question and system instruction go to     Gemini. It should receive only the data needed to      answer, not API keys or unnecessary personal         information, to protect privacy.
    module 3a :
    The model processes the user’s query, information from the relevant handbook, tools’ descriptions, and required tools' results.
    All irrelevant information should be kept secret. The claims of other workers, API keys, and all unnecessary personal data have to be secured.
    Data minimization improves privacy and security.

6.
    module 3b : LangGraph StateGraph and TypedDict. The graph controls model-tool flow, while state tracks messages, steps, tokens, results, and call counts.

    module 4 :
    The Collection of Pairs (Vendor, Date) will be used to detect duplication effectively in average O(1) time.

    module 6: 
    It relies on HMAC-SHA256, constant-time comparison using hmac.compare_digest(), and atomic conditional SQL UPDATE. HMAC prevents link tampering, constant-time comparison reduces timing leaks, and checking the UPDATE's row count prevents race conditions and ensures only the first decision succeeds.

7.  The cost depends on how many input and output tokens Gemini uses. The
     response time depends on the API and network, and we measure it in seconds. Our app shows the actual token usage and time for each answer.


    module 3a: 
    This module does not offer an accurate cost or latency estimate.
    Cost will depend upon model used, token consumption, and API calls made.
    Latency will depend upon the model's response time, interaction between model and MCP, and data fetching process.
    Therefore, we must estimate token consumption, API cost, average response time, and p95 latency.

    module 3b :
    Depends on Gemini token usage and number of calls. Tool-based answers usually require 2 AI calls. A 4-call limit controls cost and latency. Exact cost and speed require measurement.


    module 4: Python rule checking is minimal. Gemini API cost and latency are dependent on receipt processing. Figures are not provided.

    module 6: 
    Replay mode: ₹0 and no Gemini API requests. Deterministic and rapid responses. Live costs and latency vary according to Gemini use.

8.
   I developed an MCP component named get_my_expense_claims for fetching one’s  own expense claims securely.

    Workflow for developing this MCP component
    - Understood the existing architecture.
    - Identified the requirements and corner cases.
    - Designed the implementation.
    - Developed the component in server.py.
    - Tested the functionality using automated tests.
    - Validated the employee-specific access and sorting.
    - Reviewed and committed the code.

    module 4: I built a receipt-based claim validation system using Gemini for receipt reading and Python rules for decisions, verified through automated tests.

    module 6: I added two receipt evaluation cases—normal meal approval and prompt-injection manager review—to YAML scenarios. I used Kiro, replay testing, pytest, and GitHub Actions CI to validate them.
