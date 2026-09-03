#!/usr/bin/env python3
import sys, json, math, statistics, csv, random, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; EXP=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'experiments/T018_candidate_transfer_falsification/scripts'))
from analyze_candidate_transfer import load_and_validate, _mean_curve, cumulative_sum, fit_lambda
sys.path.insert(0,str(ROOT/'experiments/T019_finite_time_msd_transfer/scripts'))
from analyze_finite_time_msd_transfer import green_kubo_msd
def fit(f,d,parity):
    ff=[0.0]+[f[k] if k%2==parity else 0.0 for k in range(1,257)]; dd=[0.0]+[d[k] if k%2==parity else 0.0 for k in range(1,257)]
    return fit_lambda(ff,dd)
def pred(f,c0,lo,le): return [c0]+[math.exp(-(lo if k%2 else le)*k/10)*f[k] for k in range(1,257)]
def r2(a,b):
 m=statistics.fmean(a[1:]);return 1-sum((x-y)**2 for x,y in zip(a[1:],b[1:]))/sum((x-m)**2 for x in a[1:])
def calc(curves):
 f=_mean_curve(curves['static']);cal=_mean_curve(curves['dynamic_tau100']);obs=_mean_curve(curves['fast_tau10']);lo,le=fit(f,cal,1),fit(f,cal,0); p=pred(f,obs[0],lo,le); so,sp,sf=map(cumulative_sum,(obs,p,f));
 direct=[]
 for rid in range(1,9):
  with (ROOT/'experiments/T002_dynamic_green_kubo_pilot/data/processed/per_run'/f'fast_tau10_run{rid:02d}.csv').open() as h: direct.append([float(x['direct_stationary_msd']) for x in csv.DictReader(h)])
 dm=_mean_curve(direct);pm=green_kubo_msd(p);return lo,le,obs,p,dm,pm,so[-1]-sf[-1],sp[-1]-sf[-1]
def main():
 spec=json.loads((EXP/'FROZEN_SPEC.json').read_text()); curves,audit=load_and_validate({'source':{'t002_data_commit':spec['source_commit'],'required_header':['run_id','lag','velocity_correlation','direct_stationary_msd','green_kubo_msd'],'input_conditions':['static','dynamic_tau100','fast_tau10'],'run_ids':list(range(1,9))}})
 lo,le,o,p,d,pm,do,dp=calc(curves); cr=r2(o,p); mr=r2(d,pm); ratio=abs(dp/do); er=pm[-1]/d[-1]; passed=cr>=.5 and (do>0)==(dp>0) and .5<=ratio<=2 and mr>=.5 and .5<=er<=2
 t=EXP/'tables';t.mkdir(parents=True,exist_ok=True)
 with (t/'summary.csv').open('w',newline='') as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(['metric','value']);w.writerows([['lambda_odd',lo],['lambda_even',le],['heldout_correlation_r2',cr],['deltaS_observed',do],['deltaS_predicted',dp],['deltaS_ratio',ratio],['heldout_msd_r2',mr],['msd_endpoint_direct',d[-1]],['msd_endpoint_predicted',pm[-1]],['msd_ratio',er],['decision','PASS' if passed else 'FAIL']])
 with (t/'curve.csv').open('w',newline='') as h:
  w=csv.writer(h,lineterminator='\n');w.writerow(['lag','correlation_observed','correlation_predicted','msd_direct','msd_predicted','S_observed','S_predicted']);w.writerows(zip(range(257),o,p,d,pm,cumulative_sum(o),cumulative_sum(p)))
 with (t/'input_validation.csv').open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=audit[0],lineterminator='\n');w.writeheader();w.writerows(audit)
 (EXP/'PROVENANCE.json').write_text(json.dumps({'spec_sha256':hashlib.sha256((EXP/'FROZEN_SPEC.json').read_bytes()).hexdigest(),'audit_count':len(audit)},indent=2)+'\n')
 (EXP/'REPORT.md').write_text(f'# T021 report\n\nDecision: **{"PASS" if passed else "FAIL"}**. lambda_odd={lo:.8f}, lambda_even={le:.8f}; held-out correlation R2={cr:.6f}; DeltaS ratio={ratio:.6f}; direct-MSD R2={mr:.6f}; endpoint ratio={er:.6f}. Frozen criteria require all three conditions. No alternatives were tested.\n')
 print(json.dumps({'decision':'PASS' if passed else 'FAIL','lo':lo,'le':le,'correlation_r2':cr,'msd_r2':mr,'endpoint_ratio':er}))
if __name__=='__main__':main()
