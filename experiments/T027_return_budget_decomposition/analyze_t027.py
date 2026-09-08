#!/usr/bin/env python3
"""Existing-data T027 accounting of T026's signed return-budget residual."""
import hashlib, json, math, pathlib, random, statistics, sys, tarfile
import numpy as np
import matplotlib.pyplot as plt
T=pathlib.Path(__file__).resolve().parent; ROOT=T.parents[1]; T026=ROOT/'experiments/T026_ordered_event_interaction_accounting'; sys.path.insert(0,str(T026))
from run_t026_study import events, velocities, H, W, N, load
from reduce_t026 import bootstrap_schedule, supported_equal_run_mean
OUT=T/'results'; D=range(501,507); C=range(507,513); F=range(601,607); SEED=20260908; DRAWS=2000
def mean(x): return statistics.fmean(x)
def pct(x,p):
 y=sorted(x); return y[max(0,math.ceil(p*len(y))-1)]
def b(v,t,w): return 2*sum((H-l)*(v[t][w][0]*v[t+l][w][0]+v[t][w][1]*v[t+l][w][1]) for l in range(1,H))
def s(v,t,w):
 q=[v[t+j][w] for j in range(H)]; return sum(x for x,y in q)**2+sum(y for x,y in q)**2-sum(x*x+y*y for x,y in q)
def record(mode,rid,need_events):
 p=load(mode,rid,('event_records.bin','velocity.bin') if need_events else ('velocity.bin',)); v=velocities(p['velocity.bin']); e=events(p['event_records.bin']) if need_events else None
 return e,v
def run_dynamic(rid,masks):
 e,v=record('dynamic_confirmation',rid,True); a=np.asarray(v,dtype=float); o=N-H+1; bv=np.zeros((o,W))
 for lag in range(1,H): bv+=2*(H-lag)*(a[:o]*a[lag:lag+o]).sum(axis=2)
 cs=np.vstack([np.zeros((1,W,2)),np.cumsum(a,axis=0)]); cq=np.vstack([np.zeros((1,W)),np.cumsum((a*a).sum(axis=2),axis=0)])
 disp=cs[H:]-cs[:-H]; sv=(disp*disp).sum(axis=2)-(cq[H:]-cq[:-H]); rows=[]
 for w in range(W):
  for t in range(o):
   r=e[t][w]; cls='E' if r['changed'] and str(r['mask']) in masks else ('U' if not r['changed'] and r['attempts']>0 and str(r['mask']) in masks else 'R')
   rows.append((cls,str(r['mask']),float(bv[t,w]),float(sv[t,w])))
 n=len(rows); muF=None
 by={k:[x for x in rows if x[0]==k] for k in ('E','U','R')}; em={}
 for m in masks:
  em[m]={'E':[x[2] for x in rows if x[0]=='E' and x[1]==m],'U':[x[2] for x in rows if x[0]=='U' and x[1]==m]}
 return {'rows':rows,'by':by,'em':em,'b':mean([x[2] for x in rows]),'S':mean([x[3] for x in rows]),'Sb':mean([x[3]-x[2] for x in rows])}
def frozen(rid):
 _,v=record('static_reference',rid,False); a=np.asarray(v,dtype=float); o=N-H+1; bv=np.zeros((o,W))
 for lag in range(1,H): bv+=2*(H-lag)*(a[:o]*a[lag:lag+o]).sum(axis=2)
 cs=np.vstack([np.zeros((1,W,2)),np.cumsum(a,axis=0)]); cq=np.vstack([np.zeros((1,W)),np.cumsum((a*a).sum(axis=2),axis=0)]); disp=cs[H:]-cs[:-H]; sv=(disp*disp).sum(axis=2)-(cq[H:]-cq[:-H]); vals=list(zip(bv.ravel(),sv.ravel()))
 return {'b':mean([x[0] for x in vals]),'S':mean([x[1] for x in vals]),'Sb':mean([x[1]-x[0] for x in vals])}
def components(dyn,fr,masks):
 muF=fr['b']; n=len(dyn['rows']); Tval=U=0.
 for m in masks:
  es=dyn['em'][m]['E']; us=dyn['em'][m]['U']; e,u=len(es)/n,len(us)/n
  if es and us: Tval+=e*(mean(es)-mean(us)); U+=(e+u)*(mean(us)-muF)
 R=mean([(x[2]-muF) for x in dyn['by']['R']])*len(dyn['by']['R'])/n if dyn['by']['R'] else 0.
 return {'Delta_b':dyn['b']-muF,'T':Tval,'U_background':U,'R_contribution':R,'DeltaS':dyn['S']-fr['S'],'K':dyn['Sb']-fr['Sb']}
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 dev=json.loads((T026/'results/DEVELOPMENT_INTERACTION.json').read_text()); conf=json.loads((T026/'results/CONFIRMATION_PAIR_PREDICTIONS.json').read_text())
 masks=tuple(dev['masks']); dyn={str(i):run_dynamic(i,masks) for i in C}; fr={str(i):frozen(i) for i in F}
 base={str(i):components(dyn[str(i)],{'b':mean([fr[str(j)]['b'] for j in F]),'S':mean([fr[str(j)]['S'] for j in F]),'Sb':mean([fr[str(j)]['Sb'] for j in F])},masks) for i in C}
 draws={k:[] for k in ('DeltaS','P_imm','P_pair_increment','T','U_background','R_contribution','K','closure_error')}
 for q in bootstrap_schedule(SEED,tuple(D),tuple(C),tuple(F),DRAWS,6):
  ds=[dev['runs'][str(i)] for i in q['development']]; delta={m:supported_equal_run_mean([x['immediate'] for x in ds],m) for m in masks}
  if any(x is None for x in delta.values()): continue
  fbar={k:mean([fr[str(i)][k] for i in q['static_reference']]) for k in ('b','S','Sb')}; cs=[]
  for i in q['confirmation_dynamic']:
   x=components(dyn[str(i)],fbar,masks); p=sum(conf['runs'][str(i)]['pi'][m]*delta[m] for m in masks); inc=conf['runs'][str(i)]['P_pair']-conf['runs'][str(i)]['P_imm']; x.update(P_imm=p,P_pair_increment=inc,closure_error=x['DeltaS']-p-x['U_background']-x['R_contribution']-x['K']) ; cs.append(x)
  for k in draws: draws[k].append(mean([x[k] for x in cs]))
 table=[]
 for k,v in draws.items(): table.append({'term':k,'mean':mean(v),'ci95_low':pct(v,.025),'ci95_high':pct(v,.975)})
 artifact={'task':'T027_return_budget_decomposition','data':'existing T026 archive only','H':H,'definitions':{'b':'2 sum_{l=1}^{H-1}(H-l)v_t dot v_{t+l}','S':'|sum_{j=0}^{H-1}v_{t+j}|^2-sum_{j=0}^{H-1}|v_{t+j}|^2'},'bootstrap':{'draws':len(draws['T']),'seed':SEED,'populations':['development','confirmation_dynamic','static_reference']},'balance_table':table,'interpretation':'Algebraic bookkeeping; components are not causal attributions.'}
 (OUT/'BALANCE_TABLE.json').write_text(json.dumps(artifact,indent=2,sort_keys=True)+'\n')
 (OUT/'BALANCE_TABLE.csv').write_text('term,mean,ci95_low,ci95_high\n'+'\n'.join(f"{x['term']},{x['mean']},{x['ci95_low']},{x['ci95_high']}" for x in table)+'\n')
 keys=['DeltaS','P_imm','T','U_background','R_contribution','K']; d={x['term']:x for x in table}; y=[d[k]['mean'] for k in keys]; lo=[d[k]['mean']-d[k]['ci95_low'] for k in keys]; hi=[d[k]['ci95_high']-d[k]['mean'] for k in keys]
 plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','Times','STIXGeneral'],'mathtext.fontset':'stix','pdf.fonttype':42}); fig,ax=plt.subplots(figsize=(8,4.8)); cols=['black','#4c72b0','#55a868','#c44e52','#8172b2','#dd8452']; ax.bar(range(len(keys)),y,yerr=[lo,hi],capsize=3,color=cols,edgecolor='black',linewidth=1.2); ax.axhline(0,color='0.25',lw=1); ax.set_xticks(range(len(keys)),[r'$\Delta S$',r'$P_{imm}$',r'$T$',r'$U_{bg}$',r'$R$',r'$K$']); ax.set_ylabel('signed return-budget contribution'); ax.tick_params(direction='out'); [sp.set_linewidth(1.6) for sp in ax.spines.values()]; fig.tight_layout(); fig.savefig(OUT/'return_budget_balance.png',dpi=600); fig.savefig(OUT/'return_budget_balance.pdf'); plt.close(fig)
 (OUT/'REPORT.md').write_text('# T027 return-budget decomposition\n\nQuestion: locate the T026 signed-return residual using existing data only.\n\n`b_t` is an origin-anchored proxy; `S_t` contains all within-window pairs. Their dynamic-minus-frozen difference is K and is retained, not substituted. The E/U/R partition is exhaustive. The balance identity for b is exact by construction; remaining `closure_error` reports support/predictor convention difference.\n\nFigure contract: `return_budget_balance.png` plots bootstrap means and 95% intervals from the T026 packet (six development, six confirmation, six frozen records). It is a bookkeeping chart, not a causal attribution or predictive MSD test.\n')
if __name__=='__main__': main()
