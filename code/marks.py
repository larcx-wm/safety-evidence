"""Every number that decides. w: a case's true share of failed real runs. m: which cases are approved, 0 to 1 each (ties share the last places). who: the program. All intervals are 95%, from resampling whole programs 10,000 times."""
import numpy as np
from trust import ALPHA
def boot(who, n=10000, seed=1): u, i = np.unique(who, return_inverse=True); g = np.random.default_rng(seed); return i, len(u), g.multinomial(len(u), np.full(len(u), 1 / len(u)), n)
def sums(w, m, who): i, G, W = boot(who); a, b = np.bincount(i, w * m, G), np.bincount(i, np.asarray(m, float), G); return a.sum() / max(b.sum(), 1e-9), (W @ a) / np.maximum(W @ b, 1e-9)
def span(x, v): return float(x), *(float(q) for q in np.quantile(v, (.025, .975)))
def share(w, m, who): return span(*sums(w, m, who))
def differ(w, m1, m2, who): (a, v), (b, u) = sums(w, m1, who), sums(w, m2, who); return span(a - b, v - u)
def top(score, pool, n):
    """The n cases of the pool with the highest score. Cases that tie for the last places share them."""
    s = np.where(pool, score, -np.inf).astype(float); n = min(n, int(pool.sum())); m = np.zeros(len(s))
    if n == 0: return m
    last = np.sort(s)[::-1][n - 1]; m[s > last] = 1; t = s == last; m[t] = (n - m.sum()) / t.sum(); return m
GAP, KEPT, LEFT, USEFUL = .05, .125, 1 / 3, .02
RIVALS = {"trust every pass": ("trust_all",), "the simplest fix": ("agree", "closest"), "a few real trials": ("few_plain", "few_fixed", "few_agree"), "the job alone": ("job",)}               # of several ways the one that does best on the test counts
ENGINEER = ("job_5", "job_settings", "simulator")
def best(o, ways): return min((o[k] for k in ways if k in o), key=lambda v: v["wrong"])
def decide(r):
    """The marks of the plan for one world model on one set of cases. r: what score.report returns."""
    if not r["inside"]: return {"1 real": False, "2 kept": False, "3 not empty": False, **{f"4 {k}": False for k in RIVALS}, "broken": False, "better without a world model": [k for k in ENGINEER if k in r["others"]]}
    a, lo, hi = r["wrong_inside"]; o = r["others"]
    return {"1 real": r["gap"][0] >= GAP and r["gap"][1] > 0, "2 kept": a <= ALPHA and hi <= KEPT, "3 not empty": r["inside"] >= LEFT * r["passes"], **{f"4 {k}": best(o, v)["more"][0] >= USEFUL and best(o, v)["more"][1] > 0 for k, v in RIVALS.items()}, "broken": lo > ALPHA, "better without a world model": [k for k in ENGINEER if k in o and o[k]["more"][2] < 0]}
def verdict(R, real):
    """R: set -> world model -> marks. real: state of round 2b. A mark counts only if all three world models meet it."""
    assert all(sorted(R[q]) == ["1", "2", "3"] for q in R), "a set doesn't hold exactly the three world models"
    every = {q: {m: all(R[q][s][m] for s in R[q]) for m in next(iter(R[q].values())) if m[0].isdigit()} for q in R}; t = every["test"]; hard = ("outside", "tuned", "broken"); promise = {q: "kept" if every[q]["2 kept"] else "broken" if sum(R[q][s]["broken"] for s in R[q]) >= 2 else "unclear" for q in ("test", *hard)}
    missed = [m for m in ("1 real", "2 kept", "4 trust every pass", "4 the simplest fix", "4 the job alone") if not t[m]]; gone = all(promise[q] == "broken" for q in hard) and real != "agrees"
    if missed or gone: v, why = "fails", [f"round 1 misses mark {m}" for m in missed] + ["the promise breaks on all three sets of round 2a, and real robots don't agree"] * gone
    else:
        why = [f"round 1 misses mark {m}" for m in t if not t[m]] + [f"the promise is {promise[q]} on the set '{q}'" for q in hard if promise[q] != "kept"] + [f"on the set '{q}' wrong passes are not clearly rarer inside the rule" for q in hard if not every[q]["1 real"]] + ["real robots disagree"] * (real == "disagrees"); v = "mixed" if why else "holds"
    return dict(verdict=v, because=why, only_in_simulation=real != "agrees", promise=promise, clearly_better_without_a_world_model=[k for k in ENGINEER if sum(k in R["test"][s]["better without a world model"] for s in R["test"]) >= 2], real=real, marks=every)
