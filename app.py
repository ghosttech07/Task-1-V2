"""Kestrel routing service. POST /route -> team + reasons. GET / -> screen. No API key, no network, no per-request cost."""
import os, joblib, numpy as np, pandas as pd
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from kestrel import prepare, CONF_THRESHOLD, META

HERE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="Kestrel routing")
try:
    MODEL = joblib.load(os.path.join(HERE, "model.joblib")); LOAD_ERR = None
except Exception as e:  # fail politely
    MODEL, LOAD_ERR = None, str(e)

class Req(BaseModel):
    request_text: str
    channel: str = "chat"
    product_family: str = "unknown"
    warranty_status: str = "in_warranty"

def reasons(pipe, row, idx):
    ct, lr = pipe.steps[0][1], pipe.steps[1][1]
    X = ct.transform(row); coef = lr.coef_[idx] if len(lr.classes_) > 2 else lr.coef_[0]
    contrib = X.multiply(coef).tocoo()
    names = ct.get_feature_names_out()
    top = sorted(zip(contrib.col, contrib.data), key=lambda z: -z[1])
    out, seen = [], set()
    for c, v in top:
        n = names[c]
        if v <= 0.05: break
        if n.startswith("w__"):
            w = n[3:]
            if any(w in s or s in w for s in seen): continue
            seen.add(w); out.append(f'Wording "{w}" is typical of this team (+{v:.2f})')
        elif n.startswith("m__") and len(out) < 5:
            out.append(f"{n[3:].replace('_', ' = ', 1).replace('_', ' ')} leans this way (+{v:.2f})")
        if len(out) >= 4: break
    return out

@app.post("/route")
def route(r: Req):
    if MODEL is None:
        return JSONResponse(status_code=503, content={"error": "Model file not loaded. Run `python train.py` (needs the data pack) or restore model.joblib.", "detail": LOAD_ERR})
    if not r.request_text.strip():
        return JSONResponse(status_code=422, content={"error": "request_text is empty"})
    df = prepare(pd.DataFrame([r.model_dump()]))
    p = MODEL.predict_proba(df)[0]; order = np.argsort(-p); cls = MODEL.classes_
    conf = float(p[order[0]]); auto = conf >= CONF_THRESHOLD
    rs = reasons(MODEL, df, int(order[0]))
    if not auto:
        rs = []
        rs.insert(0, f"Only {conf:.0%} sure ({cls[order[0]]} vs {cls[order[1]]}). Wording is vague - past requests like this ended up in several teams. Ask the customer one clarifying question or send to triage.")
    if any(w in df.txt[0] for w in ("paid", "payment", "upi", "emi")) and cls[order[0]] != "Billing":
        rs.append('Customer mentions payment, but per policy 3 Billing is only for problems with the payment itself - so not routed to Billing.')
    return {"team": cls[order[0]], "confidence": round(conf, 3), "decision": "auto-route" if auto else "needs-triage",
            "alternatives": [{"team": cls[i], "probability": round(float(p[i]), 3)} for i in order[1:3]],
            "reasons": rs, "model": "tf-idf logistic regression trained on final resolving team; runs locally, Rs 0 per request"}

@app.get("/health")
def health(): return {"ok": MODEL is not None}

@app.get("/")
def screen(): return FileResponse(os.path.join(HERE, "static", "index.html"))

