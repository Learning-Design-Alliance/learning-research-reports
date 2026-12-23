"""Property tests of the kernel's invariants (Hypothesis). Run: python3 -m pytest ktl/test_kernel.py -q
I1 every law sums to 1 exactly; I2 a world is never separable from itself; I3 separate is symmetric in verdict and tv;
I4 under a design gated on full prerequisite mastery, AND, OR, ADD and NONE gates give equal laws on every channel;
I5 Space.from_clauses with monotone clauses gives a learning space (union-closed and accessible)."""
import os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hypothesis import given, settings, strategies as st
from ktl.kernel import Gate, World, Design, Channel, Space, law, separate

fr = st.fractions(min_value=0, max_value=1, max_denominator=8)
kinds = st.sampled_from(['AND', 'OR', 'ADD', 'NONE'])


def world(kind, r, name=''):
    return World(3, [Gate('NONE', (), Fr(1, 2)), Gate('NONE', (), Fr(1, 2)), Gate(kind, (0, 1), r)], name=name)


def channel(s, g, f, log=True):
    return Channel('c', log_actions=log, log_responses=log, final=(0, 1, 2), slip=s, guess=g, flip=f)


@settings(max_examples=40, deadline=None)
@given(kinds, fr, fr, fr, fr, st.lists(st.integers(0, 2), min_size=1, max_size=4))
def test_law_sums_to_one_and_self(kind, r, s, g, f, seq):
    w = world(kind, r)
    ch, d = channel(s, g, f), Design.fixed(seq)
    assert sum(law(w, ch, d).values()) == 1
    assert separate(w, w, ch, d)['verdict'] == 'not separable'


@settings(max_examples=30, deadline=None)
@given(kinds, kinds, fr, fr, st.lists(st.integers(0, 2), min_size=1, max_size=3))
def test_symmetric(k1, k2, s, g, seq):
    w1, w2 = world(k1, Fr(1, 2)), world(k2, Fr(1, 2))
    ch, d = channel(s, g, Fr(0)), Design.fixed(seq)
    a, b = separate(w1, w2, ch, d), separate(w2, w1, ch, d)
    assert a['verdict'] == b['verdict'] and a.get('tv_exact') == b.get('tv_exact')


def gated(s, t):
    q = 0 if not s & 1 else 1 if not s & 2 else 2
    return [((q, None), Fr(1))]


@settings(max_examples=20, deadline=None)
@given(kinds, kinds, fr, fr, fr)
def test_full_gate_ties_every_gate(k1, k2, s, g, f):
    d = Design.state_policy(gated, 5, 'GATED')
    for log in (True, False):
        assert separate(world(k1, Fr(1, 2)), world(k2, Fr(1, 2)), channel(s, g, f, log), d)['verdict'] == 'not separable'


@settings(max_examples=40, deadline=None)
@given(st.dictionaries(st.integers(0, 3), st.lists(st.integers(0, 15), max_size=2), max_size=4))
def test_clauses_give_learning_space(cl):
    clauses = {q: [m & ~(1 << q) for m in v] for q, v in cl.items()}
    sp = Space.from_clauses(4, clauses)
    assert sp.union_closed() and sp.accessible()
