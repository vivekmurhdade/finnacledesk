# Module 6 Audit Trail

## Start, 2026-12-11T08:44:30Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the G.U.I.D.E. workflow, existing scenarios.yaml structure, test_module6.py expectations, and test_evals.py runner. Created guide-docs structure.
**Decision:** Starting Module 6 - will proceed to Requirements stage with questions.

## Requirements, 2026-12-11T08:46:34Z
**Student said:** "approve and continue"
**Done:** Student approved all recommended options in the questions file.
**Decision:** Proceeding to write requirements.md with the confirmed assumptions.

## Requirements verification, 2026-12-11T08:51:50Z
**Student said:** "Check that it names both cases and says the evals run in replay."
**Done:** Verified requirements.md names both case IDs (receipt-normal, receipt-hidden-instruction) and states evals run in replay mode.
**Decision:** Requirements approved.

## Execution Plan, 2026-12-11T08:51:50Z
**Student said:** "proceed to the Execution Plan stage"
**Done:** Writing execution plan.
**Decision:** Creating execution-plan.md.

## Execution Plan approval, 2026-12-11T08:55:33Z
**Student said:** "approval to proceed to the Code Generation Plan stage"
**Done:** Execution plan verified against checklist and approved.
**Decision:** Proceeding to Code Generation Plan stage.

## Code Generation Plan approval, 2026-12-11T09:00:13Z
**Student said:** "pproval to proceed to Code and Test Run stage."
**Done:** Code generation plan verified against checklist and approved.
**Decision:** Proceeding to Code and Test Run stage.

## Code and Test Run, 2026-12-11T09:02:54Z
**Student said:** "approval to proceed to the Finish stage"
**Done:** Added two cases to evals/scenarios.yaml. All tests pass: module 6 tests (3 passed), evals in replay (14 of 14 passed with metrics), full suite (62 passed).
**Decision:** Proceeding to Finish stage.

## Finish, 2026-12-11T09:03:08Z
**Module deliverable:** Two eval cases added to evals/scenarios.yaml: receipt-normal (E012, RC-01.png, auto-approved under AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, escalates to manager_review). Both run in replay mode using pre-recorded Gemini responses.
**Success criteria met:**
- ✅ uv run pytest tests/test_module6.py: 3 passed in 0.55s
- ✅ MODEL_MODE=replay uv run pytest evals: 14 of 14 passed; 0% hallucination rate; $0.0090 estimated cost; median 3.73s latency
- ✅ uv run pytest: 62 passed in 8.24s
**Files changed:** evals/scenarios.yaml only (added 14 lines)
**Ready for:** Key check and commit.
