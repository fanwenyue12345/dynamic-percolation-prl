#!/usr/bin/env python3
"""Result-only correction: propagate development uncertainty through T026."""
import json, math, pathlib, statistics
from reduce_t026 import bootstrap_schedule, classify_outcome, draw_predictions

TASK=pathlib.Path(__file__).resolve().parent; OUT=TASK/"results"; SEED=20260907; DRAWS=2000
AUTH="--execute-authorized-t026-bootstrap-correction"
def mean(x): return statistics.fmean(x)
def z(x):
    s=statistics.stdev(x); return math.inf if s==0 and mean(x) else (0. if s==0 else abs(mean(x))/s)
def pct(x,p):
    y=sorted(x); return y[math.ceil(len(y)*p)-1]
def main():
    target=OUT/"FINAL_RESPONSE_BOOTSTRAP_CORRECTED.json"
    if target.exists(): raise FileExistsError("refusing to overwrite corrected T026 result")
    dev=json.loads((OUT/"DEVELOPMENT_INTERACTION.json").read_text()); conf=json.loads((OUT/"CONFIRMATION_PAIR_PREDICTIONS.json").read_text()); old=json.loads((OUT/"FINAL_RESPONSE.json").read_text())
    values={"imm":[],"pair":[],"ctl":[]}; invalid=0
    for draw in bootstrap_schedule(SEED,tuple(range(501,507)),tuple(range(507,513)),tuple(range(601,607)),DRAWS,6):
        predicted=[draw_predictions([dev["runs"][str(i)] for i in draw["development"]],conf["runs"][str(i)],tuple(dev["masks"]),tuple(dev["strata"])) for i in draw["confirmation_dynamic"]]
        if any(item is None for item in predicted): invalid+=1; continue
        budget=mean([old["dynamic"][str(i)]["return_budget"] for i in draw["confirmation_dynamic"]])-mean([old["static"][str(i)]["return_budget"] for i in draw["static_reference"]])
        for key,pkey in (("imm","P_imm"),("pair","P_pair"),("ctl","P_control")): values[key].append(budget-mean([x[pkey] for x in predicted]))
    explained=[1-abs(p)/abs(i) for p,i in zip(values["pair"],values["imm"]) if i]; control=[1-abs(c)/abs(i) for c,i in zip(values["ctl"],values["imm"]) if i]
    metrics={"technical":old["bootstrap"]["technical"],"support":True,"valid_draws":len(values["imm"]),"immediate_z":z(values["imm"]),"pair_z":z(values["pair"]),"explained_lower":pct(explained,.025),"explained_upper":pct(explained,.975),"control_lower":pct(control,.025)}
    target.write_text(json.dumps({"phase":"corrected_three_population_bootstrap","supersedes":"FINAL_RESPONSE.json for uncertainty only","prior_response_bytes_unchanged":True,"bootstrap":metrics,"invalid_draws":invalid,"disposition":classify_outcome(metrics),"residuals":{k:{"mean":mean(v),"z":z(v)} for k,v in values.items()}},indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(); p.add_argument(AUTH,action="store_true",dest="ok")
    if not p.parse_args().ok: p.error(f"pass {AUTH}")
    main()
