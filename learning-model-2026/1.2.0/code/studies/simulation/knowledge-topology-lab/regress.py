"""Regression runner for the knowledge topology lab's pilot bundles (KTL M0).

Reads no corpus: every bundle is a self-contained exact-finite or toy-simulation script from
docs/notes/knowledge-topology-lab-*/ (committed verbatim, 18 Dec 2026). The lab treats them as regression fixtures,
not findings (plan §7, David 18 Dec).

For each bundle in fixtures/bundles.json:
  1. copy the listed scripts (only those) into a fresh scratch run folder;
  2. run the commands in order with this interpreter (inputs a later script reads are regenerated, never copied);
     (a bundle's `dirs` are copied whole first, e.g. the M1 kernel package ktl/ for the map-row scripts, and its
     `mkdirs` created empty, for scripts that write into a folder without creating it);
  3. compare each output JSON with the committed one, and each generated .smt2 file with the committed one byte for
     byte where the bundle has an smt2/ folder.

Comparison rules (plan §6): ints, strings and bools exact; floats within float_tol (absolute or relative); timing keys
(ignore_keys) skipped; label_keys name a sibling list label of a tied argmax (e.g. a family
whose gain is all round-off) and are skipped once their value key is present and compared; dicts under argmin_keys carry the label of a possibly tied argmin and compare by their value key
only (the label is reported, not failed). The ctypes Z3 scripts load libz3.so.4; the run folder links the z3-solver
package's libz3.so under that name (Z3 version printed in the result).

Usage:
  python3 regress.py                      # every bundle
  python3 regress.py --only pilot04 labs-05-10
  python3 regress.py --out out/regress.json
  python3 regress.py --self-test          # the comparator's own check (also run before every regression)
Each pilot bundle ran in under a minute on 18 Dec; the C3 map row (c3_paired_worlds.py) takes about 11 minutes on four
cores. The whole set stays under 30 minutes, so no checkpointing is needed (CHECKPOINT=short).
Exit status 1 if any bundle fails.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time, filecmp
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SPEC = json.loads((HERE / 'fixtures' / 'bundles.json').read_text())


def compare(a, b, path, tol, ignore, argmin, diffs, notes, labels=None):
    labels = labels or {}
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = f'{path}.{k}'
            if k in ignore:
                continue
            if k in labels and k in a and k in b:
                # label of a possibly tied argmax: its value (a sibling, compared in this same loop) must exist
                sib = a
                for part in labels[k].split('.'):
                    sib = sib.get(part) if isinstance(sib, dict) else None
                if sib is None:
                    diffs.append(f'{p}: label key without its value key {labels[k]}')
                elif a[k] != b[k]:
                    notes.append(f'{p}: tied-argmax label differs, value {labels[k]} compared')
                continue
            if k not in a or k not in b:
                diffs.append(f'{p}: key only in {"committed" if k in a else "rerun"}')
                continue
            if k in argmin and isinstance(a[k], dict) and isinstance(b[k], dict):
                vk = argmin[k]
                compare(a[k].get(vk), b[k].get(vk), f'{p}.{vk}', tol, ignore, argmin, diffs, notes, labels)
                if {x: y for x, y in a[k].items() if x != vk} != {x: y for x, y in b[k].items() if x != vk}:
                    notes.append(f'{p}: tied-argmin label differs, value equal')
                continue
            compare(a[k], b[k], p, tol, ignore, argmin, diffs, notes, labels)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append(f'{path}: length {len(a)} vs {len(b)}')
            return
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f'{path}[{i}]', tol, ignore, argmin, diffs, notes, labels)
    elif isinstance(a, bool) or isinstance(b, bool):
        if a is not b:
            diffs.append(f'{path}: {a!r} vs {b!r}')
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, int) and isinstance(b, int):
            if a != b:
                diffs.append(f'{path}: {a} vs {b}')
        else:
            d = abs(a - b)
            if d > tol and d > tol * max(abs(a), abs(b)):
                diffs.append(f'{path}: {a!r} vs {b!r}')
            elif a != b:
                notes.append(('float', d))
    elif a != b:
        diffs.append(f'{path}: {str(a)[:80]!r} vs {str(b)[:80]!r}')


def self_test():
    """The comparator must fail on a real difference and pass on the tolerated ones."""
    def diff(a, b, **k):
        d, n = [], []
        compare(a, b, '$', 1e-8, set(k.get('ignore', [])), k.get('argmin', {}), d, n, k.get('labels', {}))
        return d
    assert diff({'x': 1.0}, {'x': 1.0 + 1e-12}) == []
    assert diff({'x': 1.0}, {'x': 1.001})
    assert diff({'x': 3}, {'x': 4})
    assert diff({'x': [1, 2]}, {'x': [1, 2, 3]})
    assert diff({'x': True}, {'x': False})
    assert diff({'x': 'sat'}, {'x': 'unsat'})
    assert diff({'seconds': 1.0}, {'seconds': 9.0}, ignore=['seconds']) == []
    w = {'family': [1], 'terminal': .5}
    assert diff({'w': w}, {'w': {'family': [2], 'terminal': .5}}, argmin={'w': 'terminal'}) == []
    assert diff({'w': w}, {'w': {'family': [2], 'terminal': .6}}, argmin={'w': 'terminal'})
    g = {'gain': {'max': 1e-16}, 'fam': [1, 2]}
    assert diff(g, {'gain': {'max': 1e-16}, 'fam': [3]}, labels={'fam': 'gain.max'}) == []
    assert diff(g, {'gain': {'max': .2}, 'fam': [3]}, labels={'fam': 'gain.max'})
    assert diff({'fam': [1]}, {'fam': [2]}, labels={'fam': 'gain.max'})
    print('self-test passed: comparator fails on 8 planted differences, passes on 4 tolerated ones')


def run_bundle(b, tol, keep):
    src = REPO / b['source']
    work = Path(tempfile.mkdtemp(prefix=f'ktl-{b["id"]}-'))
    for d in b.get('dirs', []):
        shutil.copytree(src / d, work / d, ignore=shutil.ignore_patterns('__pycache__', '.pytest_cache'))
    for dst, srcpath in b.get('inputs', {}).items():  # files a bundle reads from an earlier bundle (repo paths)
        (work / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / srcpath, work / dst)
    for d in b.get('mkdirs', []):  # empty output folders a bundle's scripts expect to exist (e.g. smt2/)
        (work / d).mkdir(parents=True, exist_ok=True)
    for s in b['scripts']:
        (work / s).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / s, work / s)
    env = dict(os.environ)
    env.update(b.get('env', {}))
    import z3
    zlib = Path(z3.__file__).parent / 'lib' / 'libz3.so'
    (work / 'libz3.so.4').symlink_to(zlib)
    env['LD_LIBRARY_PATH'] = str(work) + (':' + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
    res = {'bundle': b['id'], 'source': b['source'], 'commands': [], 'outputs': {}}
    t0 = time.time()
    for cmd in b['commands']:
        t = time.time()
        p = subprocess.run([sys.executable] + cmd, cwd=work, env=env, capture_output=True, text=True)
        res['commands'].append({'cmd': cmd, 'returncode': p.returncode, 'seconds': round(time.time() - t, 1),
                                'stderr_tail': p.stderr[-400:] if p.returncode else ''})
        if p.returncode:
            res['verdict'] = 'FAIL (command error)'
            res['seconds'] = round(time.time() - t0, 1)
            return res, work
    ok = True
    for o in b['outputs']:
        committed, rerun = src / o, work / o
        if not rerun.exists():
            res['outputs'][o] = {'verdict': 'FAIL', 'diffs': ['not written']}
            ok = False
            continue
        if committed.read_bytes() == rerun.read_bytes():
            res['outputs'][o] = {'verdict': 'byte-identical'}
            continue
        diffs, notes = [], []
        compare(json.loads(committed.read_text()), json.loads(rerun.read_text()), '$', tol,
                set(b.get('ignore_keys', [])), b.get('argmin_keys', {}), diffs, notes,
                b.get('label_keys', {}))
        fl = [n[1] for n in notes if isinstance(n, tuple)]
        labels = [n for n in notes if not isinstance(n, tuple)]
        r = {'verdict': 'FAIL' if diffs else 'pass within tolerance', 'diffs': diffs[:20], 'n_diffs': len(diffs),
             'floats_differing': len(fl), 'max_float_diff': max(fl) if fl else 0.0, 'tied_argmin_labels': labels}
        res['outputs'][o] = r
        ok = ok and not diffs
    if b.get('smt2_dir'):
        cdir, rdir = src / b['smt2_dir'], work / b['smt2_dir']
        names = sorted(x.name for x in cdir.glob('*.smt2'))
        same = [n for n in names if (rdir / n).exists() and filecmp.cmp(cdir / n, rdir / n, shallow=False)]
        res['smt2'] = {'committed': len(names), 'identical': len(same),
                       'differ_or_missing': sorted(set(names) - set(same)), 'z3': z3.get_version_string()}
        ok = ok and len(same) == len(names)
    res['verdict'] = 'PASS' if ok else 'FAIL'
    if b.get('not_run'):
        res['not_run'] = b['not_run']
    res['seconds'] = round(time.time() - t0, 1)
    return res, work


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--out', default=None)
    ap.add_argument('--keep', action='store_true', help='keep the scratch run folders')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args()
    self_test()
    if a.self_test:
        return
    results = []
    for b in SPEC['bundles']:
        if a.only and b['id'] not in a.only:
            continue
        r, work = run_bundle(b, SPEC['float_tol'], a.keep)
        print(f"{r['bundle']:16s} {r['verdict']:24s} {r['seconds']:7.1f}s", flush=True)
        for o, v in r['outputs'].items():
            if v['verdict'] != 'byte-identical':
                print(f"    {o}: {v['verdict']} floats_differing={v.get('floats_differing')} "
                      f"max={v.get('max_float_diff', 0):.1e} labels={len(v.get('tied_argmin_labels', []))} "
                      f"{v.get('diffs', [])[:3]}", flush=True)
        if 'smt2' in r:
            print(f"    smt2: {r['smt2']['identical']}/{r['smt2']['committed']} identical (z3 {r['smt2']['z3']})")
        for c in r['commands']:
            if c['returncode']:
                print('    ERROR', c['cmd'], c['stderr_tail'])
        results.append(r)
        if a.keep:
            r['work'] = str(work)
        else:
            shutil.rmtree(work, ignore_errors=True)
    import platform, numpy, scipy, sympy, z3
    summary = {'python': platform.python_version(), 'numpy': numpy.__version__, 'scipy': scipy.__version__,
               'sympy': sympy.__version__, 'z3': z3.get_version_string(), 'float_tol': SPEC['float_tol'],
               'bundles': results, 'all_pass': all(r['verdict'] == 'PASS' for r in results)}
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(summary, indent=2) + '\n')
    sys.exit(0 if summary['all_pass'] else 1)


if __name__ == '__main__':
    main()
