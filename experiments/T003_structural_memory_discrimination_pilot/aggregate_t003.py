#!/usr/bin/env python3
"""Bootstrap T003's C++-reduced all-origin curves using independent run IDs."""
import csv, json, random, sys
from pathlib import Path
from analyze_t003 import SOURCE_ID, parity_envelopes, return_decay_time, sha256, structural_decay_time

def mean_curves(curves, weights=None):
    weights = weights or [1] * len(curves); total = sum(weights)
    return [sum(weight * curve[lag] for weight, curve in zip(weights, curves)) / total for lag in range(len(curves[0]))]
def read_reduced(path, n_runs, max_lag):
    structural = [[[0.] * (max_lag + 1) for _ in range(n_runs)] for _ in range(n_runs)]; velocity = [[0.] * (max_lag + 1) for _ in range(n_runs)]
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            lag, value = int(row["lag"]), float(row["value"])
            if row["kind"] == "struct": structural[int(row["source_run"])-1][int(row["target_run"])-1][lag] = value
            else: velocity[int(row["source_run"])-1][lag] = value
    return structural, velocity
def weighted_q(structural, weights):
    total=sum(weights); pair_weight=total*total-sum(w*w for w in weights)
    if pair_weight <= 0: raise ValueError("bootstrap has fewer than two source run IDs")
    same=mean_curves([structural[i][i] for i in range(len(weights))],weights)
    null=[sum(weights[i]*weights[j]*structural[i][j][lag] for i in range(len(weights)) for j in range(len(weights)) if i != j)/pair_weight for lag in range(len(same))]
    norm=same[0]-null[0]
    if norm <= 0: raise ValueError("non-positive structural normalization")
    return [(s-n)/norm for s,n in zip(same,null)]
def condition_outcome(structural, velocity, weights):
    q,corr=weighted_q(structural,weights),mean_curves(velocity,weights); even,odd=parity_envelopes(corr)
    return q,corr,structural_decay_time(q),return_decay_time(even),return_decay_time(odd)
def bootstrap(structural, velocity, n, rng):
    result=[]; runs=len(velocity)
    for _ in range(n):
        weights=[0]*runs
        for _ in range(runs): weights[rng.randrange(runs)] += 1
        if sum(w>0 for w in weights)>1: result.append(condition_outcome(structural,velocity,weights)[2:])
    return result
def strict(values): return all(v is not None for v in values) and values[0]<values[1]<values[2]
def interval(values):
    usable=sorted(v for v in values if v is not None)
    if not usable: return "censored","censored",len(values)
    return usable[round(.025*(len(usable)-1))],usable[round(.975*(len(usable)-1))],len(values)-len(usable)
def write_csv(path, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator="\n"); writer.writeheader(); writer.writerows(rows)

def main(task):
    task=Path(task); config=json.loads((task/"config.json").read_text()); assert config["source_commit"]==SOURCE_ID
    n,max_lag=len(config["run_ids"]),config["max_lag"]; data={}; provenance={"source_commit":SOURCE_ID,"raw_runs":[]}
    for condition in config["conditions"]:
        label,tau=condition["label"],condition["tau_bond"]
        for run in config["run_ids"]:
            raw=task/"data/raw"/label/f"run{run:02d}"; meta=json.loads((raw/"metadata.json").read_text())
            if meta["source_commit"]!=SOURCE_ID or meta["tau_bond"]!=tau or meta["run_id"]!=run: raise ValueError("bad raw provenance: "+str(raw))
            provenance["raw_runs"].append({"condition":label,"run_id":run,"seed":meta["seed"],"metadata_sha256":sha256(raw/"metadata.json"),"probe_masks_sha256":sha256(raw/"probe_masks.bin"),"velocities_sha256":sha256(raw/"velocities.bin")})
        structural,velocity=read_reduced(task/"data/processed/reduced"/(label+".csv"),n,max_lag); q,corr,ts,te,to=condition_outcome(structural,velocity,[1]*n)
        data[label]={"tau":tau,"structural":structural,"velocity":velocity,"q":q,"corr":corr,"result":(ts,te,to)}
    rng=random.Random(20260901); draws={label:bootstrap(x["structural"],x["velocity"],config["bootstrap_resamples"],rng) for label,x in data.items()}; labels=[x["label"] for x in config["conditions"]]
    summary=[]; curves=[]
    for label in labels:
        x=data[label]; ts,te,to=x["result"]; ci=[interval([draw[i] for draw in draws[label]]) for i in range(3)]
        summary.append({"condition":label,"tau_bond":x["tau"],"t_struct":ts,"t_struct_ci95_low_uncensored":ci[0][0],"t_struct_ci95_high_uncensored":ci[0][1],"t_struct_bootstrap_censored":ci[0][2],"t_ret_even":te,"t_ret_even_ci95_low_uncensored":ci[1][0],"t_ret_even_ci95_high_uncensored":ci[1][1],"t_ret_even_bootstrap_censored":ci[1][2],"t_ret_odd":to,"t_ret_odd_ci95_low_uncensored":ci[2][0],"t_ret_odd_ci95_high_uncensored":ci[2][1],"t_ret_odd_bootstrap_censored":ci[2][2]})
        curves.extend({"condition":label,"lag":lag,"Q_structural":x["q"][lag],"C_velocity":x["corr"][lag],"parity":"even" if lag%2==0 else "odd"} for lag in range(max_lag+1))
    observed=[[data[label]["result"][i] for label in labels] for i in range(3)]; count=min(len(draws[x]) for x in labels); passed=sum(all(strict([draws[label][k][i] for label in labels]) for i in range(3)) for k in range(count)); fraction=passed/count if count else 0.; accepted=all(strict(x) for x in observed) and fraction>=.8
    write_csv(task/"tables/condition_curves.csv",curves); write_csv(task/"tables/decay_summary.csv",summary); (task/"data/processed/provenance.json").parent.mkdir(parents=True,exist_ok=True); (task/"data/processed/provenance.json").write_text(json.dumps(provenance,indent=2)+"\n")
    table="| condition | tau_bond | t_struct | t_ret,even | t_ret,odd |\n|---|---:|---:|---:|---:|\n"+"".join("| {condition} | {tau_bond} | {t_struct} | {t_ret_even} | {t_ret_odd} |\n".format(**row) for row in summary); status="NARROW GATE-2 CRITERION MET" if accepted else "INCONCLUSIVE / NARROW GATE-2 CRITERION NOT MET"
    (task/"REPORT.md").write_text("# T003 structural-memory discrimination pilot report\n\nSTATUS: "+status+"\n\n"+table+"\nObserved strict ordering (structural, even return, odd return): `"+str([strict(x) for x in observed])+"`. Bootstrap fraction retaining all three orderings: `"+format(fraction,".3f")+"` (threshold 0.800).\n\nRun ID is the sole outer uncertainty unit. The fixed-probe all-distinct-run structural null is recomputed by bootstrap weights over every ordered distinct-run pair. This finite-horizon outcome does not estimate or claim long-time diffusion, escape, topology change, or a general structural-memory mechanism.\n")
    (task/"REVIEW.md").write_text("# T003 independent-review handoff\n\nCompare `README.md` against `t003_probe_runner.cpp`, `t003_raw_reducer.cpp`, and `aggregate_t003.py`. Verify immutable-run metadata and SHA256 values in `data/processed/provenance.json`. `tables/decay_summary.csv` contains observed times, uncensored percentile intervals, and censor counts. The narrow criterion requires all observed strict orders plus a bootstrap all-ordering fraction of at least 0.80. No pass/fail outcome supports asymptotic-diffusion, escape, or mechanism claims.\n")
    print("accepted="+str(accepted).lower()+" ordering_fraction="+format(fraction,".6f"))
if __name__=="__main__":
    if len(sys.argv)!=2: raise SystemExit("usage: aggregate_t003.py TASK_DIRECTORY")
    main(sys.argv[1])
