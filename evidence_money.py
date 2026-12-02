import pandas as pd, json
from kestrel import RENAME
t=pd.read_csv("train.csv"); r=pd.read_csv("resolution_log.csv"); d=t.merge(r,on="request_id")
for c in ["team_label","final_team"]: d[c]=d[c].replace(RENAME)
m=json.load(open("evidence/metrics.json"))
months=15; vol=len(d)/months*12
bot_mis=(d.team_label!=d.final_team).mean(); mine=1-m["acc_vs_final"]
avg_tr=d.transfers.mean()
cost=lambda mis: vol*(mis*260 + mis*305*(d.transfers[d.team_label!=d.final_team].mean()))
out=dict(annual_requests=round(vol), bot_misroute=round(bot_mis,3), model_misroute=round(mine,3),
  transfers_per_misrouted=round(d.transfers[d.team_label!=d.final_team].mean(),2),
  bot_misroute_cost_rs=round(cost(bot_mis)), model_misroute_cost_rs=round(cost(mine)),
  licence_rs=320000)
out["saving_rs"]=out["bot_misroute_cost_rs"]-out["model_misroute_cost_rs"]+320000
out["saving_if_triage_resolves_vague_rs"]="not claimed"
print(json.dumps(out,indent=1)); json.dump(out,open("evidence/money.json","w"),indent=1)
print("\nTrue workload (final team) per month:"); print((d.final_team.value_counts()/months).round(0))
print("\nBot-label workload per month:"); print((d.team_label.value_counts()/months).round(0))
