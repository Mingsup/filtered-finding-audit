"""Redraw Figures 1-3 from reconstruction/paper_values.json and reconstruction/stats.py.

The original make_figures.py and observations.json were lost in 2026-12. This script rebuilds the
figures from values reported in the paper text (paper_values.json, NOT the original archive):
  Figure 1: Sol/Terra rows are recomputed from Table 2 labels and the inferred stage status of each
            credited observation; the Claude row is transcribed from the text.
  Figure 2: step curves are recomputed from Table 8 group ranks + Table 2 labels (+ the two Claude
            ranks given in Section 5.1) and checked against Table 6.
  Figure 3: Clopper-Pearson widths computed in stats.py (pure mathematics, no study data).
Output: figures/fig{1,2,3}.pdf in the arXiv package (paper/figures/ in the repository)
Usage: python reconstruction/make_figures.py
"""
import json
import pathlib
import sys as _sys

if hasattr(_sys.stdout, "reconfigure"):
    _sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to a legacy codepage
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Wedge  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stats  # noqa: E402

ROOT = HERE.parent
# In the arXiv package (anc/) write next to main.tex; in the repository write to paper/figures.
OUT = ROOT / "figures" if HERE.name == "anc" else ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
V = json.loads((HERE / "paper_values.json").read_text(encoding="utf-8"))
REFS = V["references"]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42})
GREY = "#555555"
BLUE, ORANGE, TEAL = "#2479e0", "#f26b2c", "#18c29c"


# ---------------------------------------------------------------- Figure 1
def stage_rows(labels, initial_status):
    """For each reference: best credit visible at discovery / initial candidates / final candidates."""
    final_q = set(V["table2_labels"]["in_final_queue_and_credited"])
    rank = {"F": 2, "P": 1, "-": 0}
    rows = {}
    for ref in REFS:
        obs = labels.get(ref, {})
        visible = [
            set(obs),
            {o for o in obs if initial_status[o] == "candidate"},
            {o for o in obs if int(o) in final_q},
        ]
        rows[ref] = [max((obs[o] for o in s), key=rank.get, default="-") for s in visible]
    return rows


def draw_marker(ax, x, y, kind, r=0.19):
    if kind == "F":
        ax.add_patch(Circle((x, y), r, color="#1a1a1a", lw=0))
    elif kind == "P":
        ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#1a1a1a", lw=1.6))
        ax.add_patch(Wedge((x, y), r, 90, 270, color="#1a1a1a", lw=0))
    else:
        ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#cccccc", lw=1.2))


def figure1():
    status = V["initial_status_inferred"]
    panels = {
        "Sol": stage_rows(V["table2_labels"]["Sol"], status),
        "Terra": stage_rows(V["table2_labels"]["Terra"], status),
        "Claude": V["figure1_stage_visibility"]["Claude"],
    }
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    ax.set_xlim(-1.3, 12.9)
    ax.set_ylim(-3.55, 1.05)
    ax.set_aspect("equal")
    ax.axis("off")
    cols = ["Discovery\n(236)", "Initial\ncandidates\n(34)", "Final\ncandidates\n(17)"]
    for p, (name, rows) in enumerate(panels.items()):
        x0 = p * 4.2
        ax.text(x0 - 0.35, 0.72, name, fontsize=10, ha="left", va="center")
        for j, ref in enumerate(REFS):
            y = -j * 0.62
            if p == 0:
                ax.text(-0.9, y, ref, fontsize=9, color=GREY, ha="left", va="center")
            for k in range(3):
                draw_marker(ax, x0 + 1.3 * k, y, rows[ref][k])
        for k, lab in enumerate(cols):
            ax.text(x0 + 1.3 * k, -2.25, lab, fontsize=7.5, color=GREY, ha="center", va="top", linespacing=1.0)
    ax.annotate("15 outside scope,\n70 unjudged", xy=(0.15, -0.02), xytext=(0.55, 0.62),
                fontsize=7.5, color=GREY, va="center", linespacing=1.0,
                arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8))
    fig.text(0.02, 0.03, "Filled: complete match. Half-filled: partial match only. Empty ring: no credited "
             "observation visible.\nCounts are observations visible at each stage.",
             fontsize=7, color=GREY, linespacing=1.0)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.12)
    fig.savefig(OUT / "fig1.pdf")
    plt.close(fig)
    return panels


# ---------------------------------------------------------------- Figure 2
def first_rank_per_ref(labels, ranks):
    """Earliest group rank at which each reference has a credited observation in the later queue."""
    first = {}
    for ref, obs in labels.items():
        rs = [ranks[o] for o in obs if ranks.get(o) is not None]
        if rs:
            first[ref] = min(rs)
    return first


def curve(first, max_k=50):
    return [sum(1 for r in first.values() if r <= k) for k in range(0, max_k + 1)]


def figure2():
    ranks = {o: d["group_rank"] for o, d in V["table8_observations"].items() if not o.startswith("_")}
    c = V["claude_reported"]
    firsts = {
        "Sol": first_rank_per_ref(V["table2_labels"]["Sol"], ranks),
        "Terra": first_rank_per_ref(V["table2_labels"]["Terra"], ranks),
        # Claude: obs 210 (M-8) at rank 6 and obs 136 (M-6) at rank 14; Table 6 shows {M-6, M-8}
        # for every k >= 20 and both complete M-1 matches lie outside the queue.
        "Claude": {"M-8": c["group_rank"]["210"], "M-6": c["group_rank"]["136"]},
    }
    # Consistency check against Table 6
    for row in V["table6_cumulative_visibility"]["rows"]:
        k = row["groups_read"]
        for who in ("Sol", "Terra", "Claude"):
            got = sorted(r for r, f in firsts[who].items() if f <= k)
            assert got == sorted(row[who]), (who, k, got, row[who])
    ks = list(range(0, 51))
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    style = {"Sol": (BLUE, "-", 0.07), "Terra": (ORANGE, (0, (4, 2.5)), 0.0), "Claude": (TEAL, (0, (1, 1.6)), -0.07)}
    for who, (col, ls, off) in style.items():
        ys = [y + off for y in curve(firsts[who])]
        ax.step(ks, ys, where="post", color=col, ls=ls, lw=2.2, label=who)
    ax.axvline(20, color=GREY, ls=":", lw=1)
    ax.text(20.4, 3.33, "default display (20)", fontsize=7.5, color=GREY, va="center")
    ax.text(50.8, 2.0, "Sol and Claude (2)", fontsize=7.5, va="center")
    ax.text(50.8, 1.0, "Terra (1)", fontsize=7.5, va="center")
    ax.set_xlim(0, 66)
    ax.set_ylim(-0.2, 3.45)
    ax.set_yticks([0, 1, 2, 3])
    ax.set_xlabel("Groups read in queue order")
    ax.set_ylabel("Distinct references\nwith a credited match")
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=8, handlelength=2.2)
    fig.text(0.5, 0.01, "All visible matches are partial. Claude's partial criterion is broader.",
             fontsize=7, color=GREY, ha="center")
    fig.subplots_adjust(left=0.16, right=0.98, top=0.97, bottom=0.24)
    fig.savefig(OUT / "fig2.pdf")
    plt.close(fig)
    return firsts


# ---------------------------------------------------------------- Figure 3
def figure3():
    curves = stats.fig3_curves()
    fig, ax = plt.subplots(figsize=(5.0, 2.75))
    for (name, pts), col, ls in zip(curves.items(), (BLUE, ORANGE), ("-", (0, (4, 2.5)))):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=col, ls=ls, lw=1.8, marker="o", ms=3.2, label=name)
        ax.text(41, ys[-1] + (-0.02 if "20" in name else 0.04), name, fontsize=7.5, va="center")
    for x, lab in ((4, "this study (n=4)"), (15, "n=15")):
        ax.axvline(x, color=GREY, ls=":", lw=1)
        ax.text(x + 0.4, 0.96, lab, fontsize=7, color=GREY, va="center")
    ax.set_xlim(2, 52)
    ax.set_ylim(0, 1.0)
    ax.set_xticks([10, 20, 30, 40, 50])
    ax.set_xlabel("Number of reference issues")
    ax.set_ylabel("Width of exact 95% interval")
    ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper right", bbox_to_anchor=(0.92, 0.88), frameon=False, fontsize=8)
    fig.text(0.5, 0.01, "Computed Clopper-Pearson widths at sizes where the share is a whole count; no study data.",
             fontsize=6.5, color=GREY, ha="center")
    fig.subplots_adjust(left=0.15, right=0.98, top=0.97, bottom=0.21)
    fig.savefig(OUT / "fig3.pdf")
    plt.close(fig)


if __name__ == "__main__":
    panels = figure1()
    print("Figure 1 rows:", json.dumps(panels))
    print("Figure 2 first ranks:", figure2(), "(Table 6 check passed)")
    figure3()
    print("Wrote", sorted(p.name for p in OUT.glob("fig*.pdf")))
