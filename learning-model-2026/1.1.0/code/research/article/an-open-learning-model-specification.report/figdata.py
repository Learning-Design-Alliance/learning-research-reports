"""
figdata.py: the interactive versions of the learning-model-2026 article's Figures 1 and 2, drawn from
LearnerSim's model explorer at the commit the release file pins (artifact `model-views`), so the report
cannot drift from it:

  lm-steps       Figure 1, how learning is modeled: the seven steps from the learner's arrival to the claims made,
                 each part with the process-model entries behind it, shaded and patterned by the weakest support
                 tier among those that run by default, the tier also named in words (never colour alone). The
                 explorer's own lists (tools/build_explorer.py DIAGRAM_PARTS and DIAGRAM_STEPS).
  lm-subsystems  Figure 2, the subsystems: model/flight.yaml's subsystems, the connections between their process
                 models and the part of the school day each process model runs in, as build_explorer.py computes
                 them from subsystems.py's phase split.

Both come from the JSON data block of the explorer page at the pinned commit (site/explorer.html; site/index.html
before the explorer moved there after f95eea9, with its data unchanged). ls-views.yaml beside this file is the
extract the report is built from: it records the commit, the page and the page's SHA-256 there. At build, the
extract's commit must be the release file's pin, and where a LearnerSim checkout holds that commit
($LSIM_ROOT, else ../LearnerSim beside this repository, else ../learning-simulator), the extract is made again from it and must be
identical. ls-labels.yaml holds the readers' labels (phase labels, the definitions of every symbol in the step
equations, the support tiers' display labels) from tools/build_explorer.py at LABELS_COMMIT, the pinned commit.

    python3 figdata.py --write          write ls-views.yaml from LearnerSim at the pinned commit
    python3 figdata.py --write-labels   write ls-labels.yaml from LearnerSim at LABELS_COMMIT
    python3 figdata.py --check          exit 1 unless both are the extracts at their commits

The article prints the static figures (research/article/figures/learning-model-2026-*.png, drawn by
studies/simulation/learnersim-v1/explorer_figures.py from the same extracts and the same layout, BOXES and FLOWS
below). INTERACTIVE maps each to its PNG, so the report shows the interactive view in its place; build() returns
each view's HTML (static SVG and tables, readable with no script) and the data figures.js uses to add the light
interaction (step through the picture; open a subsystem).
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RELEASE_FILE = ROOT / "research/wiki/research/releases/learning-model-2026/1.0.0.yaml"
SNAP = HERE / "ls-views.yaml"
LABELS = HERE / "ls-labels.yaml"
# The readers' labels (phase labels, the definitions of every symbol in the seven step equations, the support tiers'
# display labels), extracted from tools/build_explorer.py at LABELS_COMMIT, the commit the release file pins (0119d08
# in LearnerSim since the repin of corrections 12; f95eea9 from corrections 9; c79d80f in the development repository
# from corrections 7; the labels are the same at all three). Where the pinned page carries its own copies, they are used and must agree with
# ls-labels.yaml.
LABELS_COMMIT = "0119d08"
STAMP = "# LDA-" "EMBARGO: embargoed research; may not enter learning-wiki until board/patent_gate.py --lift clears this release"
REPO = "https://github.com/Learning-Design-Alliance/LearnerSim"
TIERS = ["direct", "inferred", "insufficient"]


# --------------------------------------------------------------------------- the pinned extract

def pinned() -> str:
    rel = yaml.safe_load(RELEASE_FILE.read_text())
    art = next((a for a in rel.get("artifacts") or [] if a.get("id") == "model-views"), None)
    if not art:
        sys.exit("figdata: the release file has no artifact model-views (the pinned LearnerSim commit)")
    m = re.fullmatch(re.escape(REPO) + r"@([0-9a-f]{40})", art["location"]["ref"])
    if not m:
        sys.exit(f"figdata: artifact model-views ref {art['location']['ref']!r} is not {REPO}@<40-hex commit>")
    return m.group(1)


def ls_root() -> Path:
    if os.environ.get("LSIM_ROOT"):
        return Path(os.environ["LSIM_ROOT"])
    near = [ROOT.parent / d for d in ("LearnerSim", "learning-simulator")]
    return next((d for d in near if (d / ".git").exists()), near[0])


def explorer_page(commit: str, ls: Path) -> tuple[str, bytes]:
    """The explorer page at a commit: site/explorer.html, or site/index.html where the explorer was before it moved."""
    for path in ("site/explorer.html", "site/index.html"):
        r = subprocess.run(["git", "-C", str(ls), "show", f"{commit}:{path}"], capture_output=True)
        if r.returncode == 0 and b'<script id="data" type="application/json">' in r.stdout:
            return path, r.stdout
    sys.exit(f"figdata: no explorer page with a data block at {commit} in {ls}")


def extract(commit: str, ls: Path) -> dict:
    source, page = explorer_page(commit, ls)
    m = re.search(rb'<script id="data" type="application/json">(.*?)</script>', page, re.S)
    d = json.loads(m.group(1).decode())
    mechs = {x["id"]: {"title": x.get("title") or "", "tier": x.get("support_tier") or "insufficient",
                       "rung": x.get("rung") or "none", "off": bool(x.get("off")), "block": x.get("block") or ""}
             for x in d["mechanisms"]}
    dg, ss = d["diagram"], d["subsystems"]
    return {
        "commit": commit, "source": source, "source_sha256": hashlib.sha256(page).hexdigest(),
        "generated_by": d["meta"].get("generated_by"), "mechanisms": mechs,
        "diagram": {"parts": dg["parts"], "rule": dg["rule"],
                    "steps": [{k: s.get(k) for k in ("title", "parts", "flows", "body", "eq", "records", "index", "defs")
                               if k in s or k in ("title", "parts", "flows", "body", "eq", "records")}
                              for s in dg["steps"]]},
        "subsystems": {k: ss[k] for k in ("groups", "links", "phases", "units", "loops", "summary", "phase_labels")
                       if k in ss or k != "phase_labels"},
    }


def extract_labels(commit: str, ls: Path) -> dict:
    import ast
    src = subprocess.run(["git", "-C", str(ls), "show", f"{commit}:tools/build_explorer.py"], capture_output=True,
                         check=True).stdout.decode()
    full = subprocess.run(["git", "-C", str(ls), "rev-parse", commit], capture_output=True, check=True,
                          text=True).stdout.strip()
    want = {"PHASE_LABELS": "phase_labels", "STEP_TERMS": "step_terms", "TIER_LABELS": "tier_labels"}
    out = {"commit": full, "source": "tools/build_explorer.py"}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) in want:
            out[want[node.targets[0].id]] = ast.literal_eval(node.value)
    missing = [v for v in want.values() if v not in out]
    if missing:
        sys.exit(f"figdata: tools/build_explorer.py at {commit} has no {missing}")
    return out


def labels(snap: dict | None = None) -> dict:
    """The readers' labels: the pinned extract's own where it carries them, else ls-labels.yaml."""
    lab = json.loads("\n".join(l for l in LABELS.read_text().splitlines() if not l.startswith("#")))
    if snap:
        own = snap["subsystems"].get("phase_labels")
        if own and any(lab["phase_labels"].get(k) != v for k, v in own.items()):
            sys.exit("figdata: the pinned extract's phase labels differ from ls-labels.yaml: run --write-labels")
    return lab


def dump(snap: dict) -> str:
    return STAMP + "\n" + json.dumps(snap, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def load() -> dict:
    text = SNAP.read_text()
    snap = json.loads("\n".join(l for l in text.splitlines() if not l.startswith("#")))
    pin = pinned()
    if snap["commit"] != pin:
        sys.exit(f"figdata: ls-views.yaml is the extract at {snap['commit'][:12]}, the release file pins {pin[:12]}: "
                 f"run python3 {Path(__file__).relative_to(ROOT)} --write")
    ls = ls_root()
    if (ls / ".git").exists():
        ok = subprocess.run(["git", "-C", str(ls), "cat-file", "-e", f"{pin}^{{commit}}"], capture_output=True)
        if ok.returncode == 0 and dump(extract(pin, ls)) != text:
            sys.exit(f"figdata: ls-views.yaml differs from the explorer at {pin[:12]} in {ls}: run --write")
    return snap


# --------------------------------------------------------------------------- shared

def esc(s) -> str:
    return html.escape(str(s), quote=True)


def rec_name(snap, rid) -> str:
    return snap["mechanisms"].get(rid, {}).get("title") or rid.replace("-", " ").capitalize()


STYLE = """<style>
.lmv .lmv-scroll{overflow-x:auto}
.lmv svg{display:block;min-width:620px}
.lmv .p-box{stroke:var(--ink2);stroke-width:1.4}
.lmv .p-outer{fill:none;stroke:var(--ink2);stroke-width:1.4}
.lmv .t-direct{fill:color-mix(in srgb,var(--s3) 22%,var(--surface));stroke:var(--s3)}
.lmv .t-inferred{fill:color-mix(in srgb,var(--s1) 18%,var(--surface));stroke:var(--s1)}
.lmv .t-insufficient{fill:color-mix(in srgb,var(--s2) 20%,var(--surface));stroke:var(--s2)}
.lmv .t-none{fill:var(--bg);stroke:var(--muted);stroke-dasharray:5 4}
.lmv .t-direct,.lmv .t-inferred,.lmv .t-insufficient{fill:var(--surface)}
.lmv .v-t{fill:var(--ink);font-weight:600;font-size:15px}
.lmv .v-s{fill:var(--ink2);font-size:13px}
.lmv .v-n{fill:var(--muted);font-size:12px}
.lmv .p-lab{fill:var(--surface);stroke:none}
.lmv .pat-line-inferred{stroke:var(--s1);stroke-width:1.4}
.lmv .pat-dot-insufficient{fill:var(--s2)}
.lmv .flow{fill:none;stroke:var(--ink2);stroke-width:1.8}
.lmv .flow.open{stroke-dasharray:6 5}
.lmv .ah{fill:var(--ink2)}
.lmv .part,.lmv .flow,.lmv .flab{transition:opacity .2s}
.lmv .flow.dim{opacity:.2}
.lmv .part.dim .p-box,.lmv .part.dim .p-pat{opacity:.25}
.lmv .flow.on{stroke:var(--accent);stroke-width:3}
.lmv .part.sel .p-box{stroke-width:3}
.lmv .part{cursor:pointer}
.lmv .s-edge{fill:none;stroke:var(--muted);stroke-opacity:.3}
.lmv .s-edge.in{stroke:var(--s1);stroke-opacity:1}
.lmv .s-edge.out{stroke:var(--s2);stroke-opacity:1;stroke-dasharray:7 4}
.lmv table.lmv-tab caption{text-align:left;font-weight:600;color:var(--ink);padding:4px 0}
.lmv .s-node rect{fill:var(--surface);stroke:var(--accent);stroke-width:1.4}
.lmv .s-node.un rect{stroke:var(--muted);stroke-dasharray:5 4}
.lmv .s-node.sel rect{stroke-width:3;fill:var(--accent-soft)}
.lmv .s-node{cursor:pointer}
.lmv .lmv-key svg{margin-right:4px;vertical-align:middle}
.lmv .lmv-key{display:flex;flex-wrap:wrap;gap:6px 16px;font:12.5px system-ui,sans-serif;color:var(--ink2);margin:8px 2px}
.lmv .lmv-key i{display:inline-block;width:14px;height:10px;border-radius:2px;vertical-align:middle;margin-right:5px;border:1px solid}
.lmv .lmv-panel{font:14px system-ui,sans-serif;color:var(--ink);margin-top:8px}
.lmv .lmv-btns{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.lmv .lmv-btns button{min-width:34px;height:32px;border:1px solid var(--rule);border-radius:6px;background:var(--surface);color:var(--ink);font:13px system-ui,sans-serif;cursor:pointer}
.lmv .lmv-btns button[aria-pressed="true"]{background:var(--accent);color:var(--surface);border-color:var(--accent)}
.lmv .lmv-panel h4{margin:6px 0 4px;font-size:15px}
.lmv .lmv-panel p{margin:4px 0}
.lmv .lmv-panel ul{margin:4px 0 0 18px;padding:0}
.lmv .lmv-eq{color:var(--ink2);font-family:Georgia,serif;margin:4px 0}
.lmv .lmv-defs{margin:4px 0;display:grid;grid-template-columns:max-content 1fr;gap:2px 10px}
.lmv .lmv-defs dt{font-family:Georgia,serif;color:var(--ink)}
.lmv .lmv-defs dd{margin:0;color:var(--ink2)}
.lmv .lmv-idx{color:var(--ink2)}
.lmv table.lmv-tab{border-collapse:collapse;font:12.5px system-ui,sans-serif;margin-top:8px;width:100%}
.lmv table.lmv-tab th,.lmv table.lmv-tab td{border-bottom:1px solid var(--rule);padding:3px 6px;text-align:center}
.lmv table.lmv-tab th:first-child,.lmv table.lmv-tab td:first-child{text-align:left}
.lmv details{font:13px system-ui,sans-serif;margin-top:6px}
.lmv figcaption.lmv-cap{font:13px system-ui,sans-serif;color:var(--ink2);margin-top:8px;line-height:1.45}
@media print{.lmv .lmv-panel{display:none}}
</style>"""


def arrowhead(mid: str) -> str:
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" '
            f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="ah"/></marker>')


TIER_PATTERN = {"direct": "no pattern", "inferred": "diagonal lines", "insufficient": "dots"}


def tier_key(lab: dict) -> str:
    tl = lab["tier_labels"]
    items = [("t-direct", f"{tl['direct']} ({TIER_PATTERN['direct']})"),
             ("t-inferred", f"{tl['inferred']} ({TIER_PATTERN['inferred']})"),
             ("t-insufficient", f"{tl['insufficient']} ({TIER_PATTERN['insufficient']})"),
             ("t-none", "no process model (grey, dashed edge)")]
    return ('<div class="lmv-key">' + "".join(
        f'<span><svg width="16" height="12" style="min-width:0;width:16px;display:inline" aria-hidden="true">'
        f'<rect class="{c}" x="1" y="1" width="14" height="10" rx="2"/>'
        + (f'<rect x="1" y="1" width="14" height="10" rx="2" fill="url(#pat-{c[2:]})" stroke="none"/>'
           if c in ("t-inferred", "t-insufficient") else "")
        + f'</svg> {esc(txt)}</span>' for c, txt in items)
        + '<span><svg width="26" height="10" style="min-width:0;width:26px;display:inline" aria-hidden="true"><line x1="0" y1="5" '
          'x2="26" y2="5" class="flow open"/></svg> not run in version 1</span></div>')


def patterns_defs() -> str:
    return ('<pattern id="pat-inferred" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="8" class="pat-line-inferred"/></pattern>'
            '<pattern id="pat-insufficient" width="8" height="8" patternUnits="userSpaceOnUse">'
            '<circle cx="4" cy="4" r="1.3" class="pat-dot-insufficient"/></pattern>')


# --------------------------------------------------------------------------- view 1: the seven steps

# Where each part of the explorer's picture sits here (x, y, w, h, title, subtitle); the explorer draws the
# same parts with more detail. "learner" is the outer box; "inter" (the layers sharing components) is drawn
# by the layers themselves and has no box of its own.
BOXES = {
    "plane-know": (36, 56, 360, 92, "Knowledge", "knowledge components, chunks, misconceptions"),
    "plane-belief": (36, 162, 360, 80, "Beliefs and values", "self-concept, value, belonging, goals"),
    "plane-today": (36, 256, 360, 72, "State that day", "effort, focus, fatigue"),
    "traits": (36, 374, 360, 72, "Traits and home", "conscientiousness; family resources, help"),
    "body": (36, 460, 360, 72, "Body", "a capacity that grows with age; senses"),
    "context": (500, 16, 444, 112, "Context", "incentives, class and peers, calendar"),
    "task": (500, 190, 210, 148, "Task", "needs knowledge components"),
    "instrument": (734, 190, 210, 148, "Instrument", "items, raters, guessing"),
    "estimate": (500, 400, 210, 144, "Estimate", "belief about the state"),
    "claims": (734, 400, 210, 144, "Claims", "a level, under conditions"),
}
# Flows: path, label and its position. f-choose is drawn dashed: in version 1 the state estimate does not
# feed the simulated platform's choices (the article's Section 4.1).
FLOWS = {
    "f-incent": ("M500,72 C446,72 452,200 400,204", "incentives", (432, 62)),
    "f-cond": ("M605,128 L605,186", "conditions", (612, 162)),
    "f-meet": ("M398,104 C452,104 446,214 497,214", "meets", (404, 94)),
    "f-today": ("M398,292 C450,292 450,300 497,300", "state", (420, 318)),
    "f-perf": ("M710,262 L731,262", "answer", (706, 284)),
    "f-obs": ("M839,338 C839,372 640,366 620,397", "observed", (734, 378)),
    "f-claim": ("M710,472 L731,472", "", (0, 0)),
    "f-choose": ("M560,400 L560,341", "next task", (566, 376)),
    "f-practice": ("M499,326 C440,326 452,134 400,134", "practice", (452, 246)),
}


def steps_inner(snap: dict) -> str:
    lab = labels(snap)
    tl = lab["tier_labels"]
    dg = snap["diagram"]
    parts = dg["parts"]
    svg = ['<svg viewBox="0 0 960 560" role="img" aria-labelledby="lms-t lms-d">',
           '<title id="lms-t">How learning is modeled, in seven steps</title>',
           '<desc id="lms-d">A learner with three layers (knowledge, beliefs and values, state that day) above traits, '
           'home and the body meets a task set in a context; an instrument observes the answer; an estimate is '
           'updated and claims are made. Practice changes the learner. Each box names its number of entries and the '
           'weakest support tier among them, in words.</desc>',
           f"<defs>{arrowhead('lms-ah')}{patterns_defs()}</defs>",
           '<g class="part" data-part="learner"><rect class="p-outer" x="16" y="16" width="400" height="528" rx="10"/>'
           '<text class="v-t" x="34" y="42">Learner</text></g>']
    for pid, (x, y, w, h, t, sub) in BOXES.items():
        p = parts.get(pid, {"records": [], "tier": "none"})
        n = len(p["records"])
        tier = p["tier"]
        word = tl.get(tier, tier).split(":")[0] if tier != "none" else ""
        count = (f"{n} entr{'ies' if n != 1 else 'y'} · {word}" if n else "no process model")
        pat = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#pat-{tier})" stroke="none" '
               f'class="p-pat"/>' if tier in ("inferred", "insufficient") else "")
        svg.append(f'<g class="part" data-part="{pid}" tabindex="0" role="button" aria-label="{esc(t)}: {esc(count)}">'
                   f'<rect class="p-box t-{esc(tier)}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>{pat}'
                   f'<rect class="p-lab" x="{x + 6}" y="{y + 6}" width="{w - 12}" height="46" rx="4"/>'
                   f'<rect class="p-lab" x="{x + 6}" y="{y + h - 28}" width="{w - 12}" height="22" rx="4"/>'
                   f'<text class="v-t" x="{x + 14}" y="{y + 24}">{esc(t)}</text>'
                   f'<text class="v-s" x="{x + 14}" y="{y + 44}">{esc(sub)}</text>'
                   f'<text class="v-n" x="{x + 14}" y="{y + h - 12}">{esc(count)}</text></g>')
    for fid, (d, labl, (lx, ly)) in FLOWS.items():
        cls = "flow open" if fid == "f-choose" else "flow"
        svg.append(f'<path class="{cls}" data-flow="{fid}" d="{d}" marker-end="url(#lms-ah)"/>')
        if labl:
            svg.append(f'<text class="v-n flab" data-flow="{fid}" x="{lx}" y="{ly}">{esc(labl)}</text>')
    svg.append("</svg>")
    rows = "".join(
        f"<li><b>{esc(s['title'])}.</b> " + (", ".join(esc(rec_name(snap, r)) for r in s["records"])
                                             or "no process model") + "</li>" for s in dg["steps"])
    return (f'<div class="lmv">{STYLE}<div class="lmv-scroll">{"".join(svg)}</div>{tier_key(lab)}'
            f'<div class="lmv-panel" aria-live="polite"></div>'
            f'<details><summary>The seven steps and the process models behind each</summary><ol>{rows}</ol></details>'
            f'</div>')


def steps_data(snap: dict) -> dict:
    lab = labels(snap)
    tl = lab["tier_labels"]
    terms = lab["step_terms"]
    steps = []
    for s in snap["diagram"]["steps"]:
        st = dict(s)
        tt = terms.get(s["title"], {})
        st.setdefault("index", tt.get("index"))
        st.setdefault("defs", tt.get("defs"))
        steps.append(st)
    return {"steps": steps, "parts": snap["diagram"]["parts"], "html": steps_inner(snap),
            "tiers": {k: tl.get(k, k) for k in ("direct", "inferred", "insufficient")},
            "recs": {k: {"name": rec_name(snap, k), "tier": v["tier"], "rung": v["rung"], "off": v["off"]}
                     for k, v in snap["mechanisms"].items()}}


# --------------------------------------------------------------------------- view 2: subsystems and phases

def group_of(snap) -> dict:
    return {m: g["id"] for g in snap["subsystems"]["groups"] for m in g["members"]}


def group_links(snap) -> dict:
    """{(from group, to group): number of connections between process models}, within-group counts under (g, g)."""
    gof = group_of(snap)
    out: dict = {}
    for l in snap["subsystems"]["links"]:
        a, b = gof.get(l["from"]), gof.get(l["to"])
        if a and b:
            out[(a, b)] = out.get((a, b), 0) + 1
    return out


def node_pos(snap) -> dict:
    gs = snap["subsystems"]["groups"]
    n = len(gs)
    return {g["id"]: (480 + 370 * math.sin(2 * math.pi * (i + .5) / n), 300 - 250 * math.cos(2 * math.pi * (i + .5) / n))
            for i, g in enumerate(gs)}


def other_phase(ph: str) -> bool:
    return not re.match(r"^P\d", ph)


def phase_label(lab: dict, ph: str) -> str:
    return lab["phase_labels"].get(ph, ph)


def subsystems_inner(snap: dict) -> str:
    lab = labels(snap)
    ss = snap["subsystems"]
    gs = ss["groups"]
    pos = node_pos(snap)
    gl = group_links(snap)
    svg = ['<svg viewBox="0 0 960 600" role="img" aria-labelledby="lmss-t lmss-d">',
           '<title id="lmss-t">Subsystems and the connections between their process models</title>',
           f'<desc id="lmss-d">{len(gs) - 1} subsystems and a group of entries assigned to none; a line joins two '
           f'groups when a process model in one writes a value a process model in the other reads; its width grows '
           f'with the number of such connections.</desc>']
    for (a, b), k in sorted(gl.items()):
        if a == b:
            continue
        (x1, y1), (x2, y2) = pos[a], pos[b]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        ln = math.hypot(dx, dy) or 1
        cx, cy = mx + 18 * dy / ln, my - 18 * dx / ln
        w = min(1 + k / 2.5, 7)
        svg.append(f'<path class="s-edge" data-from="{a}" data-to="{b}" data-n="{k}" stroke-width="{w:.2f}" '
                   f'd="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}"/>')
    for g in gs:
        x, y = pos[g["id"]]
        n = len(g["members"])
        un = g["id"] == "unassigned"
        what = f"{n} switch{'es' if n != 1 else ''}, off" if un else f"{n} process model{'s' if n != 1 else ''}"
        cls = "s-node un" if un else "s-node"
        svg.append(f'<g class="{cls}" data-group="{esc(g["id"])}" tabindex="0" role="button" '
                   f'aria-label="{esc(g["name"])}: {what}">'
                   f'<rect x="{x - 92:.1f}" y="{y - 24:.1f}" width="184" height="48" rx="8"/>'
                   f'<text class="v-t" style="font-size:11.5px" x="{x:.1f}" y="{y - 4:.1f}" text-anchor="middle">'
                   f'{esc(g["name"])}</text>'
                   f'<text class="v-n" x="{x:.1f}" y="{y + 14:.1f}" text-anchor="middle">{what}</text></g>')
    svg.append("</svg>")
    school = [p for p in ss["phases"] if not other_phase(p)]
    others = [p for p in ss["phases"] if other_phase(p)]
    head = "".join(f'<th scope="col">{esc(phase_label(lab, p))}</th>' for p in school) + \
        f'<th scope="col">Outside the school day ({len(others)} procedures)</th>'
    body = []
    for g in gs:
        cells = []
        for p in school:
            k = sum(1 for m in g["members"] if p in ss["units"].get(m, {}))
            cells.append(f"<td>{k or ''}</td>")
        k = sum(1 for m in g["members"] if any(q in ss["units"].get(m, {}) for q in others))
        cells.append(f"<td>{k or ''}</td>")
        body.append(f'<tr><th scope="row">{esc(g["name"])}</th>{"".join(cells)}</tr>')
    table = (f'<div class="lmv-scroll"><table class="lmv-tab"><caption>Process models of each subsystem that run in '
             f'each part of the school day</caption><thead><tr><th scope="col">Subsystem</th>{head}</tr></thead>'
             f'<tbody>{"".join(body)}</tbody></table></div>'
             '<details><summary>What runs outside the school day</summary><ul>'
             + "".join(f"<li>{esc(phase_label(lab, p))}</li>" for p in others) + '</ul></details>')
    return (f'<div class="lmv">{STYLE}<div class="lmv-scroll">{"".join(svg)}</div>'
            f'<div class="lmv-key"><span>line width: the number of connections between two subsystems</span>'
            f'<span><svg width="26" height="10" style="min-width:0;width:26px;display:inline" aria-hidden="true">'
            f'<line x1="0" y1="5" x2="26" y2="5" class="s-edge in" stroke-width="3"/></svg> solid: feeds the chosen '
            f'subsystem</span><span><svg width="26" height="10" style="min-width:0;width:26px;display:inline" '
            f'aria-hidden="true"><line x1="0" y1="5" x2="26" y2="5" class="s-edge out" stroke-width="3"/></svg> '
            f'dashed: fed by it</span></div>'
            f'<div class="lmv-panel" aria-live="polite"></div>{table}</div>')


def subsystems_data(snap: dict) -> dict:
    lab = labels(snap)
    ss = snap["subsystems"]
    gl = group_links(snap)
    return {"groups": ss["groups"], "units": ss["units"], "html": subsystems_inner(snap),
            "phase_labels": {p: phase_label(lab, p) for p in ss["phases"]},
            "links": [{"from": a, "to": b, "n": k} for (a, b), k in sorted(gl.items())],
            "names": {k: rec_name(snap, k) for k in snap["mechanisms"]},
            "loops": [{"id": lp["id"], "phases": lp["phases"], "mechanisms": lp["mechanisms"]} for lp in ss["loops"]]}



# --------------------------------------------------------------------------- Figure 3: E3 beside the benchmark

def _auc_module():
    import importlib.util
    path = ROOT / "studies/models/e3-benchmark-protocol/figure_auc.py"
    spec = importlib.util.spec_from_file_location("figure_auc", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def auc_inner() -> str:
    """Figure 3's interactive view: the same rows, corpora and markers as the PNG (figure_auc.data(), checked there
    against Table 7), each marker focusable with its value in words."""
    F = _auc_module()
    rows = F.data()
    W, H, L, R, T, B = 760, 40 + 34 * len(rows), 210, 20, 20, 30
    x0, x1 = 0.72, 0.845
    X = lambda v: L + (v - x0) / (x1 - x0) * (W - L - R)
    svg = [f'<svg viewBox="0 0 {W} {H}" role="group" aria-label="Figure 3: next-answer AUC by model and corpus">']
    for g in (0.72, 0.74, 0.76, 0.78, 0.80, 0.82, 0.84):
        svg.append(f'<line class="auc-grid" x1="{X(g):.1f}" x2="{X(g):.1f}" y1="{T}" y2="{H - B}"/>'
                   f'<text class="v-n" x="{X(g):.1f}" y="{H - 10}" text-anchor="middle">{g:.2f}</text>')
    shapes = ["circle-filled", "circle-open", "diamond"]
    for i, r in enumerate(rows):
        y = T + 17 + 34 * i
        e3 = r["key"] in ("E3", "E3v1")
        cls = "auc-e3" if e3 else "auc-oth"
        xs = [X(v) for v in r["auc"] if v is not None]
        svg.append(f'<text class="{cls} auc-lab" x="{L - 10}" y="{y + 4}" text-anchor="end">{esc(r["label"])}</text>'
                   f'<line class="{cls} auc-line" x1="{min(xs):.1f}" x2="{max(xs):.1f}" y1="{y}" y2="{y}"/>')
        for j, v in enumerate(r["auc"]):
            if v is None:
                continue
            name = F.CORPORA[j][1]
            lab = f"{r['label']}, {name}: AUC {F.r4(v)}" + (" (in-sample)" if r["in_sample"][j] else "")
            cx = X(v)
            shape = (f'<rect x="{cx - 5.5:.1f}" y="{y - 5.5}" width="11" height="11" transform="rotate(45 {cx:.1f} {y})"/>'
                     if j == 2 else f'<circle cx="{cx:.1f}" cy="{y}" r="5.5"/>')
            svg.append(f'<g class="auc-pt {cls} {shapes[j]}" tabindex="0" role="img" aria-label="{esc(lab)}" '
                       f'data-label="{esc(lab)}">{shape}</g>')
    svg.append('</svg>')
    key = ('<div class="lmv-key"><span><svg width="14" height="14" aria-hidden="true" style="min-width:0;width:14px;display:inline">'
           '<circle cx="7" cy="7" r="5" class="key-fill"/></svg> Algebra I 2006-07, half A (filled circle)</span>'
           '<span><svg width="14" height="14" aria-hidden="true" style="min-width:0;width:14px;display:inline"><circle cx="7" cy="7" r="5" '
           'class="key-open"/></svg> Bridge to Algebra 2006-07 (open circle)</span><span><svg width="14" height="14" aria-hidden="true" '
           'style="min-width:0;width:14px;display:inline"><rect x="3" y="3" width="8" height="8" transform="rotate(45 7 7)" '
           'class="key-fill"/></svg> EDM Cup 2023 (diamond)</span></div>')
    rows_html = "".join(f"<tr><th scope=\"row\">{esc(r['label'])}</th>" + "".join(
        f"<td>{F.r4(v) if v is not None else r['missing']}{' (in-sample)' if s else ''}</td>"
        for v, s in zip(r["auc"], r["in_sample"])) + "</tr>" for r in rows)
    table = ('<details><summary>The values plotted</summary><div class="lmv-scroll"><table class="lmv-tab"><thead><tr>'
             '<th scope="col">Model</th>' + "".join(f'<th scope="col">{esc(n)}</th>' for _, n in F.CORPORA) +
             f'</tr></thead><tbody>{rows_html}</tbody></table></div></details>')
    style = ('<style>.lmv .auc-grid{stroke:var(--rule)}.lmv .auc-lab{font:13px system-ui,sans-serif}'
             '.lmv text.auc-e3{fill:var(--ink);font-weight:700}.lmv text.auc-oth{fill:var(--ink2)}'
             '.lmv line.auc-e3{stroke:var(--ink);stroke-width:2.4}.lmv line.auc-oth{stroke:var(--muted);stroke-width:1.2}'
             '.lmv g.auc-pt.auc-e3{fill:var(--ink);stroke:var(--ink)}.lmv g.auc-pt.auc-oth{fill:var(--muted);stroke:var(--muted)}'
             '.lmv g.auc-pt.circle-open{fill:var(--surface);stroke-width:2}.lmv g.auc-pt{cursor:pointer}'
             '.lmv g.auc-pt:focus{outline:none}.lmv g.auc-pt:focus *,.lmv g.auc-pt:hover *{stroke:var(--accent);stroke-width:3}'
             '.lmv .key-fill{fill:var(--ink2)}.lmv .key-open{fill:none;stroke:var(--ink2);stroke-width:2}</style>')
    return (f'<div class="lmv">{STYLE}{style}<div class="lmv-scroll">{"".join(svg)}</div>{key}'
            f'<div class="lmv-panel" aria-live="polite"><p>Hover over or focus a marker to read its value.</p></div>{table}</div>')

ALT = {"lm-steps": "Figure 1: how learning is modeled in LearnerSim, in seven steps, with the number of entries and the "
                   "weakest support tier behind each part of the picture.",
       "lm-subsystems": "Figure 2: the ten subsystems, the connections between their process models, and the parts of "
                        "the school day in which they run."}
ALT["lm-auc"] = ("Figure 3: next-answer AUC of E3 and the published knowledge-tracing models on three corpora; on EDM "
                  "Cup 2023, the corpus it was not developed on, E3 ranks fourth of eight.")
HINT = "Interactive: choose a part, a step or a subsystem to see the process models behind it; the static figure prints with the article."
INTERACTIVE = {"lm-steps": ("learning-model-2026-steps", ALT["lm-steps"], HINT),
               "lm-subsystems": ("learning-model-2026-subsystems", ALT["lm-subsystems"], HINT),
               "lm-auc": ("learning-model-2026-benchmark-auc", ALT["lm-auc"],
                          "Interactive: hover over, tap or Tab to a marker for its value; the static figure prints with "
                          "the article.")}


def build() -> dict:
    snap = load()
    return {"lm-steps": steps_data(snap), "lm-subsystems": subsystems_data(snap), "lm-auc": {"html": auc_inner()}}


if __name__ == "__main__":
    pin = pinned()
    if "--write-labels" in sys.argv:
        LABELS.write_text(STAMP + "\n" + json.dumps(extract_labels(LABELS_COMMIT, ls_root()), indent=1, sort_keys=True,
                                                    ensure_ascii=False) + "\n")
        print(f"wrote {LABELS.relative_to(ROOT)} from LearnerSim {LABELS_COMMIT}")
    elif "--write" in sys.argv:
        SNAP.write_text(dump(extract(pin, ls_root())))
        print(f"wrote {SNAP.relative_to(ROOT)} from LearnerSim {pin[:12]}")
    elif "--check" in sys.argv:
        ok = SNAP.exists() and SNAP.read_text() == dump(extract(pin, ls_root()))
        print(f"ls-views.yaml {'is' if ok else 'is NOT'} the extract at {pin[:12]}")
        lab = json.loads("\n".join(l for l in LABELS.read_text().splitlines() if not l.startswith("#")))
        ok2 = {k: v for k, v in lab.items()} == extract_labels(LABELS_COMMIT, ls_root())
        print(f"ls-labels.yaml {'is' if ok2 else 'is NOT'} the extract at {LABELS_COMMIT}")
        sys.exit(0 if ok and ok2 else 1)
    else:
        sys.exit(__doc__)
