"""Independent bounded Z3 checks via shared library; save raw SMT-LIB inputs.
No Lean installed. These are finite satisfiability checks, not general theorem certification.
"""
import ctypes as C,ctypes.util,json
from pathlib import Path
from itertools import combinations,product
lib=C.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
for fn,ret,args in [('Z3_mk_config',C.c_void_p,[]),('Z3_mk_context',C.c_void_p,[C.c_void_p]),('Z3_del_config',None,[C.c_void_p]),('Z3_del_context',None,[C.c_void_p]),('Z3_eval_smtlib2_string',C.c_char_p,[C.c_void_p,C.c_char_p])]:
 f=getattr(lib,fn);f.restype=ret;f.argtypes=args

def z3(s):
 cfg=lib.Z3_mk_config();ctx=lib.Z3_mk_context(cfg);lib.Z3_del_config(cfg)
 r=lib.Z3_eval_smtlib2_string(ctx,s.encode()).decode();lib.Z3_del_context(ctx);return r.strip()

def OR(xs):return '(or '+' '.join(xs)+')' if xs else 'false'
def AND(xs):return '(and '+' '.join(xs)+')' if xs else 'true'
def NOT(x):return f'(not {x})'
def eq(a,b):return f'(= {a} {b})'
def bits(s,n=4):return '#b'+format(s,f'0{n}b')
def call(x):return '(F '+(bits(x) if isinstance(x,int) else x)+')'
def assert_(x):return '(assert '+x+')'
def encF():
 parts=['(declare-fun F ((_ BitVec 4)) Bool)',assert_(call(0)),assert_(call(15))]
 for a,b in product(range(16),repeat=2):
  if a|b not in [a,b]:parts.append(assert_(f'(=> {AND([call(a),call(b)])} {call(a|b)})'))
 for s in range(1,16):parts.append(assert_(f'(=> {call(s)} {OR([call(s^(1<<i)) for i in range(4) if s>>i&1])})'))
 return '\n'.join(parts)
folder=Path('smt2');folder.mkdir(exist_ok=True);result={}
def check(label,enc,condition,expect):
 s='(set-logic QF_UFBV)\n'+enc+'\n'+assert_(condition)+'\n(check-sat)\n';(folder/(label+'.smt2')).write_text(s)
 r=z3(s);assert r==expect,(label,r);result[label]=r;print(label,r,flush=True)

# Does there exist an antimatroid where merging A,B into AND preserves all named micro actions?
# Fix pair by permutation symmetry. Code outside bits intact, set bit 0 iff both mastered.
step='(define-fun step ((s (_ BitVec 4)) (a (_ BitVec 4))) (_ BitVec 4) (ite (F (bvor s a)) (bvor s a) s))'
pi='(define-fun pi ((s (_ BitVec 4))) (_ BitVec 4) (bvor (bvand s #b1100) (ite (= (bvand s #b0011) #b0011) #b0001 #b0000)))'
constraints=[];macro=[]
for s,t in combinations(range(16),2):
 if (s&12,int(s&3==3))!=(t&12,int(t&3==3)):continue
 a,b=bits(s),bits(t);c=AND([call(s),call(t)])
 for i in range(4):constraints.append(f'(=> {c} (= (pi (step {a} {bits(1<<i)})) (pi (step {b} {bits(1<<i)}))))')
 for i in [2,3]:macro.append(f'(=> {c} (= (pi (step {a} {bits(1<<i)})) (pi (step {b} {bits(1<<i)}))))')
 macro.append(f'(=> {c} (= (pi (step (step {a} #b0001) #b0010)) (pi (step (step {b} #b0001) #b0010))))')
check('AND_merge_fine_commutation_counterexample',encF()+'\n'+step+'\n'+pi,AND(constraints),'unsat')
check('AND_merge_macro_commutation_exists',encF()+'\n'+step+'\n'+pi,AND(macro),'sat')

# Verify sharp k-projection distance bound for n=4, arbitrary true S, target D. Encode a purported
# approximate T in raw join such that no feasible W superset S with goal within |T-S|+n-k.
pop='(define-fun pop ((v (_ BitVec 4))) (_ BitVec 4) (bvadd '+' '.join(f'(ite (= (bvand v {bits(1<<i)}) {bits(1<<i)}) #b0001 #b0000)' for i in range(4))+'))'
# SMT-LIB bvadd is left-associative variadic in Z3.
for k in [1,2,3,4]:
 enc=encF()+'\n'+pop+'\n(declare-const S (_ BitVec 4))\n(declare-const T (_ BitVec 4))'
 cons=[call('S'),eq('(bvand S T)','S'),eq('(bvand S #b1000)','#b0000'),eq('(bvand T #b1000)','#b1000')]
 for c in combinations(range(4),k):
  m=sum(1<<i for i in c);cons.append(OR([AND([call(x),eq(f'(bvand T {bits(m)})',bits(x&m))]) for x in range(16)]))
 bound=f'(bvadd (pop (bvand T (bvnot S))) {bits(4-k)})'
 for w in range(8,16):
  cons.append(f'(=> {AND([call(w),eq(f"(bvand S {bits(w)})", "S")])} (bvugt (pop (bvand {bits(w)} (bvnot S))) {bound}))')
 check(f'projection_bound_violation_k{k}',enc,AND(cons),'unsat')

# Verify tree-shaped context witness from lab 3, using independent SMT variables.
case=json.load(open('03_context.json'))['examples']['tree'];F=case['family'];E=case['contexts'];enc='(declare-const X (_ BitVec 5))'
allowed=OR([eq('X',bits(s,5)) for s in F])
cs=[NOT(eq(f'(bvand X {bits(1<<a|1<<b,5)})',bits(0,5))) for a,b in E] # overwritten below: XOR
cs=[OR([eq(f'(bvand X {bits((1<<a)|(1<<b),5)})',bits(1<<a,5)),eq(f'(bvand X {bits((1<<a)|(1<<b),5)})',bits(1<<b,5))]) for a,b in E]
check('tree_context_unconstrained',enc,AND(cs),'sat')
check('tree_context_with_knowledge_topology',enc,AND([allowed]+cs),'unsat')
for i,(a,b) in enumerate(E):
 for node in [a,b]:
  check(f'tree_context_local_{i}_{node}',enc,AND([allowed,eq(f'(bvand X {bits((1<<a)|(1<<b),5)})',bits(1<<node,5))]),'sat')
# Witness has minimum repair exactly 1: test a specific known-deletion option via direct finite search, then Z3.
delidx=next(i for i in range(len(E)) if any(sum(((s>>a&1)+(s>>b&1))!=1 for j,(a,b) in enumerate(E) if j!=i)==0 for s in F))
check('tree_context_remove_one',enc,AND([allowed]+[q for i,q in enumerate(cs) if i!=delidx]),'sat')
Path('06_verify.json').write_text(json.dumps(result,indent=2))
