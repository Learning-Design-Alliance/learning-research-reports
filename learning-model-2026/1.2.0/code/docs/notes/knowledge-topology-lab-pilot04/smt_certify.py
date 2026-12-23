"""Independent Z3 SMT-LIB encoding via the installed shared C library (no z3py needed)."""
import ctypes as C, ctypes.util, json
from pathlib import Path
from itertools import product
from pilot import Q, name
lib=C.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
for fn,rest,args in [('Z3_mk_config',C.c_void_p,[]),('Z3_mk_context',C.c_void_p,[C.c_void_p]),('Z3_del_config',None,[C.c_void_p]),('Z3_del_context',None,[C.c_void_p]),('Z3_eval_smtlib2_string',C.c_char_p,[C.c_void_p,C.c_char_p])]:
 f=getattr(lib,fn);f.restype=rest;f.argtypes=args

def z3(s):
 cfg=lib.Z3_mk_config();ctx=lib.Z3_mk_context(cfg);lib.Z3_del_config(cfg)
 result=lib.Z3_eval_smtlib2_string(ctx,s.encode()).decode();lib.Z3_del_context(ctx)
 return result.strip()

def bv(s):return '#x'+format(s,'x')
def OR(xs):return '(or '+' '.join(xs)+')' if xs else 'false'
def AND(xs):return '(and '+' '.join(xs)+')' if xs else 'true'
def NOT(x):return f'(not {x})'
def eq(a,b):return f'(= {a} {b})'
def call(m,s):return f'({m} {bv(s)})'

def encode(m):
 lines=[f'(declare-fun {m} ((_ BitVec 4)) Bool)']
 def claim(x):lines.append(f'(assert {x})')
 for s in [0,1,3,7,15]:claim(call(m,s))
 for a,b in product(range(16),repeat=2):
  if a|b not in [a,b]:claim(f'(=> {AND([call(m,a),call(m,b)])} {call(m,a|b)})')
 for s in range(1,16):claim(f'(=> {call(m,s)} {OR([call(m,s^(1<<i)) for i in range(4) if s>>i&1])})')
 for j,q in enumerate(Q):
  prev=bv(0)
  for k,a in enumerate(q):
   state=f'{m}_s_{j}_{k}';hit=f'{m}_h_{j}_{k}';t=f'(bvor {prev} {bv(1<<a)})'
   lines.append(f'(define-fun {state} () (_ BitVec 4) (ite ({m} {t}) {t} {prev}))')
   lines.append(f'(define-fun {hit} () Bool (not (= {state} {prev})))');prev=state
  lines.append(f'(define-fun {m}_yes_{j} () Bool {m}_h_{j}_{len(q)-1})')
  lines.append(f'(define-fun {m}_opt_{j} () Bool {AND([f"{m}_yes_{j}"]+[NOT(f"{m}_yes_{i}") for i,r in enumerate(Q) if len(r)<len(q)])})')
 return '\n'.join(lines)

names=list(map(name,Q));required=['G','AG','BG','CG','ABG','ACG','BCG','CBG'];output={};folder=Path('smt2');folder.mkdir(exist_ok=True)

def check(label,enc,condition,expect):
 s='(set-logic QF_UFBV)\n'+enc+'\n(assert '+condition+')\n(check-sat)\n'
 (folder/(label+'.smt2')).write_text(s)
 result=z3(s);assert result==expect,(label,result,expect)
 output[label]=result;print(label,result,flush=True)

# No family satisfying antimatroid + passive constraints can violate order dominance.
for a,b in [('BAG','ABG'),('CAG','ACG')]:
 check(a+'_not_dominated_by_'+b,encode('F'),AND([f'F_yes_{names.index(a)}',NOT(f'F_yes_{names.index(b)}')]),'unsat')
# In richer trace channel: each of 8 experiments has a pair of worlds that agree on ALL other
# experiments, and have disjoint sets of optimal curricula. Therefore it is indispensable
# even if all other 15 are run. This implies goal-only indispensability as well.
for qn in required:
 j=names.index(qn)
 equality=[eq(f'F_h_{i}_{k}',f'H_h_{i}_{k}') for i,q in enumerate(Q) if i!=j for k in range(len(q))]
 incompatible=[NOT(AND([f'F_opt_{i}',f'H_opt_{i}'])) for i in range(len(Q))]
 check('omit_'+qn,encode('F')+'\n'+encode('H'),AND(equality+incompatible),'sat')
Path('smt_results.json').write_text(json.dumps(output,indent=2))
