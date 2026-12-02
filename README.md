# Kestrel Home - service-request routing

Routes a service request to one of seven teams, with plain-English reasons. Local model, no API key, no per-request cost.

## Run (clean machine, Python 3.10+)
```
pip install -r requirements.txt
python -m uvicorn app:app --port 8000
```
Open http://localhost:8000 (screen). API: `POST /route` with
`{"request_text": "...", "channel": "chat", "product_family": "Water Purifier", "warranty_status": "in_warranty"}`
-> `{team, confidence, decision: auto-route|needs-triage, alternatives, reasons}`.
`model.joblib` is committed so this works without the data pack. If it is missing, `/route` returns a polite 503 explaining how to rebuild.

## Rebuild / re-evaluate (needs the data pack CSVs in this folder; they are git-ignored)
```
python train.py          # time-ordered CV, holdout metrics -> evidence/, model.joblib, predictions.csv
python evidence_money.py # rupee estimate + true workload by team
```

## Decisions I made (no one to ask)
1. **Trained on where each request ended (`final_team`), not the bot's `team_label`.** The bot's label equals the final team only 77.2% of the time. A model that copies the bot reaches ~95% "match" but ~76% real-outcome accuracy: it learns the bot's mistakes (e.g. "paid" -> Billing, purifier fault -> Consumables, vague -> Repairs). Policy section 3 says Billing is only when the payment is the problem. I assume the hidden outcomes are the resolving team.
2. **Output uses current team names** (Installs & Demo, Filters & Consumables); old names mapped to new (renamed 15 Jan 2026; the test set is Jul-Sep 2026).
3. **Confidence threshold 0.90.** Below it the service says "needs triage". predictions.csv still holds a best guess for every row, as required.
4. Non-ASCII mojibake from the Zoho import is stripped; resolution timestamps are not used (Zoho ones are UTC, unconverted).

## Files
`kestrel.py` shared code - `train.py` - `app.py` API - `static/index.html` screen - `predictions.csv` - `MEMO.md` - `VIDEO_SCRIPT.md` - `SUBMISSION_ANSWERS.md` - `evidence/` metrics, confusion matrix, money, workload.

## Known limits
See SUBMISSION_ANSWERS.md. Short version: ~1 in 5 requests are vague ("need help with my air fryer") and no text model routes them; they are flagged, not solved.
