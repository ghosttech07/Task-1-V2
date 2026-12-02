# Submission form answers (draft - fill the blanks marked TODO yourself)

**What did you build, and what business outcome does it move?** A local routing model (TF-IDF + logistic regression) with an API and a screen. Real-outcome accuracy 84% vs the bot's 77%; ~Rs 7.5 lakh/year (Rs 4.3 lakh fewer misroute costs + Rs 3.2 lakh licence). Misroute cost = Rs 305 x 1.4 transfers + Rs 260 = ~Rs 565 each, ~8,658 requests/year.

**Expected score on hidden outcomes?** Metric: accuracy against the team that closed each request (final_team). Expected **~84%** (range 83-86). Estimated by expanding-window time-ordered CV (4 folds: 84.8, 83.5, 86.4, 83.4; mean 84.5) and a last-20% holdout (84.3). Accuracy because the outcome is one correct team per request and the classes are fairly balanced. If scored against the bot's labels instead I expect ~78%, because I deliberately don't copy the bot. Caveat: the test set is Jul-Sep 2026 and I can't see drift.

**How do you know it works?** 2,165-row time-ordered holdout plus 4 CV folds. Error rate 15.7%. Confident predictions (>=0.90, 78% of rows) are 97.6% right. The 22% below it are 38% right. Errors are vague messages ("complaint about air fryer, call back") with no routing signal; the same wording ended in several teams. Duplicate-text analysis shows the text itself is unambiguous only ~84% of the time. See evidence/.

**Did you change, narrow, or push back?** Yes. I rejected "match the bot's labels at 90%": the labels are only 77% consistent with where requests ended (README decision 1; policy section 3 contradicts the bot on "paid" cases). I trained on final_team, and narrowed the promise to "97% on clear requests, flag the vague ones". Decided at the start, from the resolution log.

**What is wrong with what you are handing us?** (1) 84% overall is below Ritu's 90%. (2) The assumption that hidden outcomes = final_team is unverified; if they are bot labels I score ~78%. (3) final_team is itself an agent decision, may carry its own bias. (4) Rupee figure assumes holdout accuracy holds and that triage doesn't change cost; hosting cost (<Rs 1,000/mo) is my guess. (5) predictions.csv gives a guess even for low-confidence rows. (6) Reasons are the model's top weighted words, not a causal explanation; on odd inputs they can read oddly. (7) No auth, no logging, no automated tests on the API. (8) Zoho timestamp and mojibake issues handled only by stripping non-ASCII; timestamps unused. (9) Screen was not browser-tested beyond the API calls (TODO: check it in your browser).

**Deliberately left out.** LLM/embedding models: the plateau is data ambiguity, not model power (word vs word+char vs extra features all within 1 point), and Farhan wants no cost that grows per request. Auth, DB, retraining pipeline: out of scope for 48h. I did not publish train data (policy section 10): CSVs and the error file are git-ignored; only predictions.csv and the model (word weights) are committed.

**Built/found that nobody asked for?** Real workload by team for headcount (differs from bot queues); finding that the bot is a keyword rule reproducible at 95% from text, with predictable errors (paid -> Billing, purifier -> Consumables, vague -> Repairs); the policy data-sharing restriction.

**What did you use AI for?** Claude Code (Claude Opus 5.5 / Sonnet 5.5) wrote the analysis, model code, API, screen and drafts, I reviewed. Cost: TODO (your plan/usage). Discarded: training directly on bot labels (looks 95% good, is wrong), extra time/length features (no gain). Recording link: TODO.

**Public Google Drive link:** TODO. **GitHub repo:** TODO.

**Monday handover, three things.** (1) Target is the closing team, not the bot label; don't "improve" the match with the bot. (2) Run in shadow for 2 weeks before switching anything off, and retrain monthly with `python train.py`. (3) The remaining error is vague messages; fix with a clarifying question at intake, not a bigger model.

**Honest hours:** TODO (your number).
