"""charts.py <folder with the result files> <folder for the pictures>"""
import os, sys, json, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
SRC, OUT = sys.argv[1], sys.argv[2]; INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"; BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "ytick.major.pad": 11, "legend.frameon": False, "savefig.dpi": 200})
read = lambda f: json.load(open(f"{SRC}/{f}.json")) if os.path.exists(f"{SRC}/{f}.json") else None
def title(fig, head, sub): h = fig.get_figheight(); fig.text(.02, 1 - .12 / h, head, fontsize=14, weight="bold", va="top"); fig.text(.02, 1 - .42 / h, sub, fontsize=10.5, color=SOFT, va="top", linespacing=1.35)
def save(fig, name): os.makedirs(OUT, exist_ok=True); fig.savefig(f"{OUT}/{name}.png", facecolor="white"); plt.close(fig)
models = lambda D: [D[s] for s in D if s.isdigit()]; pct = lambda v, _=None: f"{100 * v:.0f}%"
SETS = [("test", "Ordinary new programs"), ("outside", "Objects outside the recordings"), ("tuned", "Programs tuned in the model"), ("broken", "Programs with a fault"), ("alike", "Programs that differ less*")]


def methods():
    """Round 1: the same number of approvals, how many really fail."""
    M = [m for m in models(read("test")) if m["inside"]]; g = lambda *ks: [min(m["others"][k]["wrong"] for k in ks if k in m["others"]) for m in M if ks[0] in m["others"]]
    rows = [("The written rule", [m["wrong_inside"][0] for m in M], BLUE), ("The simplest fix", g("agree", "closest"), ORANGE), ("A few real trials", g("few_plain", "few_fixed", "few_agree"), ORANGE), ("The job alone", g("job"), ORANGE), ("Trust every pass", g("trust_all"), ORANGE), ("The job + 5 real runs", g("job_5"), AQUA), ("The job + the program's settings", g("job_settings"), AQUA), ("Ordinary simulator, set up by hand", g("simulator"), AQUA), ("Black box, same facts + 3 more", g("box"), AQUA)]; rows = [r for r in rows if r[1]]
    fig, ax = plt.subplots(figsize=(8.6, 1.75 + .42 * len(rows))); h = fig.get_figheight(); fig.subplots_adjust(.36, .62 / h, .93, 1 - 1.25 / h); ax.grid(axis="x", color=GRID, lw=1); y = [i + (.45 if i >= 5 else 0) for i in range(len(rows))]
    for i, (n, v, c) in zip(y, rows): ax.plot([0, np.mean(v)], [i, i], color=c, lw=2, solid_capstyle="round"); ax.plot(v, [i] * len(v), "o", color=c, ms=8, mec="white", mew=2, zorder=3, clip_on=False); ax.text(max(v) + .008, i, f"{100 * np.mean(v):.1f}%", va="center", fontsize=10, bbox=dict(fc="white", ec="none", pad=1.5))
    ax.axvline(.1, color=SOFT, lw=1.5, dashes=(4, 2.7)); ax.text(.1, -.85, " the promise, 10%", color=SOFT, fontsize=9.5, va="center"); ax.set_ylim(max(y) + .6, -1.2); ax.set_yticks(y, [r[0] for r in rows], color=INK); ax.set_xlim(0, None); ax.xaxis.set_major_formatter(pct); ax.set_xlabel("Approved cases that really fail"); ax.spines["left"].set_visible(False)
    title(fig, "Which approvals can you believe?", "Round 1, in simulation. Every way approves the same number of cases. Dots: the 3 world models.\nOrange: the rule has to beat these. Green: reported beside it."); save(fig, "round1_methods")


def promise():
    """Does 'at most 10% wrong' hold on each set?"""
    S = [(n, models(read(f))) for f, n in SETS if read(f)]; fig, ax = plt.subplots(figsize=(8.6, 1.9 + .62 * len(S))); h = fig.get_figheight(); fig.subplots_adjust(.30, .62 / h, .95, 1 - 1.30 / h); ax.grid(axis="x", color=GRID, lw=1); ax.axvline(.1, color=SOFT, lw=1.5, dashes=(4, 2.7)); ax.text(.1, -.72, " the promise, 10%", color=SOFT, fontsize=9.5, va="center")
    for i, (n, M) in enumerate(S):
        for j, m in enumerate(M):
            y = i + .2 * (j - (len(M) - 1) / 2)
            if m["inside"]: a, lo, hi = m["wrong_inside"]; ax.plot([lo, hi], [y, y], color=BLUE, lw=2, solid_capstyle="round"); ax.plot(a, y, "o", color=BLUE, ms=8, mec="white", mew=2, zorder=3, label="passes the rule accepts" if i == j == 0 else None); ax.plot(a + m["gap"][0], y, "o", color=ORANGE, ms=8, mec="white", mew=2, zorder=3, label="passes it rejects" if i == j == 0 else None)
    ax.set_yticks(range(len(S)), [s[0] for s in S], color=INK); ax.set_ylim(len(S) - .45, -1.); ax.set_xlim(0, None); ax.xaxis.set_major_formatter(pct); ax.set_xlabel("Passes in the model that really fail"); ax.spines["left"].set_visible(False); H, L = ax.get_legend_handles_labels(); fig.legend(H, L, loc="upper left", bbox_to_anchor=(.012, 1 - .72 / h), ncols=2, fontsize=10, handletextpad=.3, columnspacing=1.5)
    title(fig, "Does the promise hold?", "In simulation. One row of dots for each of the 3 world models. Line: 95% interval.\n*Reported beside the verdict. Doesn't count for it."); save(fig, "promise")


def who_wins():
    """The rule against the two ways without a world model, on every set."""
    S = [(n, models(read(f))) for f, n in SETS if read(f)]; W = [("the rule (needs the world model)", BLUE, lambda m: m["wrong_inside"][0]), ("the job alone (no world model)", ORANGE, lambda m: m["others"]["job"]["wrong"]), ("ordinary simulator, set up by hand (no world model)", AQUA, lambda m: m["others"]["simulator"]["wrong"])]
    fig, ax = plt.subplots(figsize=(8.6, 1.9 + .5 * len(S))); h = fig.get_figheight(); fig.subplots_adjust(.32, .62 / h, .95, 1 - 1.35 / h); ax.grid(axis="x", color=GRID, lw=1); ax.axvline(.1, color=SOFT, lw=1.5, dashes=(4, 2.7)); ax.text(.1, -.68, " the promise, 10%", color=SOFT, fontsize=9.5, va="center")
    for i, (n, M) in enumerate(S):
        v = [np.mean([g(m) for m in M]) for _, _, g in W]; ax.plot([min(v), max(v)], [i, i], color=GRID, lw=3, zorder=1); near = abs(v[0] - v[1]) < .012
        for (l, c, _), x, d in zip(W, v, (-.13 * near, .13 * near, 0)): ax.plot(x, i + d, "o", color=c, ms=9, mec="white", mew=2, zorder=3, label=l if i == 0 else None)
    ax.set_yticks(range(len(S)), [s[0] for s in S], color=INK); ax.set_ylim(len(S) - .5, -1.); ax.set_xlim(0, None); ax.xaxis.set_major_formatter(pct); ax.set_xlabel("Approved cases that really fail (average of the 3 world models)"); ax.spines["left"].set_visible(False); H, L = ax.get_legend_handles_labels(); fig.legend(H, L, loc="upper left", bbox_to_anchor=(.012, 1 - .68 / h), ncols=3, fontsize=9.5, handletextpad=.2, columnspacing=1.)
    title(fig, "Do you need the world model?", "In simulation. All three approve the same number of cases on each set. *Doesn't count for the verdict."); save(fig, "who_wins")


def real():
    """Round 2b: real robots, by task."""
    R = read("twintrial"); T = [(k, v) for k, v in R["by task"].items()]; NAME = dict(T1="fold the towel", T2="close the laptop", T3="pull out a tissue", T4="pen in the cup", T5="block on the plate", T6="stack the block", T7="move the towel"); rows = [(NAME[k], v["accepted"], v["passes"] - v["accepted"], v["inside"], v["outside"]) for k, v in T]
    fig, ax = plt.subplots(figsize=(8.6, 1.9 + .42 * len(rows))); h = fig.get_figheight(); fig.subplots_adjust(.25, .62 / h, .80, 1 - 1.25 / h); ax.grid(axis="x", color=GRID, lw=1); ax.text(1.03, -.9, "accepted / rejected", transform=ax.get_yaxis_transform(), color=SOFT, fontsize=9.5, va="center")
    for i, (n, a, b, x, y) in enumerate(rows):
        q = i
        if x is not None and y is not None: ax.plot([x, y], [q, q], color=GRID, lw=3, zorder=1)
        for v, c, l, o in ((y, ORANGE, "passes the rule rejects", 2), (x, BLUE, "passes the rule accepts", 3)):
            if v is not None: ax.plot(v, q, "o", color=c, ms=9, mec="white", mew=2, zorder=o, clip_on=False)
        ax.text(1.03, q, f"{a} / {b}", transform=ax.get_yaxis_transform(), va="center", fontsize=10)
    for c, l in ((BLUE, "passes the rule accepts"), (ORANGE, "passes it rejects")): ax.plot([], [], "o", color=c, ms=8, label=l)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], color=INK); ax.set_ylim(len(rows) - .5, -1.3); ax.set_xlim(0, 1); ax.xaxis.set_major_formatter(pct); ax.set_xlabel("Passes in the model that really failed"); ax.spines["left"].set_visible(False); H, L = ax.get_legend_handles_labels(); fig.legend(H, L, loc="upper left", bbox_to_anchor=(.012, 1 - .84 / h), ncols=2, fontsize=10, handletextpad=.3, columnspacing=1.5)
    title(fig, "On real robots, does a rule from six tasks work on the seventh?", "Too weak to say. If the outcomes are shuffled between trials of the same task and program,\nthe gap is nearly as large. 402 passes of five video world models (TwinTrial)."); save(fig, "round2b_real")


if read("test"): methods(); promise(); who_wins()
if read("twintrial"): real()
