# Memo to Ritu Deshpande - routing bot replacement

**Decision.** Replace the bot, but not with the target you set. Don't aim to "match the bot's labels at 90%". The bot's labels are wrong about 1 time in 4 (23%): in the 18-month export, only 77% of requests ended up in the team the bot chose. The rest were transferred. A tool that copied the bot at 90%+ would copy those errors. I built one that predicts the team that actually closed the request.

**The number.** On the most recent 20% of past requests, held back and never shown to the model: **84% land in the right team, against 77% for the bot.** About 78% of requests (the clear ones) get a confident answer and are right 97.6% of the time. The other 22% are vague ("need help with my air fryer, call me") and are right only 38% of the time, because even the final team could not be known from the words. The tool flags those for a quick triage question rather than guessing. Nobody, human or software, can fix those from the message alone. 90% on everything is not reachable; 97% on the clear ones is.

**The rupees.** About 8,700 requests a year. Each wrong routing costs about Rs 565 (Rs 305 per transfer, 1.4 transfers on average, plus Rs 260 for the extra customer call). The bot's mistakes cost about **Rs 13.8 lakh a year**; the new model's about **Rs 9.5 lakh**. That is roughly Rs 4.3 lakh saved, plus the Rs 3.2 lakh licence: **about Rs 7.5 lakh a year**. Treat it as an estimate within perhaps +/- Rs 1.5 lakh. For Farhan: the model runs on a normal office server with no API fees, so the monthly run cost is the server itself (I estimate under Rs 1,000 a month; please confirm with Tanmay) and does not grow with request volume.

**Next week.**
1. Run it in shadow mode for two weeks: the bot keeps routing, the new tool suggests, and we compare against where requests really end up. Do not switch the bot off before that.
2. Ask Meenal's team to try a one-line question for the 22% "needs triage" requests ("which product and what's the problem?"). That is where the remaining money is.
3. Have Tanmay confirm hosting and a monthly retrain, and fix the data: the legacy Zoho times were never converted to IST.
4. For headcount: use the **real** workload, not the bot's queues. Per month, Repairs ~169, Installs & Demo ~106, Returns ~103, Product Advice ~93, Warranty ~92, Billing ~88, Filters ~71. The bot inflates Repairs (209), Billing (110) and Filters (97).
