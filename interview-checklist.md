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

1.FinnacleDesk is divided into different parts so that each part has its own job. The chat page takes the user's message, handler.py handles it, the AI decides what needs to be done, and the MCP server runs the required tool. I think keeping these parts separate makes the project easier to understand, manage and test.

2. I don't completely trust whatever answer the AI gives. The system searches the employee handbook and uses the information it finds to answer the question. It also checks the rule IDs so that the AI cannot just make up a policy reference. This helps make the answers more reliable.

3. The agent should not be able to see another employee's claims or make important decisions on its own. In Module 3a, I worked on the claims tool, which gets the employee ID from trusted metadata instead of asking the AI to provide it. In Module 3b, I added a check to refuse requests about another employee and a limit of four AI calls. Modules 4 and 5 handle claim decisions and manager approvals.

4. If the API does not respond, the system tries again instead of failing immediately. It makes up to three attempts and increases the waiting time after each failure. If it still doesn't work, the user gets an apology message. I also tested this by checking what happens when the internet connection is unavailable.

5.For this project, I used made-up employee and expense data instead of real personal information. The API keys are stored in the .env file, so they are not directly written into the code. Also, the employee ID is passed through trusted request metadata, not taken from the user's chat message. I think this is important because users should not be able to access someone else's information just by typing their ID.

6.There are a few different ones used in the project. For example, Module 3b uses LangGraph to control how the AI and tools work together, with a limit of four AI calls. In Module 4, I used a set to check duplicate claims using the vendor name and date. Module 5 uses a conditional database update so that once a manager makes a decision, another click cannot change it.

7.The cost and time depend on how many AI calls are needed to answer a question. A simple question might need just one call, but if a tool is involved, it can take two or three calls because the AI has to request the tool and then explain the result. I can check the actual tokens, response time and cost using the information shown under the reply and in LangSmith.

8.I worked on FinnacleDesk module by module and tested each part along the way. In Module 3a, I worked on the employee claims tool. In Module 4, I worked on the claim decision logic, and in Module 5, I worked on signed approval links and making sure only the first manager decision is saved. I followed the project instructions, used Kiro for guidance and ran tests to check that everything was working.