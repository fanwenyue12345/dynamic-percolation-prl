#!/usr/bin/env python3
"""Execute T026 after its raw packet has been locked; writes staged artifacts."""
import argparse, hashlib, json, math, pathlib, random, statistics, struct, tarfile
from reduce_t026 import (bootstrap_schedule, four_cell_interaction, four_cell_samples,
                         ordered_pair_exposure, pair_prediction, timestamp_permuted_changed_flags,
                         classify_outcome, supported_equal_run_mean)

TASK=pathlib.Path(__file__).resolve().parent; ARCHIVE=TASK/"data/t026_raw.tar.gz"; RAW=TASK/"RAW_PACKET_PROVENANCE.json"
OUT=TASK/"results"; H=256; W=64; N=1024; EVENT=struct.Struct("<iiBiB"); DIDS=range(501,507); CIDS=range(507,513); SIDS=range(601,607)
AUTH="--execute-authorized-t026-reduction"; SEED=20260907; DRAWS=2000

def digest(data): return hashlib.sha256(data).hexdigest()
def file_digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def load(mode, run_id, names):
    raw=json.loads(RAW.read_text()); hashes={x["relative_path"]:x["sha256"] for x in raw["raw_file_hashes"]}; got={}
    with tarfile.open(ARCHIVE,"r:gz") as a:
        for name in names:
            member=f"t026_raw/{mode}/p045_run{run_id}/{name}"; rel=member.removeprefix("t026_raw/")
            data=a.extractfile(member).read()
            if digest(data)!=hashes.get(rel): raise ValueError(f"hash mismatch: {rel}")
            got[name]=data
    return got
def events(payload):
    if len(payload)!=N*W*EVENT.size: raise ValueError("event length")
    flat=[EVENT.unpack_from(payload,i) for i in range(0,len(payload),EVENT.size)]
    return [[{"mask":r[2],"attempts":r[3],"changed":r[2]!=r[4]} for r in flat[t*W:(t+1)*W]] for t in range(N)]
def velocities(payload):
    if len(payload)!=N*W*2: raise ValueError("velocity length")
    nums=[x if x<128 else x-256 for x in payload]; flat=list(zip(nums[::2],nums[1::2])); return [flat[t*W:(t+1)*W] for t in range(N)]
def budget(v,t,w): return 2*sum((H-l)*sum(a*b for a,b in zip(v[t][w],v[t+l][w])) for l in range(1,H))
def metric(v):
    origins=N-H+1; diag=pair=direct=0.0
    for w in range(W):
        for t in range(origins):
            dx=sum(v[t+l][w][0] for l in range(H)); dy=sum(v[t+l][w][1] for l in range(H)); direct+=dx*dx+dy*dy
            diagonal=sum(v[t+l][w][0]**2+v[t+l][w][1]**2 for l in range(H)); diag+=diagonal; pair+=dx*dx+dy*dy-diagonal
    norm=origins*W; return {"DeltaM_component":direct/norm,"instantaneous_component":diag/norm,"return_budget":pair/norm,"identity_residual":direct/norm-(diag+pair)/norm}
def mean(xs): return statistics.fmean(xs)
def z(xs):
    s=statistics.stdev(xs) if len(xs)>1 else 0.; return math.inf if s==0 and mean(xs)!=0 else (0. if s==0 else abs(mean(xs))/s)
def pct(xs,p): return sorted(xs)[max(0,min(len(xs)-1,math.ceil(p*len(xs))-1))]
def pairs_for_record(e,v):
    b=[[budget(v,t,w) if t<=N-H else 0. for w in range(W)] for t in range(N)]
    cells=four_cell_samples(e,b,H); return {f"{a}:{c}": four_cell_interaction({k:mean(x) for k,x in cell.items()}) for (a,c),cell in cells.items() if all(cell.values())}
def immediate_for_record(e,v):
    out={}
    for w in range(W):
        for t in range(N-H+1):
            r=e[t][w]; g=out.setdefault(r["mask"], [[],[]]); (g[0] if r["changed"] else g[1] if r["attempts"]>0 else []).append(budget(v,t,w))
    return {str(m):mean(a)-mean(u) for m,(a,u) in out.items() if a and u}
def development():
    runs={}
    for rid in DIDS:
        p=load("dynamic_development",rid,("event_records.bin","velocity.bin")); e=events(p["event_records.bin"]); v=velocities(p["velocity.bin"])
        runs[str(rid)]={"immediate":immediate_for_record(e,v),"interaction":pairs_for_record(e,v)}
    masks=sorted({key for run in runs.values() for key in run["immediate"]
                  if supported_equal_run_mean([x["immediate"] for x in runs.values()], key) is not None})
    strata=sorted({key for run in runs.values() for key in run["interaction"]
                   if supported_equal_run_mean([x["interaction"] for x in runs.values()], key) is not None})
    if not masks or not strata: raise RuntimeError("INCONCLUSIVE: no four-run supported immediate mask or pair stratum")
    artifact={"phase":"development_only","run_ids":list(DIDS),"masks":masks,"strata":strata,"runs":runs,
              "delta_m":{m:supported_equal_run_mean([x["immediate"] for x in runs.values()],m) for m in masks},
              "I_by_stratum":{s:supported_equal_run_mean([x["interaction"] for x in runs.values()],s) for s in strata}}
    return artifact
def permute(e):
    rng=random.Random(SEED); perms={}
    for w in range(W):
        for m in set(row[w]["mask"] for row in e):
            n=sum(row[w]["mask"]==m for row in e); p=list(range(n)); rng.shuffle(p); perms[(w,m)]=tuple(p)
    return timestamp_permuted_changed_flags(e,perms),perms
def confirmation(dev):
    runs={}
    supported={tuple(map(int,s.split(":"))) for s in dev["strata"]}
    for rid in CIDS:
        e=events(load("dynamic_confirmation",rid,("event_records.bin",))["event_records.bin"]); ep=ordered_pair_exposure(e,H,supported); ctl,perms=permute(e); cp=ordered_pair_exposure(ctl,H,supported)
        origins=(N-H+1)*W; pi={m:sum(r["changed"] and str(r["mask"])==m for row in e[:N-H+1] for r in row)/origins for m in dev["masks"]}
        pimm=sum(pi[m]*dev["delta_m"][m] for m in dev["masks"]); ii=mean(list(dev["I_by_stratum"].values()))
        runs[str(rid)]={"pi":pi,"rho_pair":ep["rho_pair"],"rho_control":cp["rho_pair"],"P_imm":pimm,"P_pair":pair_prediction(pimm,ep["rho_pair"],ii),"P_control":pair_prediction(pimm,cp["rho_pair"],ii),"permutation_sha256":digest(repr(perms).encode())}
    return {"phase":"confirmation_event_only","run_ids":list(CIDS),"development_sha256":digest(json.dumps(dev,sort_keys=True).encode()),"runs":runs}
def final(dev, conf):
    dm={}; sm={}
    for rid in CIDS: dm[str(rid)]=metric(velocities(load("dynamic_confirmation",rid,("velocity.bin",))["velocity.bin"]))
    for rid in SIDS: sm[str(rid)]=metric(velocities(load("static_reference",rid,("velocity.bin",))["velocity.bin"]))
    vals={"imm":[],"pair":[],"ctl":[]}; invalid=0
    for draw in bootstrap_schedule(SEED,tuple(DIDS),tuple(CIDS),tuple(SIDS),DRAWS,6):
        ds=[dev["runs"][str(i)] for i in draw["development"]]
        if (any(supported_equal_run_mean([x["immediate"] for x in ds],m) is None for m in dev["masks"])
                or any(supported_equal_run_mean([x["interaction"] for x in ds],s) is None for s in dev["strata"])):
            invalid+=1; continue
        # The locked confirmation exposure is retained; resampling propagates all three populations.
        b=mean([dm[str(i)]["return_budget"] for i in draw["confirmation_dynamic"]])-mean([sm[str(i)]["return_budget"] for i in draw["static_reference"]])
        for key,pkey in (("imm","P_imm"),("pair","P_pair"),("ctl","P_control")):
            vals[key].append(b-mean([conf["runs"][str(i)][pkey] for i in draw["confirmation_dynamic"]]))
    if len(vals["imm"])<1600: return {"disposition":"INCONCLUSIVE","valid_draws":len(vals["imm"]),"invalid_draws":invalid}
    explained=[1-abs(a)/abs(b) for a,b in zip(vals["pair"],vals["imm"]) if b]; control=[1-abs(a)/abs(b) for a,b in zip(vals["ctl"],vals["imm"]) if b]
    data={"technical":all(abs(x["identity_residual"])<1e-12 for x in list(dm.values())+list(sm.values())),"support":True,"valid_draws":len(vals["imm"]),"immediate_z":z(vals["imm"]),"pair_z":z(vals["pair"]),"explained_lower":pct(explained,.025),"explained_upper":pct(explained,.975),"control_lower":pct(control,.025)}
    return {"phase":"final_velocity_response","bootstrap":data,"disposition":classify_outcome(data),"dynamic":dm,"static":sm,"residuals":{k:{"mean":mean(v),"z":z(v)} for k,v in vals.items()}}
def run():
    if not ARCHIVE.exists() or not RAW.exists(): raise FileNotFoundError("raw packet/provenance missing")
    if file_digest(ARCHIVE)!=json.loads(RAW.read_text())["archive"]["sha256"]: raise ValueError("archive provenance mismatch")
    if OUT.exists() and any(OUT.iterdir()): raise FileExistsError("refusing to overwrite T026 results")
    OUT.mkdir(exist_ok=True); dev=development(); (OUT/"DEVELOPMENT_INTERACTION.json").write_text(json.dumps(dev,indent=2,sort_keys=True)+"\n")
    conf=confirmation(dev); (OUT/"CONFIRMATION_PAIR_PREDICTIONS.json").write_text(json.dumps(conf,indent=2,sort_keys=True)+"\n")
    fin=final(dev,conf); (OUT/"FINAL_RESPONSE.json").write_text(json.dumps(fin,indent=2,sort_keys=True)+"\n")
    (OUT/"PROVENANCE.json").write_text(json.dumps({"archive_sha256":file_digest(ARCHIVE),"development_sha256":file_digest(OUT/"DEVELOPMENT_INTERACTION.json"),"confirmation_sha256":file_digest(OUT/"CONFIRMATION_PAIR_PREDICTIONS.json"),"final_sha256":file_digest(OUT/"FINAL_RESPONSE.json"),"seed":SEED,"draws":DRAWS},indent=2,sort_keys=True)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument(AUTH,action="store_true",dest="ok")
    if not p.parse_args().ok: p.error(f"pass {AUTH}")
    run()
