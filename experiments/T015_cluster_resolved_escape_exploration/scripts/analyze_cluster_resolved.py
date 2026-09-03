#!/usr/bin/env python
"""Frozen, censored cluster-size analysis of existing T010 episode records."""
import csv, hashlib, json, math, random, statistics, sys
from collections import defaultdict
from pathlib import Path


def label(s):
    s=int(s)
    return "[1]" if s == 1 else f"[{1 << int(math.log2(s))},{2*(1 << int(math.log2(s)))-1}]"

def kaplan_meier(records, horizon):
    deaths=defaultdict(int); cens=defaultdict(int)
    for r in records:
        (cens if int(r["right_censored"]) else deaths)[int(r["duration"])] += 1
    risk=len(records); surv=1.0; rmst=0.0; events=[]
    for t in range(1,horizon+1):
        rmst += surv
        d,c=deaths[t],cens[t]
        if d or c:
            h=d/risk if risk else 0.0
            surv *= 1-h
            events.append({"time":t,"at_risk":risk,"deaths":d,"censored":c,"hazard":h,"survival":surv})
        risk -= d+c
    return {"events":events,"restricted_mean":rmst,"terminal_survival":surv,"censor_fraction":sum(cens.values())/len(records)}

def static_clock(lookup, bin_name):
    values=lookup.get(bin_name)
    return None if not values else statistics.median(values)

def read(path):
    with Path(path).open(newline="") as f:return list(csv.DictReader(f))

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for x in iter(lambda:f.read(1048576),b""):h.update(x)
    return h.hexdigest()

def m2_component(rows, bin_name):
    """One run's walker-local mean episode displacement for a size bin.

    This intentionally has no lag-coverage condition.  As in the frozen T015
    definition, only completed episodes supply an escape displacement; walkers
    contribute equally within a run, and the caller averages run components.
    """
    seq=defaultdict(list)
    for r in rows:
        if not int(r["right_censored"]):seq[int(r["walker_id"])].append(r)
    components=[]
    for q in seq.values():
        q.sort(key=lambda r:int(r["episode_index"]))
        v=[int(r["squared_displacement"]) for r in q if label(r["initial_cluster_size"])==bin_name]
        if v:components.append(statistics.fmean(v))
    return None if not components else statistics.fmean(components)

def corr_components(rows, bin_name, lagmax):
    seq=defaultdict(list)
    for r in rows:
        if not int(r["right_censored"]):seq[int(r["walker_id"])].append(r)
    m2=[]; cs={l:[] for l in range(1,lagmax+1)}
    for q in seq.values():
        q.sort(key=lambda r:int(r["episode_index"])); focal=[i for i,r in enumerate(q) if label(r["initial_cluster_size"])==bin_name]
        v=[int(q[i]["squared_displacement"]) for i in focal]
        if v:m2.append(statistics.fmean(v))
        for l in cs:
            z=[int(q[i]["dx"])*int(q[i+l]["dx"])+int(q[i]["dy"])*int(q[i+l]["dy"]) for i in focal if i+l<len(q)]
            if z:cs[l].append(statistics.fmean(z))
    if not m2 or any(not cs[l] for l in cs):return None
    a=statistics.fmean(m2); sigma=a+2*sum((1-l/(lagmax+1))*statistics.fmean(cs[l]) for l in cs)
    return a,sigma,sigma/a

def percentile(v,p):
    q=sorted(v); x=(len(q)-1)*p; a,b=math.floor(x),math.ceil(x); return q[a] if a==b else q[a]+(x-a)*(q[b]-q[a])

def bootstrap(values, seed, n=10000):
    if not values:return (None,None,None)
    rng=random.Random(seed); obs=statistics.fmean(values); z=[statistics.fmean([values[rng.randrange(len(values))] for _ in values]) for _ in range(n)]
    return obs,percentile(z,.025),percentile(z,.975)

def main(task):
    task=Path(task).resolve(); root=task.parents[1]; packet=json.loads((task/"FROZEN_INPUTS.json").read_text())
    for x in packet["inputs"].values():
        if sha(root/x["path"])!=x["sha256"]:raise ValueError("frozen input hash mismatch: "+x["path"])
    p=packet["parameters"]; bins=packet["size_bins"]; H=p["horizon"]; lag=p["bartlett_max_lag"]
    t001=read(root/packet["inputs"]["t001_spectral_table"]["path"]); lookup=defaultdict(list)
    for r in t001:
        if float(r["p"])==.38:lookup[label(r["size"])].append(float(r["adaptive_plateau_time"]))
    out=task/"production/analysis"; out.mkdir(parents=True,exist_ok=True); summaries=[]; curves=[]
    for tau in p["taus"]:
        per={b:[] for b in bins}
        for run in p["run_ids"]:
            rows=read(root/f"experiments/T010_cluster_episode_escape_transport/production/raw/tau_{tau}/run{run:02d}/episodes_run{run:02d}.csv")
            for b in bins:per[b].append([r for r in rows if label(r["initial_cluster_size"])==b])
        for b,runs in per.items():
            pooled=[r for rs in runs for r in rs]
            if not pooled:continue
            km=kaplan_meier(pooled,H)
            for e in km["events"]:curves.append({"tau_bond":tau,"size_bin":b,**e})
            run_rmst=[kaplan_meier(rs,H)["restricted_mean"] for rs in runs if rs]
            m2_comp=[m2_component(rs,b) for rs in runs]; m2_comp=[x for x in m2_comp if x is not None]
            comp=[corr_components(rs,b,lag) for rs in runs]; comp=[x for x in comp if x]
            m2=statistics.fmean(m2_comp) if m2_comp else None
            sigma=g=None
            if len(comp)>=8:
                corr_m2=statistics.fmean(x[0] for x in comp)
                sigma=statistics.fmean(x[1] for x in comp); g=sigma/corr_m2
            clock=static_clock(lookup,b); rmst_ci=bootstrap(run_rmst,p["bootstrap_seed"]+tau); g_ci=bootstrap([x[2] for x in comp],p["bootstrap_seed"]+tau+1) if len(comp)>=8 else (None,None,None)
            summaries.append({"tau_bond":tau,"size_bin":b,"episodes":len(pooled),"right_censored":sum(int(r["right_censored"]) for r in pooled),"censor_fraction":km["censor_fraction"],"restricted_mean_H":km["restricted_mean"],"effective_rate_H":1/km["restricted_mean"],"rmst_equal_run":rmst_ci[0],"rmst_ci95_low":rmst_ci[1],"rmst_ci95_high":rmst_ci[2],"displacement_m2":m2,"displacement_m2_run_components":len(m2_comp),"g_corr_lag32":g,"correlation_run_components":len(comp),"g_corr_ci95_low":g_ci[1],"g_corr_ci95_high":g_ci[2],"static_t_explore_spectral":clock,"static_clusters":len(lookup.get(b,[])),"Lambda_restricted_over_static":None if clock is None else km["restricted_mean"]/clock,"correlation_status":"resolved" if g is not None else "unresolved (<8 complete run components)"})
    for name,rows in (("cluster_summary.csv",summaries),("survival_hazard.csv",curves)):
        with (out/name).open("w",newline="") as f:
            terminator="\n" if name=="cluster_summary.csv" else "\r\n"
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator=terminator);w.writeheader();w.writerows(rows)
    (out/"provenance.json").write_text(json.dumps({"frozen_packet_sha256":sha(task/"FROZEN_INPUTS.json"),"source_t010_commit":"198ffcc514d968f44aed37bb6afedfdc06321c88","definition":"censored KM; independent equal-run walker-local m2; fixed lag-32 walker-local factor"},indent=2)+"\n")

if __name__=="__main__":main(sys.argv[1])
