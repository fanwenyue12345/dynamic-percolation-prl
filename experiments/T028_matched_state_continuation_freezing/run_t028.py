#!/usr/bin/env python3
"""T028 locked matched-state renewal/freezing pilot; no fitted terms or scans."""
import argparse, csv, hashlib, json, math, pathlib, random, subprocess, sys, tarfile
import numpy as np
import matplotlib.pyplot as plt

TASK=pathlib.Path(__file__).resolve().parent; ROOT=TASK.parents[1]; DATA=TASK/'data'; WORK=TASK/'work'; LOCK=TASK/'PRE_OUTCOME_LOCK_V2.json'; RESULTS=TASK/'results'
ARCHIVE=DATA/'t028_raw_v2.tar.gz'; PROVENANCE=TASK/'RAW_PACKET_PROVENANCE.json'
PARENT_IDS=(701,702,703,704,705,706); STATIC_IDS=(601,602,603,604,605,606); H=256; DRAWS=2000
CFG={'m':100,'p':0.45,'tau':50,'gamma':1,'walkers':64,'burn_in':512,'record_length':1024,'seed_base':20260908}
PILOT=WORK/'matched_state_pilot'
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def run(cmd): subprocess.run([str(x) for x in cmd],check=True)
def build():
 WORK.mkdir(exist_ok=True); run(['g++','-std=c++11','-O2','-Wall','-Wextra','-pedantic',TASK/'matched_state_pilot.cpp','-o',PILOT])
def materialize_raw_archive():
 if (DATA/'parents_v2').exists(): return
 provenance=json.loads(PROVENANCE.read_text()); expected=provenance['archive']['sha256']
 if not ARCHIVE.is_file() or sha(ARCHIVE)!=expected: raise ValueError('T028 raw archive is missing or its SHA-256 does not match RAW_PACKET_PROVENANCE.json')
 allowed=('data/parents_v2','data/forks_v2','data/RAW_MANIFEST_V2.json')
 with tarfile.open(ARCHIVE,'r:gz') as raw:
  members=[member for member in raw.getmembers() if not pathlib.PurePosixPath(member.name).name.startswith('._')]
  for member in members:
   target=(TASK/member.name).resolve()
   if not any(member.name==prefix or member.name.startswith(prefix+'/') for prefix in allowed) or TASK not in target.parents or not (member.isfile() or member.isdir()): raise ValueError(f'unsafe or unexpected member in T028 raw archive: {member.name}')
  raw.extractall(TASK,members=members)
 if not (DATA/'parents_v2').is_dir(): raise RuntimeError('verified T028 raw archive did not provide parent checkpoints')
def qtile(x,p):
 y=sorted(x); return y[max(0,math.ceil(p*len(y))-1)]
def summary(x): return {'mean':float(np.mean(x)),'ci95_low':float(qtile(x,.025)),'ci95_high':float(qtile(x,.975))}
def prepare():
 if LOCK.exists(): raise FileExistsError('pre-outcome lock already exists')
 build(); parents=[]; base=DATA/'parents_v2'; base.mkdir(parents=True,exist_ok=True)
 for rid in PARENT_IDS:
  out=base/f'run{rid}'; out.mkdir()
  run([PILOT,'--phase','lock','--out',out,'--run',rid,'--m',CFG['m'],'--p',CFG['p'],'--tau',CFG['tau'],'--gamma',CFG['gamma'],'--walkers',CFG['walkers'],'--burn-in',CFG['burn_in'],'--record-length',CFG['record_length'],'--seed-base',CFG['seed_base']])
  p=json.loads((out/'parent.json').read_text())
  if set(p['selected_masks']) != set(range(16)): raise RuntimeError(f'parent {rid} lacks a required U mask; stop before forks')
  p['directory']=str(out.relative_to(TASK)); p['checkpoints']={str(m):{'path':str((out/f'mask_{m}.bin').relative_to(TASK)),'sha256':sha(out/f'mask_{m}.bin')} for m in range(16)}; parents.append(p)
 eligible=CFG['walkers']*CFG['record_length']; rate={str(m):float(np.mean([(p['counts'][str(m)]['E']+p['counts'][str(m)]['U'])/eligible for p in parents])) for m in range(16)}; total=sum(rate.values()); weights={m:rate[m]/total for m in rate}
 v1=TASK/'PRE_OUTCOME_LOCK.json'; v1_lock=json.loads(v1.read_text())
 if (v1_lock['conditions']!=CFG or v1_lock['horizon']!=H or v1_lock['weights']['values']!=weights or
     [[p['run'],p['seed'],p['counts']] for p in v1_lock['parents']] != [[p['run'],p['seed'],p['counts']] for p in parents]):
  raise RuntimeError('technical checkpoint revision changed a previously locked selection field')
 lock={'task':'T028_matched_state_continuation_freezing','status':'PRE_OUTCOME_LOCKED_TECHNICAL_REVISION','technical_revision_of':{'path':'PRE_OUTCOME_LOCK.json','sha256':sha(v1),'reason':'V1 stored only the tagged walker. V2 stores the complete 64-walker post-step state so A and B consume the same unified RNG stream under their intended marginal laws.'},'conditions':CFG,'horizon':H,'parents':parents,'origin_selection':'Unchanged from the committed V1 lock: for each parent and pre-mask m, choose the attempted-but-locally-unchanged origin with minimum fixed splitmix rank over (parent seed, record index, walker, m); selection uses no future displacement or return outcome.','weights':{'definition':'Unchanged from V1: w_m proportional to equal-parent mean of (E_m+U_m) fractions among eligible origins; normalized over 16 masks. This targets the T027 mixture convention but is not asserted to reproduce its absolute U_background.','values':weights},'comparators':{'A':'normal future renewal from the complete post-step checkpoint','B':'same complete checkpoint with future renewal suppressed','C':'existing six-run T026 static-reference ensemble'},'effect_resolution_criterion':v1_lock['effect_resolution_criterion'],'bootstrap':v1_lock['bootstrap'],'limits':v1_lock['limits'],'selection_and_weights_unchanged_from_committed_v1':True,'no_v1_branch_outcomes_used_to_modify_selection_or_weights':True}
 LOCK.write_text(json.dumps(lock,indent=2,sort_keys=True)+'\n')
 (DATA/'RAW_MANIFEST_V2.json').write_text(json.dumps({'pre_outcome_lock_sha256':sha(LOCK),'checkpoint_bytes':sum((TASK/x['checkpoints'][m]['path']).stat().st_size for x in parents for m in x['checkpoints']),'parent_runs':list(PARENT_IDS),'selection_and_weights_unchanged_from_committed_v1':True},indent=2,sort_keys=True)+'\n')
def static_metrics():
 sys.path.insert(0,str(ROOT/'experiments/T026_ordered_event_interaction_accounting')); from run_t026_study import load,velocities
 out={}
 for rid in STATIC_IDS:
  a=np.asarray(velocities(load('static_reference',rid,('velocity.bin',))['velocity.bin']),dtype=float); o=a.shape[0]-H+1; b=np.zeros((o,a.shape[1]))
  for lag in range(1,H): b+=2*(H-lag)*(a[:o]*a[lag:lag+o]).sum(axis=2)
  cs=np.vstack([np.zeros((1,a.shape[1],2)),np.cumsum(a,axis=0)]); cq=np.vstack([np.zeros((1,a.shape[1])),np.cumsum((a*a).sum(axis=2),axis=0)]); d=cs[H:]-cs[:-H]; direct=(d*d).sum(axis=2); inst=cq[H:]-cq[:-H]
  out[str(rid)]={'b':float(b.mean()),'S':float((direct-inst).mean()),'instant':float(inst.mean()),'direct_msd':float(direct.mean())}
 return out
def reduce():
 if not LOCK.exists(): raise FileNotFoundError('run pre-outcome prepare first')
 lock=json.loads(LOCK.read_text());
 if lock['status']!='PRE_OUTCOME_LOCKED_TECHNICAL_REVISION' or not lock['selection_and_weights_unchanged_from_committed_v1']: raise RuntimeError('invalid technical revision lock')
 materialize_raw_archive()
 build(); forks=DATA/'forks_v2'; forks.mkdir(exist_ok=True); parent={}
 for p in lock['parents']:
  rid=str(p['run']); parent[rid]={}
  for m,entry in p['checkpoints'].items():
   cp=TASK/entry['path'];
   if sha(cp)!=entry['sha256']: raise ValueError(f'checkpoint hash mismatch {cp}')
   run([PILOT,'--phase','replay','--checkpoint',cp])
   out=forks/f'run{rid}_mask{m}.json'; run([PILOT,'--phase','fork','--checkpoint',cp,'--out',out]); parent[rid][m]=json.loads(out.read_text())
 static=static_metrics(); w=lock['weights']['values']; parent_values={}
 for rid,by_mask in parent.items(): parent_values[rid]={branch:{metric:sum(w[m]*by_mask[m][branch][metric] for m in w) for metric in ('b','S','instant','direct_msd')} for branch in ('A','B')}
 rng=random.Random(lock['bootstrap']['seed']); draws={metric:{key:[] for key in ('A_minus_B','B_minus_C','A_minus_C','identity_residual')} for metric in ('b','S','instant','direct_msd')}
 for _ in range(DRAWS):
  ps=[str(PARENT_IDS[rng.randrange(6)]) for __ in range(6)]; cs=[str(STATIC_IDS[rng.randrange(6)]) for __ in range(6)]
  for metric in draws:
   a=float(np.mean([parent_values[i]['A'][metric] for i in ps])); b=float(np.mean([parent_values[i]['B'][metric] for i in ps])); c=float(np.mean([static[i][metric] for i in cs])); draws[metric]['A_minus_B'].append(a-b); draws[metric]['B_minus_C'].append(b-c); draws[metric]['A_minus_C'].append(a-c); draws[metric]['identity_residual'].append((a-c)-((a-b)+(b-c)))
 table=[]
 for metric,comp in draws.items():
  for name,x in comp.items(): table.append({'observable':metric,'comparison':name,**summary(x)})
 RESULTS.mkdir(exist_ok=True); (RESULTS/'CONTRIBUTION_TABLE.json').write_text(json.dumps({'lock_sha256':sha(LOCK),'weights':w,'parent_values':parent_values,'static_reference':static,'table':table},indent=2,sort_keys=True)+'\n')
 with open(RESULTS/'CONTRIBUTION_TABLE.csv','w',newline='') as f: wr=csv.DictWriter(f,fieldnames=['observable','comparison','mean','ci95_low','ci95_high'],lineterminator='\n');wr.writeheader();wr.writerows(table)
 d={(x['observable'],x['comparison']):x for x in table}; plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','Times','STIXGeneral'],'mathtext.fontset':'stix','pdf.fonttype':42}); fig,axs=plt.subplots(2,2,figsize=(10,7)); names=['A_minus_B','B_minus_C','A_minus_C']; labels=['A−B','B−C','A−C']; cols=['#4c72b0','#c44e52','#55a868']
 for ax,metric,title in zip(axs.ravel(),('b','S','instant','direct_msd'),('anchored b(H)','full-window S(H)','instantaneous sum','direct MSD')):
  y=[d[(metric,n)]['mean'] for n in names]; lo=[y[i]-d[(metric,n)]['ci95_low'] for i,n in enumerate(names)]; hi=[d[(metric,n)]['ci95_high']-y[i] for i,n in enumerate(names)]; ax.bar(range(3),y,yerr=[lo,hi],capsize=3,color=cols,edgecolor='black',linewidth=1.2);ax.axhline(0,color='0.25',lw=1);ax.set_xticks(range(3),labels);ax.set_title(title,fontsize=12);ax.tick_params(direction='out');[s.set_linewidth(1.6) for s in ax.spines.values()]
 fig.text(.01,.5,'matched-state finite-window difference',va='center',rotation='vertical');fig.tight_layout(rect=(.03,0,1,1));fig.savefig(RESULTS/'paired_comparison.png',dpi=600);fig.savefig(RESULTS/'paired_comparison.pdf',metadata={'CreationDate':None,'ModDate':None});plt.close(fig)
 ab=d[('b','A_minus_B')]; resolved=abs(ab['mean'])>=1.0 and (ab['ci95_low']>0 or ab['ci95_high']<0)
 (RESULTS/'REPORT.md').write_text(f'''# T028 matched-state continuation/freezing pilot

The technical V2 lock `{sha(LOCK)}` preserves the earlier committed selection fields (six parent seeds, one rank-selected U checkpoint per pre-mask per parent, T027-compatible E+U mask weights, and the effect-resolution rule) while adding the complete 64-walker post-step state. All 96 checkpoints replay exactly before their A/B forks. A continues renewal plus all walkers; B freezes the complete post-step network and advances all walkers; C is the original T026 static-reference ensemble. The branches share v0 and use direct finite-window identities, not stationary Green--Kubo substitutions.

For anchored b(H), A−B={ab['mean']:.4f} [{ab['ci95_low']:.4f},{ab['ci95_high']:.4f}], B−C={d[('b','B_minus_C')]['mean']:.4f} [{d[('b','B_minus_C')]['ci95_low']:.4f},{d[('b','B_minus_C')]['ci95_high']:.4f}], and A−C={d[('b','A_minus_C')]['mean']:.4f} [{d[('b','A_minus_C')]['ci95_low']:.4f},{d[('b','A_minus_C')]['ci95_high']:.4f}]. The bootstrap A−C−[(A−B)+(B−C)] residual is numerically zero by construction. Under the locked exploratory rule, the A−B anchored-b effect is {'RESOLVED' if resolved else 'UNRESOLVED'}; this is not a mechanism PASS/FAIL.

Figure contract: each panel plots the same weighted A−B, B−C, and A−C comparison for one direct H=256 observable. Bars are 2,000 outer-run bootstrap means and whiskers are 95% intervals. The data are six T028 parent runs and six T026 static-reference runs at p=0.45, M=100, gamma=1, tau_bond=50. It distinguishes matched future-renewal and starting-ensemble contributions but cannot identify a unique physical cause or close the MSD theory.
''')
def main():
 p=argparse.ArgumentParser();p.add_argument('stage',choices=('prepare','reduce'));p.add_argument('--execute-authorized-t028-lock',action='store_true');p.add_argument('--execute-authorized-t028-reduction',action='store_true');a=p.parse_args()
 if a.stage=='prepare':
  if not a.execute_authorized_t028_lock:p.error('pass --execute-authorized-t028-lock to materialize the V2 checkpoint-state revision')
  prepare()
 else:
  if not a.execute_authorized_t028_reduction:p.error('pass --execute-authorized-t028-reduction')
  reduce()
if __name__=='__main__':main()
