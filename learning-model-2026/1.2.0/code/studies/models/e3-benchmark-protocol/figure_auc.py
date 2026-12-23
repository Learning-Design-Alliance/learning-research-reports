"""
figure_auc.py: Figure 3 of the learning-model-2026 article, the next-answer AUC of E3 (as flown in flight 2) beside the
published knowledge-tracing models under the knowledge-tracing benchmark's protocol, on its three corpora: a
horizontal dot plot, one row per model, one marker per corpus (shape and fill, never colour alone, tell the corpora
apart), drawn from committed outputs only:

  studies/models/e3-benchmark-protocol/out/e3a12-benchmark.json        E3's rows (this study's aggregates)
  studies/models/state-estimator-benchmark/rivals/out/tables.json      the published benchmark's rows (its release
                                                                        knowledge-tracing-benchmark-2026, Tables 5-6)
  studies/models/state-estimator-benchmark/out/e3v1-edmcup/summary.json version 1's own form of E3, EDM Cup 2023 only
                                                                        (REGISTRATION-E3V1-EDMCUP.md)

CHECK. PRINTED holds Table 7's printed cells (mean AUC over five learner folds, four decimals). Before drawing, every
plotted value, rounded half-even to four decimals from the unrounded output, must equal its printed cell, or the
script stops: a value it cannot match is a paper error to fix. `--check` redraws in memory and exits 1 unless the PNG
is byte-identical to the committed one. data() is the one loader, imported by the report's figdata.py for the
interactive version.

Only E3 and the published benchmark's models are plotted (R0720, 29 Nov 2026; learning-model-2026 corrections-8).
Version 1's own form of E3 was scored on EDM Cup 2023 only (R0718); its row is drawn last, with that one marker.

    python3 studies/models/e3-benchmark-protocol/figure_auc.py           # write research/article/figures/
    python3 studies/models/e3-benchmark-protocol/figure_auc.py --check

Reads no corpus. Run from the repository root (or from the release's code/ folder, which keeps the same layout).
"""
from __future__ import annotations

import io
import json
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
E3_OUT = ROOT / "studies/models/e3-benchmark-protocol/out/e3a12-benchmark.json"
BENCH = ROOT / "studies/models/state-estimator-benchmark/rivals/out/tables.json"
V1_OUT = ROOT / "studies/models/state-estimator-benchmark/out/e3v1-edmcup/summary.json"
PNG = ROOT / "research/article/figures/learning-model-2026-benchmark-auc.png"

CORPORA = [("kddcup2010-algebra0607:halfA", "Algebra I 2006-07, half A"),
           ("kddcup2010-bridge06", "Bridge to Algebra 2006-07"),
           ("edmcup2023", "EDM Cup 2023")]
# (label as Table 7 prints it, key in tables.json; "E3" is this study's)
MODELS = [("AKT", "AKT"), ("simpleKT", "simpleKT"), ("IEKT", "IEKT"), ("Best-LR with time windows", "Best-LR+"),
          ("Best-LR", "Best-LR"), ("E3, as flown in flight 2", "E3"), ("LPKT", "LPKT"), ("DKT", "DKT"),
          ("IRT", "IRT")]
# Table 7's printed means (half A, Bridge to Algebra, EDM Cup 2023); None where Table 7 prints "not fitted".
PRINTED = {"AKT": ("0.8148", "0.8149", "0.8381"), "simpleKT": ("0.8128", "0.8148", "0.8364"),
           "IEKT": ("0.8040", "0.8036", "0.8353"), "Best-LR+": ("0.8122", "0.8090", "0.8287"),
           "Best-LR": ("0.8053", "0.8040", "0.8211"), "E3": ("0.8027", "0.8008", "0.8320"),
           "LPKT": ("0.8035", "0.8080", None), "DKT": ("0.7920", "0.7966", "0.8291"),
           "IRT": ("0.7261", "0.7438", "0.7438"), "E3v1": (None, None, "0.8344")}
# Version 1's own form of E3 was run on EDM Cup 2023 only; its other cells are "not run", and its row is drawn last.
V1_ROW = ("E3, version 1's form", "E3v1")
IN_SAMPLE = {("E3", "kddcup2010-algebra0607:halfA"), ("E3", "kddcup2010-bridge06")}


def r4(x: float) -> str:
    return str(Decimal(repr(x)).quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN))


def data() -> list[dict]:
    """One record per model: label, key, the mean AUC per corpus (None where not fitted), checked against PRINTED."""
    e3 = json.loads(E3_OUT.read_text())["main"]
    bench = json.loads(BENCH.read_text())["main"]
    v1 = {"edmcup2023": json.loads(V1_OUT.read_text())["main"]}
    rows, bad = [], []
    for label, key in MODELS + [V1_ROW]:
        vals = []
        for c, _ in CORPORA:
            src = e3.get(c) if key == "E3" else v1.get(c) if key == "E3v1" else bench.get(key, {}).get(c)
            vals.append(src["auc_mean"] if src and src.get("auc_mean") is not None else None)
        for v, p, (c, _) in zip(vals, PRINTED[key], CORPORA):
            if (v is None) != (p is None) or (v is not None and r4(v) != p):
                bad.append(f"{key} {c}: output {v if v is None else r4(v)} against printed {p}")
        rows.append({"label": label, "key": key, "auc": vals, "missing": "not run" if key == "E3v1" else "not fitted",
                     "in_sample": [(key, c) in IN_SAMPLE for c, _ in CORPORA]})
    if bad:
        sys.exit("figure_auc: Table 7 and the outputs disagree: " + "; ".join(bad))
    mean = lambda r: sum(v for v in r["auc"] if v is not None) / sum(v is not None for v in r["auc"])
    return sorted(rows[:-1], key=mean, reverse=True) + rows[-1:]


def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from shared import figstyle as fs
    fs.apply()
    rows = data()
    fig, ax = plt.subplots(figsize=(8.0, 5.4), dpi=150)
    fig.subplots_adjust(left=0.27, right=0.97, top=0.86, bottom=0.17)
    marker = [dict(marker="o", fc=None), dict(marker="o", fc="none"), dict(marker="D", fc=None)]
    n = len(rows)
    for i, r in enumerate(rows):
        y = i
        e3 = r["key"] in ("E3", "E3v1")
        col = fs.INK if e3 else fs.MUTED
        xs = [v for v in r["auc"] if v is not None]
        ax.plot([min(xs), max(xs)], [y, y], color=col, lw=1.6 if e3 else 0.9, zorder=1)
        for j, v in enumerate(r["auc"]):
            if v is None:
                continue
            m = marker[j]
            ax.plot([v], [y], linestyle="none", marker=m["marker"], ms=7.5 if e3 else 6.5, mew=1.4,
                    mec=col, mfc=(m["fc"] if m["fc"] == "none" else col), zorder=3)
        ins = [v for v, s in zip(r["auc"], r["in_sample"]) if s and v is not None]
        if ins:
            ax.annotate("both in-sample", (sum(ins) / len(ins), y), xytext=(0, -12), textcoords="offset points",
                        ha="center", fontsize=6.8, color=fs.INK2)
    ax.annotate("EDM Cup 2023 only", (rows[-1]["auc"][2], n - 1), xytext=(0, -12), textcoords="offset points",
                ha="center", fontsize=6.8, color=fs.INK2)
    ax.set_yticks(range(n), [r["label"] for r in rows])
    for lab, r in zip(ax.get_yticklabels(), rows):
        if r["key"] in ("E3", "E3v1"):
            lab.set_fontweight("bold")
            lab.set_color(fs.INK)
        else:
            lab.set_color(fs.INK2)
    ax.set_ylim(n - 0.5, -0.6)
    ax.set_xlim(0.72, 0.845)
    ax.set_xlabel("Next-answer AUC, mean over five learner folds")
    ax.grid(axis="x")
    ax.tick_params(axis="y", length=0)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.text(0.02, 0.955, "On EDM Cup 2023, the corpus it was not developed on, E3 ranks fourth of eight, and so does version 1's form",
             fontsize=10.5, color=fs.LAPIS)
    fig.text(0.02, 0.915, "Average AUC over five learner folds. Higher is better; 0.5 is chance. E3's two KDD Cup "
             "readings are in-sample.", fontsize=8, color=fs.INK2)
    handles = [Line2D([], [], linestyle="none", marker="o", mfc=fs.INK2, mec=fs.INK2, ms=6.5, label=CORPORA[0][1]),
               Line2D([], [], linestyle="none", marker="o", mfc="none", mec=fs.INK2, mew=1.4, ms=6.5, label=CORPORA[1][1]),
               Line2D([], [], linestyle="none", marker="D", mfc=fs.INK2, mec=fs.INK2, ms=6.5, label=CORPORA[2][1])]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8, bbox_to_anchor=(0.6, 0.0))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", metadata={"Software": None})
    plt.close(fig)
    return buf.getvalue()


def main() -> None:
    png = draw()
    if "--check" in sys.argv:
        ok = PNG.exists() and PNG.read_bytes() == png
        print("benchmark AUC figure " + ("is current" if ok else "is NOT current"))
        sys.exit(0 if ok else 1)
    PNG.parent.mkdir(parents=True, exist_ok=True)
    PNG.write_bytes(png)
    print(f"wrote {PNG.relative_to(ROOT)} ({len(png) // 1024} KB)")


if __name__ == "__main__":
    main()
