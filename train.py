"""Train on where requests actually ended up (final_team), evaluate on time-ordered folds, write model + predictions."""
import json, joblib, numpy as np, pandas as pd
from kestrel import *

t = pd.read_csv("train.csv"); r = pd.read_csv("resolution_log.csv")
d = prepare(t.merge(r, on="request_id")).sort_values("created_at_ist").reset_index(drop=True)
for c in ["team_label", "first_team", "final_team"]:
    d[c] = d[c].replace(RENAME)

# --- model selection: expanding-window time folds (test set is the future) ---
n = len(d); edges = [int(n * x) for x in (0.5, 0.625, 0.75, 0.875, 1.0)]
res = {}
for name, kw in {"word": dict(), "word+char": dict(char=True)}.items():
    accs = []
    for a, b in zip(edges[:-1], edges[1:]):
        p = build_pipeline(**kw).fit(d[:a], d[:a].final_team)
        accs.append((p.predict(d[a:b]) == d[a:b].final_team).mean())
    res[name] = accs; print(name, np.round(accs, 4), "mean", round(np.mean(accs), 4))
best = max(res, key=lambda k: np.mean(res[k]))
kw = dict(char=True) if best == "word+char" else dict()
print("chosen:", best)

# --- final holdout report (last 20%) ---
cut = int(n * 0.8); tr, va = d[:cut], d[cut:]
p = build_pipeline(**kw).fit(tr, tr.final_team)
proba = p.predict_proba(va); pred = p.classes_[proba.argmax(1)]; conf = proba.max(1)
ok = pred == va.final_team.values
sure = conf >= CONF_THRESHOLD
rep = dict(chosen=best, n_train=cut, n_holdout=len(va),
    acc_vs_final=float(ok.mean()), acc_vs_botlabel=float((pred == va.team_label.values).mean()),
    bot_vs_final=float((va.team_label == va.final_team).mean()),
    auto_share=float(sure.mean()), auto_acc=float(ok[sure].mean()),
    triage_share=float((~sure).mean()), triage_acc=float(ok[~sure].mean()),
    fold_accs=res[best], per_team_recall=va.assign(ok=ok).groupby("final_team").ok.mean().round(3).to_dict(),
    per_team_precision=pd.Series(ok, index=pred).groupby(level=0).mean().round(3).to_dict())
json.dump(rep, open("evidence/metrics.json", "w"), indent=1)
va.assign(pred=pred, conf=conf, ok=ok)[["request_id", "request_text", "team_label", "final_team", "pred", "conf", "ok"]].to_csv("evidence/holdout_errors.csv", index=False) if False else None
pd.DataFrame(pd.crosstab(va.final_team.values, pred, rownames=["actual"], colnames=["predicted"])).to_csv("evidence/confusion_holdout.csv")
va.assign(pred=pred, conf=conf.round(3))[~ok][["request_id", "request_text", "channel", "product_family", "team_label", "final_team", "pred", "conf"]].to_csv("evidence/holdout_errors.csv", index=False)
print(json.dumps(rep, indent=1))

# --- final model on all data, predict test ---
final = build_pipeline(**kw).fit(d, d.final_team)
joblib.dump(final, "model.joblib")
x = prepare(pd.read_csv("test_unlabelled.csv"))
pt = final.predict_proba(x); x["team"] = final.classes_[pt.argmax(1)]; x["conf"] = pt.max(1)
x[["request_id", "team"]].to_csv("predictions.csv", index=False)
print("test rows", len(x), "| share >=thr", round((x.conf >= CONF_THRESHOLD).mean(), 3))
print(x.team.value_counts(normalize=True).round(3))
