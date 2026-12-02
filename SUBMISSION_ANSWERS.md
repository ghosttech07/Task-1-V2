# Submission form - paste-ready answers

Fill the TODO items yourself: hours, AI cost, recording link, Drive link. Everything else is ready.

## 1. What did you build, and what business outcome does it move?
A routing model for Kestrel service requests (TF-IDF + logistic regression, runs locally, no API key), with a JSON endpoint (POST /route) and a one-screen UI showing the team, confidence and plain-English reasons. Requests under 90% confidence are marked "needs triage".
Number: 84% of requests go to the right team, against 77% for the current bot.
Money: about Rs 7.5 lakh a year = Rs 4.3 lakh fewer misrouting costs (Rs 305 per transfer x 1.4 transfers + Rs 260 extra contact = about Rs 565 per misroute, about 8,658 requests a year) + the Rs 3.2 lakh bot licence. Run cost per request is zero.

## 2. What score do you expect on the hidden outcomes, on which metric, and why?
About 84% accuracy (likely range 83-86%), measured against the team that actually closed each request (final_team). Accuracy, because each request has exactly one correct team and the seven teams are of fairly similar size, so there is no rare class to hide behind.
Estimated two ways: 4 time-ordered expanding-window folds (84.8, 83.5, 86.4, 83.4%; mean 84.5%) and a final holdout of the most recent 20% (2,165 requests): 84.3%.
If the hidden score is instead measured against the bot's labels I'd expect about 78%, because I deliberately do not copy the bot. The test set is Jul-Sep 2026 and I can't see drift, hence the range.

## 3. How do you know it works?
Sample: 10,822 labelled requests; the most recent 2,165 were held back and never trained on. Error rate 15.7% overall. Confident predictions (90% or more, 78% of requests) are 97.6% right; the remaining 22% are only 38% right. Per-team recall is 81-89%, with no team collapsing. The cases it gets wrong are vague messages ("complaint about air fryer, please call back", "need help with my machine"): identical wording ended up in several different teams in the history, so no model can do better from the text. The confusion matrix and metrics are in evidence/. I also ran the service from a fresh clone in a clean virtual environment and used the screen in a browser.

## 4. Did you change, narrow, or push back on the client's ask?
Yes, at the start, after comparing the bot's labels with the resolution log. Ritu asked for a model that matches the bot's labels at 90%+. I did not do that: the bot's label equals the final team only 77.2% of the time, so a copy would reproduce its mistakes (a 95% copy is only about 76% right on real outcomes). The ops policy (section 3) also contradicts the bot on "I paid" requests. I trained on the closing team instead, narrowed the promise to "about 97% on clear requests, vague ones flagged for triage", and told her 90% on everything is not reachable. I also advised a two-week shadow run before the bot is switched off.

## 5. What is wrong with what you are handing us?
- 84% overall is below the 90% requested.
- I assume the hidden outcomes are the closing team; if they are the bot's labels my score drops to about 78%.
- The closing team is itself a human decision and may contain errors.
- predictions.csv gives a best guess even for low-confidence rows, as the format requires; about 23% of them are weak guesses.
- The rupee figure assumes holdout accuracy holds in production and that triage doesn't change cost. The hosting cost (under Rs 1,000/month) is my guess, not measured.
- The "reasons" are the model's top-weighted words, not causal explanations, and can look odd on unusual input.
- No authentication, logging, rate limiting or automated API tests. The screen handles one request at a time.
- Zoho garbled characters are handled by stripping non-ASCII characters; the unconverted UTC timestamps are not used at all.
- My first clean install pulled a newer scikit-learn than the one I trained with and warned; I caught it in the clean-install test and fixed it by pinning versions.

## 6. What did you deliberately leave out, and why?
LLMs and embeddings: the error is ambiguity in the messages (word-only, word+character and extra time/length features all landed within about 1 point), and Finance explicitly doesn't want a cost that grows per request. Authentication, a database and an automated retraining pipeline: not needed to decide whether to replace the bot. I also did not publish the customer data (policy section 10): the training and test CSVs and the error file are git-ignored, and only predictions and the model's word weights are in the repo.

## 7. Anything you built or found that nobody asked for?
(a) Real workload by team for Ritu's headcount planning: Repairs about 169 a month, Installs & Demo 106, Returns 103, Product Advice 93, Warranty 92, Billing 88, Filters 71. The bot's queues overstate Repairs (209), Billing (110) and Filters (97).
(b) The bot is essentially a keyword rule (reproducible to 95% from text) with predictable errors.
(c) Policy section 10 forbids publishing customer data, which shaped what goes in the repo.
(d) A triage flag with a suggested clarifying question.

## 8. What did you use AI for?
Claude Code (Claude Opus 5.5 and Sonnet 5.5) did the data exploration, model code, API, screen (following a UI/UX skill's guidance), memo and drafts; I reviewed and decided. It helped most on quick baselines, error analysis, and spotting the gap between the bot's labels and real outcomes. It cost me time with an over-broad process kill and an unpinned-dependency problem, both caught and fixed. Thrown away: training on the bot's labels (looks 95% good, is wrong) and extra time/length features (no gain).
Cost: TODO
Recording: TODO (paste link)

## 9. Public Google Drive link
TODO (upload the memo as PDF/Doc and the recording; set sharing to "Anyone with the link").

## 10. Monday handover - three things
1. The target is the team that closed the request, not the bot's label. Never "improve" the match with the bot; that makes it worse.
2. Don't switch the bot off yet: run this in shadow for two weeks, compare against where requests actually end, and retrain monthly (`python train.py` with the data pack).
3. The remaining error is vague messages. Fix that with a clarifying question at intake, not a bigger model.

## 11. Honest hours spent
TODO (one number: your own time, including recording).

## 12. GitHub repo
https://github.com/ghosttech07/Task-1-V2
