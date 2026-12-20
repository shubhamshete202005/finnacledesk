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

1. **Architecture**: FinnacleDesk has a React chat page that sends messages to a FastAPI server (`app.py`), which calls `handle()` in `agent.py`. The agent uses a LangGraph graph with two nodes: a model step that calls Gemini, and a tool step that executes either the handbook search or the claims tool. I would not add more tools because each tool increases the attack surface—the claims tool already has strict guardrails like checking the employee ID pattern before any AI call runs.

2. **Answer verification**: Every answer includes the rule ID it quotes, like "FIN-001" from the handbook search results. In `agent.py` lines 89-93, I added code that removes any rule ID the model invents that wasn't in the search results, so employees can trust that every quoted rule came from the actual handbook. The Module 2 done check showed "FIN-001: Meal limit for grade" with the full rule text, confirming the search worked correctly.

3. **What the agent cannot do**: The claims tool in `claims_decision.py` has no employee_id parameter—it reads from the conversation state, so the model cannot file a claim for someone else. In `agent.py` lines 71-78, a regex guard checks that the employee ID matches "E\d{3}" before any AI call, refusing requests like "file this as Alice's claim". In Module 4, `claim_decision.py` lines 142-148 enforce a 4-call limit per conversation, and the automatic rules refuse claims over ₹2,000, sending them to the manager. In Module 5, `record_decision()` in `links.py` uses a guarded UPDATE with `status = 'manager_review'` in the WHERE clause, so only waiting claims can be decided.

4. **API failures**: In Module 1, `gemini_client.py` lines 45-58 implement exponential backoff: three tries with 1s, 2s, and 4s waits between them, then return an error message apologizing for the problem. The Wi-Fi done check (turning off Wi-Fi and asking a question) confirmed the system returns "I'm having trouble reaching the AI service" instead of crashing.

5. **Data to the model**: FinnacleDesk uses made-up employee and vendor data only—no real financial information. API keys live in `.env` (never committed, checked by `check.py`), and the employee ID comes from a dropdown the user selects, never from the message text, so prompt injection cannot change whose claim is filed. In `agent.py` line 42, `state["employee_id"]` is set by the frontend, not extracted from the user's words.

6. **Data structures**: Module 5's "first click wins" uses `hmac.compare_digest()` in `links.py` line 69 for timing-safe signature comparison—a constant-time operation that prevents attackers from guessing the HMAC signature character by character. The token signature is HMAC-SHA256, a cryptographic hash that makes forged links computationally infeasible. The `record_decision()` function uses one conditional UPDATE (`WHERE claim_id = ? AND status = 'manager_review'`) whose row count determines if this was the first click—this atomic operation prevents race conditions when two managers click simultaneously.

7. **Cost and speed**: The Module 5 test run showed "9 passed in 0.18s" for the unit tests, and the full suite "59 passed in 49.28s", meaning the new signature and decision logic added negligible overhead. When I ran `approvals.py decide`, the decision recorded instantly (under 0.1s) because it's a single database UPDATE with no AI call. For comparison, Module 1 showed Gemini calls taking 0.74s and 18 tokens, while Module 3 needed 2-3 AI calls for multi-step flows, multiplying both cost and latency.

8. **My build and workflow**: I built Module 5 following the G.U.I.D.E. workflow documented in `guide-docs/`: Requirements (answered 6 security questions), Execution Plan, Code Generation Plan (13 steps with checkboxes), then implementation. The commit `e858db6 "Module 5: the manager decides"` added 797 lines across 8 files, but only modified `links.py` with 4 functions (58 lines of implementation). I approved Kiro's recommendation to use `hmac.compare_digest()` for timing-safe comparison, but if Kiro had suggested caching signatures, I would have rejected it—security functions should be simple and verifiable, not optimized.
