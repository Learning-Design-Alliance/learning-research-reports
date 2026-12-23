"""Serial consolidation vs parallel decay: structural equivalence and local design.
Toy linear stores, impulse amplitude 1, continuous aggregate readout, days arbitrary.
Prior art compartmental indistinguishability and complementary systems; not neurophysiological fit.
"""
import sympy as sp, numpy as np,json
from scipy.optimize import least_squares
from itertools import combinations
c,lf,ls,t,z=sp.symbols('c lf ls t z',positive=True);a=c+lf;b=ls;w=c/(a-b)
F=sp.exp(-a*t);SS=w*(sp.exp(-b*t)-sp.exp(-a*t));h=F+SS
Hs=1/(z+a)+c/((z+a)*(z+b));Hp=(1-w)/(z+a)+w/(z+b)
assert sp.simplify(Hs-Hp)==0
assert sp.simplify(h.subs(lf,ls)-sp.exp(-ls*t))==0
# For lambda_f>lambda_s, all weights nonnegative and standard parallel decay is physically allowed.
fn=sp.lambdify((t,c,lf,ls),h,'numpy');grad=sp.lambdify((t,c,lf,ls),[v*sp.diff(h,v) for v in [c,lf,ls]],'numpy')
params=np.array([.55,1.1,.03]);a0=params[0]+params[1];b0=params[2];w0=params[0]/(a0-b0)
grid=np.array([.04,.10,.25,.5,1.,2.,4.,7.,14.,30.,60.]);sigma=.02
schedules={'massed':[.04,.10,.25,.5],'spread':[.25,1,7,30]}

def local(par,ts):
 J=np.array(grad(np.array(ts),*par)).T; info=J.T@J/sigma**2;e=np.linalg.eigvalsh(info);D=np.linalg.slogdet(info)
 se=None if e[0]<1e-10 else np.sqrt(np.diag(np.linalg.inv(info))).tolist()
 return dict(logdet=float(D[1]) if D[0]>0 and e[0]>1e-12 else None,eigenvalues=e.tolist(),log_parameter_SE=se,condition_number=float(e[-1]/e[0]) if e[0]>1e-15 else None)
def design(par):
 ss=[]
 for ts in combinations(grid,4):
  r=local(par,ts);val=r['logdet'];ss.append((val if val is not None else -np.inf,ts,r))
 _,ts,r=max(ss,key=lambda e:e[0]);return {'schedule':list(ts),**r}
loc={'nominal':{**{k:local(params,v) for k,v in schedules.items()},'D_optimal_grid':design(params)},'near_equal_decay':{'params':[.55,.031,.03],'D_optimal_grid':design([.55,.031,.03])},'equal_decay':{'params':[.55,.03,.03],'spread':local([.55,.03,.03],schedules['spread'])}}
# A matched fast-store disruption at tau: fraction q removed from fast store in each model.
# delta-time d after disruption, serial-minus-parallel exactly -q*w*exp(-a*tau-b*d).
tau,d,q=sp.symbols('tau d q',positive=True)
diff=-q*sp.exp(-a*tau)*h.subs(t,d)+q*(1-w)*sp.exp(-a*(tau+d))
assert sp.simplify(diff+q*w*sp.exp(-a*tau-b*d))==0
fn_diff=sp.lambdify((tau,d,q,c,lf,ls),diff,'numpy')
pert=[{'disruption_at':float(t0),'observe_delta':float(dt),'difference':float(fn_diff(t0,dt,.5,*params))} for t0 in [.1,.5,1,2,4] for dt in [0,1,7,30]]
# Compare finite observation window prediction with other phenomenological curves (no noise, fixed y(0)=1).
T=np.array([0,.04,.10,.25,.5,1.]);truth=fn(T,*params);test=np.array([2.,7.,14.,30.,60.]);fits={}
for label,model,init in [('single_exponential',lambda t,p:np.exp(-np.exp(p[0])*t),[0]),('power_law',lambda t,p:(1+np.exp(p[0])*t)**(-np.exp(p[1])),[0,0])]:
 r=least_squares(lambda p:model(T,p)-truth,init,max_nfev=2000);pred=model(test,r.x);fits[label]={'params':np.exp(r.x).tolist(),'train_rmse':float(np.sqrt(np.mean((r.fun)**2))),'test':pred.tolist(),'test_rmse':float(np.sqrt(np.mean((pred-fn(test,*params))**2)))}
serial=fn(np.linspace(0,60,601),*params);parallel=(1-w0)*np.exp(-a0*np.linspace(0,60,601))+w0*np.exp(-b0*np.linspace(0,60,601));assert np.max(np.abs(serial-parallel))<1e-12
out={'params':params.tolist(),'parallel_fast_weight':1-w0,'parallel_slow_weight':w0,'serial_parallel_maxdiff':float(np.max(np.abs(serial-parallel))),'transfer_function':str(sp.factor(Hs)),'selective_disruption_formula':str(sp.factor(diff)),'local_design':loc,'perturbations':pert,'fit_early_only':fits,'test_days':test.tolist(),'true_delayed':fn(test,*params).tolist()}
with open('02_memory.json','w') as o:json.dump(out,o,indent=2)
print('parallel',w0,'maxdiff',out['serial_parallel_maxdiff']);print('design',loc);print('pert example',next(x for x in pert if x['disruption_at']==1 and x['observe_delta']==7));print('early fits',fits,'true',out['true_delayed'])
