"""
explorer_figures.py: the static Figures 1 and 2 of the learning-model-2026 article (research release), drawn from the
release's extract of LearnerSim's model explorer, so the printed figures cannot drift from it.

  Figure 1  How learning is modeled, in seven steps: the explorer's picture of one learner meeting a task in a context,
            each part with the number of process-model entries behind it and the weakest support tier among those of
            them that run by default, named in words (and by a hatch pattern), never by colour alone.
  Figure 2  The subsystems: (a) the flight plan's ten subsystems and the group of entries assigned to none, joined by
            the number of connections between their process models (a model in one writes a value one in the other
            reads); (b) for each subsystem, the number of its process models that run in each part of the school day.

INPUTS (both stamped files whose body is JSON):
  research/article/an-open-learning-model-specification.report/ls-views.yaml   the explorer's data at the commit the
      release file pins (written and checked by that folder's figdata.py)
  research/article/an-open-learning-model-specification.report/ls-labels.yaml  the readers' labels (phase labels,
      support-tier labels) from the explorer at the same pinned commit
The layout of Figure 1 (box positions, flow paths) is figdata.py's, imported from the same folder, so the static
figure and the report's interactive view are one drawing.

CHECK. Before writing, the script asserts the numbers the article's captions print: 31 entries (29 process models and
2 switches off by default), 10 subsystems, 185 connections between process models of which 157 join different
subsystems, and that every entry appears in at least one part of Figure 1. `--check` redraws both figures in memory and
exits 1 unless they are byte-identical to the committed PNGs.

    python3 studies/simulation/learnersim-v1/explorer_figures.py            # write research/article/figures/*.png
    python3 studies/simulation/learnersim-v1/explorer_figures.py --check    # the committed PNGs are current

Reads no corpus. Run from the repository root (or from the release's code/ folder, which keeps the same layout).
"""
from __future__ import annotations

import importlib.util
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
REPORT = ROOT / "research/article/an-open-learning-model-specification.report"
FIGDIR = ROOT / "research/article/figures"
OUT = {"steps": FIGDIR / "learning-model-2026-steps.png", "subsystems": FIGDIR / "learning-model-2026-subsystems.png"}

# What the captions print (article Section 4.1, Figures 1 and 2).
PRINTED = {"entries": 31, "switches_off": 2, "process_models": 29, "subsystems": 10, "connections": 185,
           "between_subsystems": 157}
HATCH = {"direct": "", "inferred": "//", "insufficient": "..", "none": ""}


def body(path: Path) -> dict:
    """The JSON body of a stamped extract (its comment lines, the embargo marker among them, dropped)."""
    return json.loads("\n".join(l for l in path.read_text().splitlines() if not l.startswith("#")))


def layout():
    spec = importlib.util.spec_from_file_location("lm_figdata", REPORT / "figdata.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_printed(snap: dict) -> None:
    mech = snap["mechanisms"]
    off = sum(1 for m in mech.values() if m["off"])
    groups = snap["subsystems"]["groups"]
    named = [g for g in groups if g["id"] != "unassigned"]
    gof = {m: g["id"] for g in groups for m in g["members"]}
    links = snap["subsystems"]["links"]
    cross = sum(1 for l in links if gof.get(l["from"]) != gof.get(l["to"]))
    in_parts = {r for p in snap["diagram"]["parts"].values() for r in p["records"]}
    got = {"entries": len(mech), "switches_off": off, "process_models": len(mech) - off, "subsystems": len(named),
           "connections": len(links), "between_subsystems": cross}
    bad = {k: (v, PRINTED[k]) for k, v in got.items() if v != PRINTED[k]}
    if bad:
        sys.exit(f"explorer_figures: the extract gives {bad} (got, printed): correct the article's captions")
    missing = set(mech) - in_parts
    if missing:
        sys.exit(f"explorer_figures: entries in no part of Figure 1: {sorted(missing)}")


def svg_path(d: str):
    """matplotlib Path from the M/L/C path strings figdata.FLOWS holds (SVG coordinates)."""
    from matplotlib.path import Path as MPath
    toks = re.findall(r"[MLC]|-?\d+(?:\.\d+)?", d)
    verts, codes, i, cmd = [], [], 0, None
    while i < len(toks):
        if toks[i] in "MLC":
            cmd = toks[i]
            i += 1
            continue
        n = {"M": 1, "L": 1, "C": 3}[cmd]
        pts = [(float(toks[i + 2 * j]), float(toks[i + 2 * j + 1])) for j in range(n)]
        i += 2 * n
        verts += pts
        codes += {"M": [MPath.MOVETO], "L": [MPath.LINETO], "C": [MPath.CURVE4] * 3}[cmd]
    return MPath(verts, codes)


def fig_steps(snap: dict, lab: dict, F):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    from shared import figstyle as fs
    tier_col = {"direct": fs.S3, "inferred": fs.S1, "insufficient": fs.S2}
    tier_word = lab["tier_labels"]
    fig, ax = plt.subplots(figsize=(9.6, 6.2), dpi=150)
    ax.set_xlim(0, 960)
    ax.set_ylim(600, 0)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((16, 16), 400, 528, boxstyle="round,pad=0,rounding_size=10", fill=False,
                                ec=fs.INK2, lw=1.2))
    ax.text(34, 42, "Learner", fontsize=10, fontweight="bold", color=fs.INK, va="baseline")
    parts = snap["diagram"]["parts"]
    for pid, (x, y, w, h, title, sub) in F.BOXES.items():
        p = parts.get(pid, {"records": [], "tier": "none"})
        tier, n = p["tier"], len(p["records"])
        if tier == "none":
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", fc=fs.WASH,
                                        ec=fs.MUTED, lw=1.0, ls=(0, (5, 4))))
            line = "no process model"
        else:
            c = tier_col[tier]
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", fc=fs.SURF, ec=c,
                                        lw=1.4, hatch=HATCH[tier], hatchcolor=c))
            line = f"{n} entr{'ies' if n != 1 else 'y'} · {tier_word[tier].split(':')[0]}"
        ax.add_patch(FancyBboxPatch((x + 6, y + 6), w - 12, 44, boxstyle="round,pad=0,rounding_size=4", fc=fs.SURF,
                                    ec="none"))
        ax.text(x + 14, y + 24, title, fontsize=9.5, fontweight="bold", color=fs.INK)
        ax.text(x + 14, y + 42, sub, fontsize=7.5, color=fs.INK2)
        ax.add_patch(FancyBboxPatch((x + 6, y + h - 26), w - 12, 20, boxstyle="round,pad=0,rounding_size=4",
                                    fc=fs.SURF, ec="none"))
        ax.text(x + 14, y + h - 12, line, fontsize=7.5, color=fs.INK)
    for fid, (d, label, (lx, ly)) in F.FLOWS.items():
        dashed = fid == "f-choose"
        ax.add_patch(FancyArrowPatch(path=svg_path(d), arrowstyle="-|>,head_length=6,head_width=3.5",
                                     color=fs.INK2, lw=1.3, ls=(0, (5, 4)) if dashed else "-"))
        if label:
            ax.text(lx, ly, label, fontsize=7.5, color=fs.INK2,
                    bbox=dict(boxstyle="square,pad=0.15", fc=fs.SURF, ec="none"))
    # key: hatch and colour, each with its words
    kx, ky = 20, 572
    for tier in ("direct", "inferred", "insufficient"):
        ax.add_patch(FancyBboxPatch((kx, ky - 10), 18, 12, boxstyle="square,pad=0", fc=fs.SURF, ec=tier_col[tier],
                                    lw=1.2, hatch=HATCH[tier], hatchcolor=tier_col[tier]))
        word = tier_word[tier]
        ax.text(kx + 24, ky, word, fontsize=7.5, color=fs.INK2)
        kx += 24 + 5.2 * len(word) + 26
    ax.add_patch(FancyBboxPatch((kx, ky - 10), 18, 12, boxstyle="square,pad=0", fc=fs.WASH, ec=fs.MUTED, lw=1.0,
                                ls=(0, (3, 2))))
    ax.text(kx + 24, ky, "no process model", fontsize=7.5, color=fs.INK2)
    ax.plot([kx + 120, kx + 150], [ky - 4, ky - 4], color=fs.INK2, lw=1.3, ls=(0, (5, 4)))
    ax.text(kx + 156, ky, "not run in version 1", fontsize=7.5, color=fs.INK2)
    fig.subplots_adjust(0.01, 0.01, 0.99, 0.99)
    return fig


def phase_short(code: str) -> str:
    short = {"P0 day start": "Start of day: catch-up", "P0 forgetting": "Start of day:\nforgetting",
             "P1 lesson": "The lesson", "P2 domain set-up": "Setting up\neach subject", "P3 attempt: response":
             "Answering\na task", "P4 attempt: learning": "Learning from\nthe answer", "P5 day close": "End of\nthe day",
             "P6 weekly": "End of\nthe week", "P7 day end": "Move to\nthe next day"}
    return short.get(code, "Outside the\nschool day")


def fig_subsystems(snap: dict, lab: dict, F):
    import matplotlib.pyplot as plt
    import numpy as np
    from shared import figstyle as fs
    ss = snap["subsystems"]
    groups = ss["groups"]
    names = [g["name"] for g in groups]
    gl = F.group_links(snap)
    n = len(groups)

    def grid(ax, M, xlabels, title, diag=False):
        ax.set_xlim(-0.5, M.shape[1] - 0.5)
        ax.set_ylim(M.shape[0] - 0.5, -0.5)
        for r in range(M.shape[0]):
            for c in range(M.shape[1]):
                v = int(M[r, c])
                on_diag = diag and r == c
                ax.add_patch(plt.Rectangle((c - 0.47, r - 0.44), 0.94, 0.88, fc=(fs.S1_LIGHT if v else fs.SURF),
                                           ec=(fs.INK2 if on_diag else fs.GRID), lw=(1.2 if on_diag else 0.6)))
                if v:
                    ax.text(c, r, str(v), ha="center", va="center", fontsize=7.5, color=fs.INK,
                            fontweight="bold" if on_diag else "normal")
        ax.set_yticks(range(M.shape[0]), [f"{nm} ({len(g['members'])})" for nm, g in zip(names, groups)],
                      fontsize=7.2)
        ax.set_xticks(range(M.shape[1]), xlabels, fontsize=6.6, rotation=0)
        ax.xaxis.tick_top()
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)

    fig = plt.figure(figsize=(9.6, 11.0), dpi=150)
    a1 = fig.add_axes([0.27, 0.47, 0.71, 0.39])
    M = np.zeros((n, n), int)
    for (x, y), k in gl.items():
        M[[g["id"] for g in groups].index(x), [g["id"] for g in groups].index(y)] = k
    import textwrap
    short = ["\n".join(textwrap.wrap(nm, 11, break_long_words=False)) for nm in names]
    grid(a1, M, short, "", diag=True)
    fig.text(0.01, 0.975, "(a) Connections from the process models of each subsystem (rows) to those of each "
             "subsystem (columns)", fontsize=9.5, color=fs.LAPIS)
    fig.text(0.01, 0.958, "The outlined diagonal counts connections inside a subsystem. The number after each name "
             "is how many entries it holds.", fontsize=7.5, color=fs.INK2)
    school = [p for p in ss["phases"] if re.match(r"^P\d", p)]
    others = [p for p in ss["phases"] if not re.match(r"^P\d", p)]
    P = np.zeros((n, len(school) + 1), int)
    for r, g in enumerate(groups):
        for c, p in enumerate(school):
            P[r, c] = sum(1 for m in g["members"] if p in ss["units"].get(m, {}))
        P[r, -1] = sum(1 for m in g["members"] if any(q in ss["units"].get(m, {}) for q in others))
    a2 = fig.add_axes([0.27, 0.03, 0.71, 0.36])
    grid(a2, P, [phase_short(p) for p in school] + ["Outside the\nschool day"], "")
    fig.text(0.01, 0.425, "(b) Process models of each subsystem that run in each part of the school day",
             fontsize=9.5, color=fs.LAPIS)
    return fig


def render() -> dict:
    import matplotlib
    matplotlib.use("Agg")
    from shared import figstyle
    figstyle.apply()
    snap = body(REPORT / "ls-views.yaml")
    lab = body(REPORT / "ls-labels.yaml")
    check_printed(snap)
    F = layout()
    out = {}
    for key, fn in (("steps", fig_steps), ("subsystems", fig_subsystems)):
        fig = fn(snap, lab, F)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", metadata={"Software": None})
        import matplotlib.pyplot as plt
        plt.close(fig)
        out[key] = buf.getvalue()
    return out


def main() -> None:
    figs = render()
    if "--check" in sys.argv:
        stale = [k for k, b in figs.items() if not OUT[k].exists() or OUT[k].read_bytes() != b]
        print("explorer figures " + ("are current" if not stale else f"are NOT current: {stale}"))
        sys.exit(1 if stale else 0)
    FIGDIR.mkdir(parents=True, exist_ok=True)
    for k, b in figs.items():
        OUT[k].write_bytes(b)
        print(f"wrote {OUT[k].relative_to(ROOT)} ({len(b) // 1024} KB)")


if __name__ == "__main__":
    main()
