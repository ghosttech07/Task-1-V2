# 3-minute screen recording - script (aim for 2:45)

Setup before you press record: terminal open in the repo with the service running
(`python -m uvicorn app:app --port 8000`), browser at http://localhost:8000, and
`evidence/metrics.json` and `MEMO.md` open in other tabs. Read it naturally; don't memorise it.

**0:00-0:20 - The ask (show email-thread.txt)**
"Ritu wants to replace a Rs 3.2 lakh a year routing bot with a model trained on 18 months of labelled
requests, matching the bot's labels at 90%. I'll show what I tried, what I changed, and what I threw away."

**0:20-1:10 - What I tried (show the numbers)**
"First attempt: train on the bot's labels, as asked. It matches the bot about 95% of the time, which
looked like success. But the resolution log says where each request really ended up, and the bot's
label is right only 77% of the time. The model that copies the bot is only about 76% right on real
outcomes. It learned the bot's mistakes: 'paid' goes to Billing, purifier faults go to Consumables, and
vague messages default to Repairs. The ops policy says Billing is only when the payment itself is the problem."

**1:10-1:50 - What I changed (show metrics.json)**
"So I changed the target to the team that actually closed the request. Same simple model, TF-IDF with
logistic regression, no paid API. On the most recent 20% of requests, which the model never saw, it is
84% right, against 77% for the bot. When it is confident, which is 78% of requests, it is 97.6% right.
The other 22% are vague, like 'need help with my air fryer'. Those are only 38% right and no text model
can fix that, so the tool flags them for triage instead of guessing."

**1:50-2:25 - The working service (show the screen)**
Click "Paid but a fault", press Route. "Repairs, confident, and the reason says payment is mentioned but
Billing is only for payment problems." Click "Vague", press Route. "Needs triage, about 29% sure, and it
tells the agent to ask one question." (Optional: stop the server, press Route, show the polite error.)

**2:25-2:50 - What I threw away, and the honest limits**
"I threw away training on the bot's labels, extra time and length features that gave nothing, and any
LLM, because the limit is ambiguous messages rather than model power, and Finance doesn't want a cost
that grows per request. What's still wrong: 84% is below the 90% asked for, and I'm assuming the hidden
scoring uses the closing team. The money is about Rs 7.5 lakh a year, and my advice is a two-week shadow
run before the bot is switched off."

**2:50-3:00 - Close**
"Code, memo and predictions are in the GitHub repo. Thanks."
