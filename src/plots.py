"""Make the graphs and tables in results/ from the raw CSV files in data/.

    python src/plots.py            # report figures and tables
    python src/plots.py --slides   # the same data in the presentation theme

Plotting is kept separate from measuring, so no plotting time is ever inside a
timed region. Figures are greyscale with a distinct marker and line style per
algorithm, so they stay readable when the report is printed in black and white.
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA, RESULTS = ROOT / "data", ROOT / "results"

STYLE = {  # algorithm -> (grey level, marker, line style, label)
    "greedy": ("0.55", "o", "-", "Greedy"),
    "dp": ("0.0", "s", "-", "Bottom-up DP"),
    "memo": ("0.25", "^", "--", "Memoized recursion"),
    "exhaustive": ("0.4", "D", ":", "Exhaustive search"),
}

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 11, "axes.titlesize": 11, "axes.labelsize": 11, "legend.fontsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "0.88", "grid.linewidth": 0.6, "lines.linewidth": 1.6, "lines.markersize": 5.5,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def read(name: str) -> list[dict]:
    with (DATA / name).open() as fh:
        return list(csv.DictReader(fh))


def save(fig, name: str) -> None:
    RESULTS.mkdir(exist_ok=True)
    fig.savefig(RESULTS / name)
    plt.close(fig)
    print(f"wrote results/{name}")


def write_table(name: str, header: list[str], rows: list[list]) -> None:
    """Write a table as CSV (for tools) and Markdown (for reading)."""
    with (RESULTS / f"{name}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    md = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    md += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    (RESULTS / f"{name}.md").write_text("\n".join(md) + "\n")
    print(f"wrote results/{name}.csv and .md")


def line(ax, xs, ys, algo, **kw):
    grey, marker, ls, label = STYLE[algo]
    ax.plot(xs, ys, color=grey, marker=marker, linestyle=ls, label=kw.pop("label", label), **kw)


# ---------------------------------------------------------------- figures
def fig_runtime_vs_amount() -> None:
    raw = read("e1_runtime_vs_amount.csv")
    timed_out = {(r["system"], r["algorithm"], int(r["amount"])) for r in raw if r["status"] == "timed out"}
    rows = [r for r in raw if r["status"] == "ok"]
    systems = list(dict.fromkeys(r["system"] for r in rows))
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), sharey=True)
    for ax, system in zip(axes, systems):
        for algo in STYLE:
            pts = [(int(r["amount"]), float(r["median_ms"])) for r in rows if r["system"] == system and r["algorithm"] == algo]
            if pts:
                line(ax, *zip(*pts), algo)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(f"{system} (k = {rows[[r['system'] for r in rows].index(system)]['k']})")
        ax.set_xlabel("Amount A (rupees, log scale)")
    axes[0].set_ylabel("Median run time (ms, log scale)")
    axes[0].legend(loc="upper left", frameon=False)
    save(fig, "fig1_runtime_vs_amount.png")

    # Table: median ms at each A
    amounts = sorted({int(r["amount"]) for r in rows})
    table = []
    for system in systems:
        for algo in STYLE:
            vals = {int(r["amount"]): float(r["median_ms"]) for r in rows if r["system"] == system and r["algorithm"] == algo}
            if vals:
                table.append([system, STYLE[algo][3]] + [
                    f"{vals[a]:.3f}" if a in vals else ("timed out" if (system, algo, a) in timed_out else "not run")
                    for a in amounts])
    write_table("table1_runtime_vs_amount_ms", ["System", "Algorithm"] + [f"A={a:,}" for a in amounts], table)


def fig_runtime_vs_k() -> None:
    rows = read("e2_runtime_vs_k.csv")
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    for algo in ("greedy", "dp", "memo"):
        pts = [(int(r["k"]), float(r["median_ms"])) for r in rows if r["algorithm"] == algo]
        line(ax, *zip(*pts), algo)
    ax.set_yscale("log")
    ax.set_xlabel("Number of denominations k")
    ax.set_ylabel("Median run time (ms, log scale)")
    ax.set_title(f"Run time against k at A = {int(rows[0]['amount']):,}")
    ax.legend(frameon=False, loc="center right")
    save(fig, "fig2_runtime_vs_k.png")
    ks = sorted({int(r["k"]) for r in rows})
    table = []
    for k in ks:
        vals = {r["algorithm"]: float(r["median_ms"]) for r in rows if int(r["k"]) == k}
        table.append([k, f"{vals['greedy']:.4f}", f"{vals['dp']:.1f}", f"{vals['memo']:.1f}",
                      f"{vals['dp'] / k:.2f}"])
    write_table("table2_runtime_vs_k_ms", ["k", "Greedy ms", "DP ms", "Memo ms", "DP ms per coin"], table)


def fig_exhaustive_growth() -> None:
    rows = [r for r in read("e3_exhaustive_growth.csv") if r["status"].startswith("ok")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5))
    greys = {3: "0.6", 4: "0.4", 5: "0.2", 6: "0.0"}
    markers = {3: "o", 4: "s", 5: "^", 6: "D"}
    for k in sorted({int(r["k"]) for r in rows}):
        ex = [(int(r["amount"]), float(r["median_ms"]), int(r["calls"])) for r in rows if int(r["k"]) == k and r["algorithm"] == "exhaustive"]
        xs, ms, calls = zip(*ex)
        axes[0].plot(xs, calls, color=greys[k], marker=markers[k], label=f"k = {k}")
        axes[1].plot(xs, ms, color=greys[k], marker=markers[k], label=f"Exhaustive, k = {k}")
    memo = [(int(r["amount"]), float(r["median_ms"])) for r in rows if int(r["k"]) == 3 and r["algorithm"] == "memo"]
    axes[1].plot(*zip(*memo), color="0.0", linestyle="--", marker="", label="Memoized, k = 3")
    for ax in axes:
        ax.set_yscale("log")
        ax.set_xlabel("Amount A (rupees)")
    axes[0].set_ylabel("Recursive calls (log scale)")
    axes[0].set_title("Combinations visited by exhaustive search")
    axes[1].set_ylabel("Median run time (ms, log scale)")
    axes[1].set_title("Exhaustive against memoized")
    axes[0].legend(frameon=False, title="D = first k PKR coins", title_fontsize=9.5, loc="lower right")
    axes[1].legend(frameon=False, fontsize=8.5)
    save(fig, "fig3_exhaustive_growth.png")


def fig_greedy_gap() -> None:
    summary = read("e4_greedy_gap_summary.csv")
    fig, ax = plt.subplots(figsize=(10, 3.4))
    names = [r["system"] for r in summary]
    sub = [100 * int(r["greedy_suboptimal"]) / int(r["amounts_formable"]) for r in summary]
    fail = [100 * int(r["greedy_no_answer"]) / int(r["amounts_formable"]) for r in summary]
    y = np.arange(len(names))
    ax.barh(y, sub, color="0.35", height=0.6, label="Greedy uses extra coins")
    yf = [yi for yi, f in zip(y, fail) if f > 0]
    ax.barh(yf, [f for f in fail if f > 0], left=[s for s, f in zip(sub, fail) if f > 0], color="white",
            edgecolor="0.0", hatch="////", height=0.6, label="Greedy finds no answer")
    for yi, s, f in zip(y, sub, fail):
        ax.text(s + f + 1, yi, f"{s + f:.1f}%", va="center", fontsize=9.5)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set_xlim(0, 110)
    ax.set_xlabel("Formable amounts 1 to 5,000 where greedy is not optimal (%)")
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, loc="upper right")
    save(fig, "fig4_greedy_gap.png")
    write_table(
        "table3_greedy_gap",
        ["System", "k", "Greedy not optimal (%)", "Max extra coins", "Mean extra coins", "Smallest counterexample"],
        [[r["system"], r["k"], r["pct_not_optimal"], r["max_extra_coins"], r["mean_extra_coins"],
          r["smallest_counterexample"] or "none (canonical)"] for r in summary],
    )
    rand = read("e4_random_systems_canonical.csv")
    write_table("table4_random_systems_canonical", ["k", "Random systems", "Canonical", "Canonical (%)"],
                [[r["k"], r["systems"], r["canonical"], r["pct_canonical"]] for r in rand])


def fig_memory() -> None:
    rows = read("e5_memory.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5))
    top = max(int(r["amount"]) for r in rows)
    systems = ["PKR standard", "{1, 3, 4}", "{1} (adverse)"]
    x = np.arange(len(systems))
    for i, (algo, fill, hatch) in enumerate((("greedy", "0.85", ""), ("dp", "0.1", ""), ("memo", "white", "////"))):
        vals = [float(next(r["peak_kib"] for r in rows if r["system"] == s and r["algorithm"] == algo and int(r["amount"]) == top)) / 1024 for s in systems]
        bars = axes[0].bar(x + (i - 1) * 0.26, vals, 0.26, color=fill, edgecolor="0.0", linewidth=0.6, hatch=hatch, label=STYLE[algo][3])
        for b, v in zip(bars, vals):
            axes[0].text(b.get_x() + b.get_width() / 2, v + 6, f"{v:.0f}" if v >= 1 else "~0", ha="center", fontsize=8.5)
    axes[0].set_xticks(x, systems)
    axes[0].set_ylabel("Extra peak memory (MiB)")
    axes[0].set_title(f"Peak memory at A = {top:,}")
    axes[0].grid(axis="x", visible=False)
    axes[0].legend(frameon=False, loc="upper left")
    styles = {"PKR standard": ("0.55", "o"), "{1, 3, 4}": ("0.3", "s"), "{1} (adverse)": ("0.0", "^")}
    for system, (grey, marker) in styles.items():
        pts = [(int(r["amount"]), int(r["memo_max_depth"])) for r in rows if r["system"] == system and r["algorithm"] == "memo"]
        axes[1].plot(*zip(*pts), color=grey, marker=marker, label=system)
    axes[1].axhline(1000, color="0.0", linewidth=0.9, linestyle=":")
    axes[1].text(2.2e5, 600, "Python default\nlimit (1,000)", fontsize=8.5, va="top")
    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].set_xlabel("Amount A (rupees, log scale)")
    axes[1].set_ylabel("Deepest recursion (frames, log scale)")
    axes[1].set_title("Memoized recursion depth")
    axes[1].legend(frameon=False, loc="upper left")
    save(fig, "fig5_memory_and_depth.png")
    amounts = sorted({int(r["amount"]) for r in rows})
    table = []
    for system in styles:
        for algo in ("greedy", "dp", "memo"):
            vals = {int(r["amount"]): float(r["peak_kib"]) for r in rows if r["system"] == system and r["algorithm"] == algo}
            table.append([system, STYLE[algo][3]] + [f"{vals[a] / 1024:.2f}" if vals[a] >= 64 else "~0" for a in amounts])
    write_table("table5_peak_memory_mib", ["System", "Algorithm"] + [f"A={a:,}" for a in amounts], table)


def fig_case_study() -> None:
    rows = read("case_study_per_amount.csv")
    pkr75 = [r for r in rows if r["system"] == "PKR with Rs 75"]
    std = {int(r["amount_rs"]): r for r in rows if r["system"] == "PKR standard"}
    worse = [r for r in pkr75 if int(r["greedy_extra"]) > 0]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    x = np.arange(len(worse))
    w = 0.27
    ax.bar(x - w, [int(std[int(r["amount_rs"])]["optimal_notes"]) for r in worse], w, color="0.8", edgecolor="0.0", linewidth=0.5, label="Standard PKR (greedy = optimal)")
    ax.bar(x, [int(r["greedy_notes"]) for r in worse], w, color="0.5", edgecolor="0.0", linewidth=0.5, label="With Rs 75, greedy")
    ax.bar(x + w, [int(r["optimal_notes"]) for r in worse], w, color="0.1", edgecolor="0.0", linewidth=0.5, label="With Rs 75, optimal (DP)")
    ax.set_xticks(x, [f"Rs {int(r['amount_rs'])}\n({r['bills']} bill{'s' if int(r['bills']) > 1 else ''})" for r in worse], fontsize=8.5)
    ax.set_ylabel("Notes and coins handed over")
    ax.set_title("Bills where greedy is beaten once the Rs 75 note exists")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.set_ylim(0, max(int(r["greedy_notes"]) for r in worse) + 2.5)
    ax.grid(axis="x", visible=False)
    save(fig, "fig6_case_study.png")
    write_table(
        "table6_case_study_greedy_failures",
        ["Bill (Rs)", "Bills", "Greedy with Rs 75", "Optimal with Rs 75", "Standard PKR"],
        [[r["amount_rs"], r["bills"], f"{r['greedy_notes']} ({r['greedy_combination']})",
          f"{r['optimal_notes']} ({r['optimal_combination']})",
          f"{std[int(r['amount_rs'])]['optimal_notes']} ({std[int(r['amount_rs'])]['optimal_combination']})"] for r in worse],
    )


# ---------------------------------------------------------------- slide charts
# Same data, restyled for the presentation theme (white, money green and gold, cool greys).
RED, INK, GREY, LIGHT = "#0B7A3B", "#1C191A", "#8D8B8C", "#CDDADE"  # RED is the theme accent (green)
GOLD, GOLD_DARK = "#E0A800", "#7A5600"


def _slide_style():
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Avenir Next", "Helvetica Neue", "DejaVu Sans"],
        "font.size": 15, "axes.labelsize": 15, "axes.titlesize": 16, "axes.edgecolor": GREY,
        "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "grid.color": "#E6EBEE",
        "lines.linewidth": 3, "lines.markersize": 8, "savefig.transparent": True,
    })


def slide_charts() -> None:
    _slide_style()
    out = RESULTS / "slides"
    out.mkdir(parents=True, exist_ok=True)

    # A. run time against A, PKR with Rs 75
    rows = [r for r in read("e1_runtime_vs_amount.csv") if r["status"] == "ok" and r["system"] == "PKR with Rs 75"]
    fig, ax = plt.subplots(figsize=(9, 5))
    spec = {"memo": (INK, "--", "Memoized"), "dp": (RED, "-", "Bottom-up DP"), "greedy": (GREY, "-", "Greedy")}
    for algo, (col, ls, label) in spec.items():
        pts = [(int(r["amount"]), float(r["median_ms"])) for r in rows if r["algorithm"] == algo]
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=col, linestyle=ls, marker="o")
        ax.annotate(label, (xs[-1], ys[-1]), xytext=(10, 0), textcoords="offset points", va="center", color=col, fontsize=15, fontweight="demibold")
    ex = [(int(r["amount"]), float(r["median_ms"])) for r in rows if r["algorithm"] == "exhaustive"]
    ax.plot(*zip(*ex), color=GOLD, marker="X", markersize=14, linestyle="none")
    ax.annotate("Exhaustive\n(gives up after A = 100)", ex[0], xytext=(14, 0), textcoords="offset points", va="center", color=GOLD_DARK, fontsize=13)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(60, 6e6)
    ax.set_xlabel("Amount A (rupees, log scale)"); ax.set_ylabel("Median time (ms, log scale)")
    ax.spines[["top", "right"]].set_visible(False); ax.grid(True, which="major")
    fig.savefig(out / "slide_runtime.png", dpi=200, bbox_inches="tight"); plt.close(fig)

    # B. greedy gap
    summary = read("e4_greedy_gap_summary.csv")
    fig, ax = plt.subplots(figsize=(9, 5))
    names = [r["system"] for r in summary]
    y = np.arange(len(names))
    sub = [100 * int(r["greedy_suboptimal"]) / int(r["amounts_formable"]) for r in summary]
    fail = [100 * int(r["greedy_no_answer"]) / int(r["amounts_formable"]) for r in summary]
    ax.barh(y, sub, color=RED, height=0.62)
    ax.barh([yi for yi, f in zip(y, fail) if f], [f for f in fail if f], color="white", edgecolor=GOLD, hatch="///", height=0.62, linewidth=1.5)
    for yi, s_, f in zip(y, sub, fail):
        t = s_ + f
        ax.text(t + 1.5, yi, "0% (safe)" if t == 0 else f"{t:.0f}%" + (" no answer" if f else ""), va="center",
                color=GREY if t == 0 else INK, fontsize=14, fontweight="demibold" if t else "normal")
    ax.set_yticks(y, names); ax.invert_yaxis(); ax.set_xlim(0, 100)
    ax.set_xlabel("Amounts 1 to 5,000 where greedy is not optimal (%)")
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="x"); ax.tick_params(axis="y", length=0)
    fig.savefig(out / "slide_greedy_gap.png", dpi=200, bbox_inches="tight"); plt.close(fig)

    # C. case study bills
    rows = read("case_study_per_amount.csv")
    worse = [r for r in rows if r["system"] == "PKR with Rs 75" and int(r["greedy_extra"]) > 0]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(len(worse))
    ax.bar(x - 0.2, [int(r["greedy_notes"]) for r in worse], 0.38, color=GOLD, label="Greedy")
    ax.bar(x + 0.2, [int(r["optimal_notes"]) for r in worse], 0.38, color=RED, label="Optimal (DP)")
    ax.set_xticks(x, [f"Rs {r['amount_rs']}" for r in worse], fontsize=12, rotation=0)
    ax.set_ylabel("Notes handed over")
    ax.legend(frameon=False, loc="upper left", ncols=2)
    ax.set_ylim(0, 7.5)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y")
    fig.savefig(out / "slide_case_study.png", dpi=200, bbox_inches="tight"); plt.close(fig)
    print("wrote results/slides/*.png")


if __name__ == "__main__":
    if "--slides" in sys.argv:
        slide_charts()
        raise SystemExit(0)
    figs = [fig_greedy_gap, fig_case_study, fig_runtime_vs_k, fig_exhaustive_growth, fig_memory, fig_runtime_vs_amount]
    for f in figs:
        try:
            f()
        except FileNotFoundError as exc:
            print(f"skipped {f.__name__}: {exc.filename} not found (run experiments.py first)", file=sys.stderr)
