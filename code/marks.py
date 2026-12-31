"""marks.py: every number that decides. A set of cases holds, for each world model, the 12 imagined runs, and for each case the outcomes of its real runs."""
import numpy as np
from trust import holds, limit, ALPHA
def boot(who, n=10000, seed=1): u, i = np.unique(who, return_inverse=True); g = np.random.default_rng(seed); return i, len(u), g.multinomial(len(u), np.full(len(u), 1 / len(u)), n)
def share(w, m, who, side=(.025, .975)):
    """Share of wrong ones among the cases in m, with its interval, whole programs resampled."""
    i, G, W = boot(who); a, b = np.bincount(i[m], w[m], G), np.bincount(i[m], minlength=G); v = (W @ a) / np.maximum(W @ b, 1); return float(a.sum() / max(b.sum(), 1)), *(float(x) for x in np.quantile(v, side))
def differ(w, m1, m2, who):
    """Share of wrong ones in m1 minus the share in m2."""
    i, G, W = boot(who); f = lambda m: (np.bincount(i[m], w[m], G), np.bincount(i[m], minlength=G)); (a, b), (c, d) = f(m1), f(m2); v = (W @ a) / np.maximum(W @ b, 1) - (W @ c) / np.maximum(W @ d, 1); return float(a.sum() / max(b.sum(), 1) - c.sum() / max(d.sum(), 1)), *(float(x) for x in np.quantile(v, (.025, .975)))
def top(score, pool, n, seed=0):
    """The n cases of the pool with the highest score. Ties are broken by lot."""
    s = np.where(pool, score + 1e-9 * np.random.default_rng(seed).random(len(score)), -np.inf); m = np.zeros(len(score), bool); m[np.argsort(-s)[:n]] = True; return m & pool
GAP, KEPT, LEFT, USEFUL = .05, .125, 1 / 3, .02; RIVALS = dict(trust_all="trust every pass", all_12="the simplest fix", few="a few real trials", no_model="no world model")
def decide(r):
    """The marks of the plan for one world model on one set of cases. r: what score.report returns."""
    if not r["inside"]: return {"1 real": False, "2 kept": False, "3 not empty": False, **{f"4 {v}": False for v in RIVALS.values()}}
    o = dict(r["others"]); o["few"] = min((o["few_plain"], o["few_fixed"]), key=lambda v: v["wrong"])                                 # the stronger of the two counts, whichever it is on the test
    return {"1 real": r["gap"][0] >= GAP and r["gap"][1] > 0, "2 kept": r["wrong_inside"][0] <= ALPHA and r["wrong_inside"][2] <= KEPT, "3 not empty": r["inside"] >= LEFT * r["passes"], **{f"4 {v}": o[k]["more"][0] >= USEFUL and o[k]["more"][1] > 0 for k, v in RIVALS.items()}}
def verdict(R, real):
    """R: set -> world model -> marks. real: state of round 2b. A mark counts as passed only if all three world models pass it."""
    a = {q: {m: all(R[q][s][m] for s in R[q]) for m in next(iter(R[q].values()))} for q in R}; t = a["test"]; hard = all(a[q][m] for q in ("broken", "outside", "tuned") for m in ("1 real", "2 kept"))
    v = "fails" if not (t["1 real"] and t["2 kept"] and t["4 trust every pass"] and t["4 the simplest fix"] and t["4 no world model"]) else "holds" if all(t.values()) and hard and real != "disagrees" else "mixed"
    return dict(verdict=v, marks=a, real=real)
