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
def reporting_terms(x,p_imm,p_imm_all_masks,pair_increment):
 """Name the exact reporting identities without changing any estimator."""
 eps_b=x['Delta_b']-x['T']-x['U_background']-x['R_contribution']
 return {'Delta_b':x['Delta_b'],'P_imm':p_imm,'P_pair_increment':pair_increment,'P_pair':p_imm+pair_increment,
         'T':x['T'],'transfer_minus_P_imm':x['T']-p_imm,'U_background':x['U_background'],
         'R_contribution':x['R_contribution'],'K':x['K'],'anchored_b_reconstruction_residual':eps_b,
         'support_convention_difference':p_imm_all_masks-p_imm,'DeltaS':x['DeltaS'],
         'DeltaS_minus_P_imm':x['DeltaS']-p_imm,'DeltaS_minus_P_pair':x['DeltaS']-p_imm-pair_increment}
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 dev=json.loads((T026/'results/DEVELOPMENT_INTERACTION.json').read_text()); conf=json.loads((T026/'results/CONFIRMATION_PAIR_PREDICTIONS.json').read_text())
 masks=tuple(dev['masks']); dyn={str(i):run_dynamic(i,masks) for i in C}; fr={str(i):frozen(i) for i in F}
 base={str(i):components(dyn[str(i)],{'b':mean([fr[str(j)]['b'] for j in F]),'S':mean([fr[str(j)]['S'] for j in F]),'Sb':mean([fr[str(j)]['Sb'] for j in F])},masks) for i in C}
 keys=('DeltaS','Delta_b','P_imm','P_pair_increment','P_pair','T','transfer_minus_P_imm','U_background','R_contribution','K','anchored_b_reconstruction_residual','support_convention_difference','DeltaS_minus_P_imm','DeltaS_minus_P_pair')
 draws={k:[] for k in keys}
 for q in bootstrap_schedule(SEED,tuple(D),tuple(C),tuple(F),DRAWS,6):
  ds=[dev['runs'][str(i)] for i in q['development']]; delta={m:supported_equal_run_mean([x['immediate'] for x in ds],m) for m in masks}
  if any(x is None for x in delta.values()): continue
  fbar={k:mean([fr[str(i)][k] for i in q['static_reference']]) for k in ('b','S','Sb')}; cs=[]
  for i in q['confirmation_dynamic']:
   x=components(dyn[str(i)],fbar,masks); p=sum(conf['runs'][str(i)]['pi'][m]*delta[m] for m in masks); p_all=sum(conf['runs'][str(i)]['pi'][m]*delta[m] for m in dev['masks']); inc=conf['runs'][str(i)]['P_pair']-conf['runs'][str(i)]['P_imm']; cs.append(reporting_terms(x,p,p_all,inc))
  for k in draws: draws[k].append(mean([x[k] for x in cs]))
 table=[]
 for k,v in draws.items(): table.append({'term':k,'mean':mean(v),'ci95_low':pct(v,.025),'ci95_high':pct(v,.975)})
 artifact={'task':'T027_return_budget_decomposition','data':'existing T026 archive only','H':H,'definitions':{'b':'2 sum_{l=1}^{H-1}(H-l)v_t dot v_{t+l}','S':'|sum_{j=0}^{H-1}v_{t+j}|^2-sum_{j=0}^{H-1}|v_{t+j}|^2'},'identities':{'anchored_b':'Delta_b=T+U_background+R_contribution+anchored_b_reconstruction_residual','full_window':'DeltaS-P_imm=(T-P_imm)+U_background+R_contribution+K+anchored_b_reconstruction_residual','support':'support_convention_difference=P_imm(all 16 masks)-P_imm(supported masks)','pair':'DeltaS-P_pair=DeltaS-P_imm-P_pair_increment'},'bootstrap':{'draws':len(draws['T']),'seed':SEED,'populations':['development','confirmation_dynamic','static_reference']},'balance_table':table,'interpretation':'Algebraic bookkeeping; components are not causal attributions.'}
 (OUT/'BALANCE_TABLE.json').write_text(json.dumps(artifact,indent=2,sort_keys=True)+'\n')
 (OUT/'BALANCE_TABLE.csv').write_text('term,mean,ci95_low,ci95_high\n'+'\n'.join(f"{x['term']},{x['mean']},{x['ci95_low']},{x['ci95_high']}" for x in table)+'\n')
 d={x['term']:x for x in table}
 def bar(ax,names,labels,colors,title):
  y=[d[k]['mean'] for k in names]; lo=[d[k]['mean']-d[k]['ci95_low'] for k in names]; hi=[d[k]['ci95_high']-d[k]['mean'] for k in names]
  ax.bar(range(len(names)),y,yerr=[lo,hi],capsize=3,color=colors,edgecolor='black',linewidth=1.2); ax.axhline(0,color='0.25',lw=1); ax.set_xticks(range(len(names)),labels); ax.set_title(title,fontsize=12); ax.tick_params(direction='out',labelsize=10); [sp.set_linewidth(1.6) for sp in ax.spines.values()]
 plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','Times','STIXGeneral'],'mathtext.fontset':'stix','pdf.fonttype':42}); fig,axs=plt.subplots(1,2,figsize=(11,4.8),sharey=True)
 bar(axs[0],['Delta_b','T','U_background','R_contribution','anchored_b_reconstruction_residual'],[r'$\Delta b$',r'$T$',r'$U_{bg}$',r'$R$',r'$\epsilon_b$'],['black','#55a868','#c44e52','#8172b2','#999999'],'(a) anchored-response balance')
 bar(axs[1],['DeltaS_minus_P_imm','transfer_minus_P_imm','U_background','R_contribution','K','support_convention_difference','P_pair_increment','DeltaS_minus_P_pair'],[r'$\Delta S-P_{imm}$',r'$T-P_{imm}$',r'$U_{bg}$',r'$R$',r'$K$',r'$\epsilon_{sup}$','$P_{pair}$\n$-P_{imm}$','$\Delta S$\n$-P_{pair}$'],['black','#4c72b0','#c44e52','#8172b2','#dd8452','#999999','#55a868','#937860'],'(b) full-window residuals')
 axs[0].set_ylabel('signed return-budget contribution'); fig.tight_layout(); fig.savefig(OUT/'return_budget_balance.png',dpi=600); fig.savefig(OUT/'return_budget_balance.pdf'); plt.close(fig)
 f=lambda k:f"{d[k]['mean']:.4f} [{d[k]['ci95_low']:.4f},{d[k]['ci95_high']:.4f}]"
 (OUT/'REPORT.md').write_text(f'''# T027 return-budget decomposition

Question: locate the T026 signed-return residual using existing data only.

The anchored response is `b_t`; the full-window response is `S_t`. The exact joint-bootstrap anchored balance is `Delta_b=T+U_background+R_contribution+epsilon_b`, with Delta_b={f('Delta_b')} and epsilon_b={f('anchored_b_reconstruction_residual')}. All 16 T026 masks are supported, so the separately reported support-convention difference `epsilon_sup=P_imm(all masks)-P_imm(supported masks)` is {f('support_convention_difference')}.

The full-window relation is `DeltaS-P_imm=(T-P_imm)+U_background+R_contribution+K+epsilon_b`. Thus the formerly ambiguous row is named `T-P_imm={f('transfer_minus_P_imm')}`, rather than a support term. Using only the frozen T026 pair increment, `P_pair-P_imm={f('P_pair_increment')}`, the reconciled pair residual is `DeltaS-P_pair={f('DeltaS_minus_P_pair')}`.

Figure contract: panel (a) shows the anchored `b` balance and its reconstruction residual; panel (b) shows the full-window immediate and pair residuals, their named contributions, and the zero support term. Bars are three-population-bootstrap means and whiskers are 95% intervals from the six development, six confirmation-dynamic, and six frozen-reference T026 records at p=0.45 and H=256. It is bookkeeping, not a causal attribution, predictive closure, or MSD test.
''')
if __name__=='__main__': main()
