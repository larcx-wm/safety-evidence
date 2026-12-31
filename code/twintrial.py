"""Round 2b: real robots. twintrial.py facts | rehearse | test
The passes of five world models on 419 real trials (TwinTrial-Franka419, closed loop, CC BY 4.0). The rule is written on six tasks and tried on the seventh, for each task in turn.
facts: counts of the inputs, no real outcome is read. rehearse: the whole pipeline on made-up outcomes. test: once, after freezing."""
import os, sys, json, numpy as np
from trust import atoms, holds
TT = os.environ.get("TWINTRIAL", "twintrial"); MODELS = ("ctrl-world", "ego-100k", "ego-20k", "ego-20k-real-rollouts", "wan-init"); PROMISE = .20; Q = ("clarity", "robot_integrity", "object_permanence", "physical_plausibility", "view_consistency", "judgeability")
FACTS = dict(share=("min", (.2, .3, .5, .7)), agree=("min", (1, 2, 3, 4)), validity=("min", (3, 4)), credible=("min", (1, 2)), quality=("min", (2, 3, 4)), score=("min", (.92, .94, .96)))
def load(outcomes=False):
    """One row per pass: which model, trial, task, program, and the facts known before the real run."""
    V = {m: sorted((json.loads(l) for l in open(f"{TT}/results/franka419-closed/{m}/verdicts.jsonl")), key=lambda v: v["case_id"]) for m in MODELS}; ok = np.array([[v["success"] for v in V[m]] for m in MODELS]); R = []
    cells = np.array([v["cell"] for v in V[MODELS[0]]]); real = {j["case_id"]: (j["label_success_30s"], j["label_success_anytime"]) for j in map(json.loads, open(f"{TT}/metadata.jsonl"))} if outcomes else {}
    for a, m in enumerate(MODELS):
        for i, v in enumerate(V[m]):
            same = (cells == v["cell"]) & (np.arange(len(cells)) != i); R.append(dict(model=a, trial=i, task=v["task"], program=v["policy"], passed=v["success"], share=ok[a, same].mean(), agree=ok[:, i].sum() - ok[a, i], validity=v["validity"], credible=dict(corrupt=0, uncertain=1, credible=2)[v["simulation_quality"]], quality=min(v["quality"][k] for k in Q), score=v["success_score"], real=real.get(v["case_id"], (None, None))[0], later=real.get(v["case_id"], (None, None))[1]))
    return {k: np.array([r[k] for r in R]) for k in R[0]}
def gap(x, wrong, task, trial):
    """Wrong passes outside minus inside, always compared within the same task. Errors may go together within a task, and within a real trial that several world models share. The wider of the two intervals counts, with the t limits for the few tasks that have both kinds of passes."""
    from scipy.stats import t
    u = [k for k in np.unique(task) if 0 < x[task == k].sum() < (task == k).sum()]; m = np.isin(task, u); G = len(u)
    if G < 3: return np.nan, np.nan, np.nan, G
    a, y, k = (~x[m]).astype(float), wrong[m].astype(float), task[m]; c = lambda v: v - np.array([v[k == q].mean() for q in u])[np.searchsorted(u, k)]; a, y = c(a), c(y); b = a @ y / (a @ a); e = a * (y - b * a); by_task = sum(e[k == q].sum() ** 2 for q in u) * G / (G - 1); by_trial = (np.bincount(np.unique(trial[m], return_inverse=True)[1], e) ** 2).sum(); q = t.ppf(.975, G - 1) * np.sqrt(max(by_task, by_trial)) / (a @ a); return float(b), float(b - q), float(b + q), G
def state(g): return "agrees" if g[0] >= .05 and g[1] > 0 else "disagrees" if g[2] < .05 else "too weak to say"
def best_rule(F, wrong, trial, third=1 / 3):
    """At most two conditions that keep a third of the passes, with the smallest upper limit of wrong passes."""
    A = atoms(F, FACTS); best = (9, None, None); u, i = np.unique(trial, return_inverse=True); C = [(a,) for a in range(len(A))] + [(a, b) for a in range(len(A)) for b in range(a) if A[a][0][0] != A[b][0][0]]
    for c in C:
        m = np.all([A[a][1] for a in c], 0)
        if m.mean() < third: continue
        k, n = np.bincount(i[m], wrong[m], len(u)), np.bincount(i[m], minlength=len(u)); r = k.sum() / n.sum(); up = r + 1.645 * np.sqrt(((k - r * n) ** 2).sum()) / n.sum()                     # passes on the same real trial are not independent
        if up < best[0]: best = (up, [A[a][0] for a in c], r)
    return best[1], best[2]
def leave_out(P, real, by="task"):
    """For each task: the rule from the other tasks, tried on this one. Returns which passes the rules accept, and the rules."""
    inside, rules = np.zeros(len(real), bool), {}
    for k in np.unique(P[by]): a = P[by] != k; rule, r = best_rule({f: P[f][a] for f in FACTS}, ~real[a], P["trial"][a]); rules[str(k)] = rule, r; inside |= (P[by] == k) & holds(rule, {f: P[f] for f in FACTS})
    return inside, rules
def as_good(P, y, cell, g0, n, rng):
    """Is it only that one program is better than another? Shuffles the outcomes among trials of the same task and program, redoes everything, and returns how often the gap is at least as large."""
    groups, more = [np.flatnonzero(cell == c) for c in np.unique(cell)], []
    for _ in range(n):
        q = y.copy()
        for i in groups: q[i] = q[rng.permutation(i)]
        q = q[P["trial"]]; x, _r = leave_out(P, q); more.append(gap(x, ~q, P["task"], P["trial"])[0])
    return float(np.mean(np.nan_to_num(np.array(more), nan=0) >= g0))
SHUFFLE = .05                                                                          # "agrees" needs at most this share
def rehearse(n=300, m=100):
    """The whole step on made-up outcomes, with the shuffles: one outcome per real trial, tasks and programs that differ, and an effect of one kind of fact. Last, a world where no fact matters, but one program is much better: two trials of a case agree in 68%, and the program explains more than the task."""
    D = load(); p = D["passed"]; P = {k: v[p] for k, v in D.items()}; cells = sorted({(a, b) for a, b in zip(D["task"], D["program"])}); where = {c: i for i, c in enumerate(cells)}; cell = np.zeros(419, int); cell[D["trial"]] = [where[a, b] for a, b in zip(D["task"], D["program"])]; T, Q = (sorted({c[i] for c in cells}) for i in (0, 1)); of = np.array([[T.index(a), Q.index(b)] for a, b in cells]); better = np.array([{"pi05": 1., "pi0fast": 0., "pi0": -1.}[q] for q in Q]); N = np.bincount(P["trial"], minlength=419)
    for fact, effect in (("quality", 0.), ("quality", .8), ("quality", 1.6), ("agree", .8), ("agree", 1.6), ("share", .8), ("share", 1.6), ("program", 1.3)):
        z = np.bincount(P["trial"], (P[fact] - P[fact].mean()) / P[fact].std(), 419) / np.maximum(N, 1) if fact != "program" else better[of[cell, 1]]; g, r, two = np.random.default_rng(1), [], []
        for _ in range(n):
            base = g.normal(1., 1.1, len(cells)) if fact != "program" else 1. + g.normal(0, .85, len(T))[of[:, 0]] + g.normal(0, .5, len(cells)); s = base[cell] + effect * z; y = s + g.logistic(size=419) > 0; f = 1 / (1 + np.exp(-s)); two.append((f ** 2 + (1 - f) ** 2).mean()); real = y[P["trial"]]; x, _r = leave_out(P, real); d = gap(x, ~real, P["task"], P["trial"]); a = state(d); r.append((a, "too weak to say" if a == "agrees" and as_good(P, y, cell, d[0], m, g) > SHUFFLE else a, d[0], x.mean()))
        q = [b for _, b, *_ in r]; print(f"made-up effect of '{fact}', strength {effect}: average gap {100 * np.nanmean([v[2] for v in r]):+.0f} points, accepts {np.mean([v[3] for v in r]):.0%}, two trials agree in {np.mean(two):.0%}; agrees {q.count('agrees') / n:.1%} (without the shuffles {[v[0] for v in r].count('agrees') / n:.1%}), too weak to say {q.count('too weak to say') / n:.0%}, disagrees {q.count('disagrees') / n:.0%}", flush=True)
HAND = [("credible", "min", 2), ("agree", "min", 2)]                                   # written by hand before any outcome was split: a believable video, and two of the four other world models agree
def test():
    """Everything reported for round 2b. Only the state decides."""
    D = load(outcomes=True); p = D["passed"]; P = {k: v[p] for k, v in D.items()}; real = P["real"].astype(bool); wrong = ~real; T = P["task"]; inside, rules = leave_out(P, real); g = gap(inside, wrong, T, P["trial"]); one = lambda m, v=wrong: float(v[m].mean()) if m.any() else None; pair = lambda m: dict(accepted=int(m.sum()), inside=one(inside & m), outside=one(~inside & m))
    r = {"passes": int(len(real)), "wrong among all passes": one(np.ones(len(real), bool)), "accepted": int(inside.sum()), "wrong inside": one(inside), "wrong outside": one(~inside), "gap within tasks, low, high, tasks": g, "state": state(g), "rules": rules}
    r["by task"] = {t: dict(passes=int((T == t).sum()), **{k: (int((inside & (T == t)).sum()) if k == "accepted" else v) for k, v in pair(T == t).items()}) for t in np.unique(T)}; r["by model"] = {m: dict(accepted=int((inside & (P["model"] == a)).sum()), inside=one(inside & (P["model"] == a)), outside=one(~inside & (P["model"] == a))) for a, m in enumerate(MODELS)}; r["by program"] = {m: dict(accepted=int((inside & (P["program"] == m)).sum()), inside=one(inside & (P["program"] == m)), outside=one(~inside & (P["program"] == m))) for m in np.unique(P["program"])}
    h = holds(HAND, P); r["rule by hand"] = dict(accepted=int(h.sum()), inside=one(h), outside=one(~h), gap=gap(h, wrong, T, P["trial"])); later = ~P["later"].astype(bool); r["if success after 30 seconds counts too"] = dict(inside=one(inside, later), outside=one(~inside, later), gap=gap(inside, later, T, P["trial"]))
    rng = np.random.default_rng(0); y = np.zeros(419, bool); y[D["trial"]] = D["real"]; cell = np.zeros(419, dtype="U20"); cell[D["trial"]] = [f"{a} {b}" for a, b in zip(D["task"], D["program"])]; r["share of shuffles within task and program with a gap at least as large"] = c = as_good(P, y, cell, g[0], 2000, rng)
    if r["state"] == "agrees" and c > SHUFFLE: r["state"] = "too weak to say"            # then it may only be that one program is better
    n = int(inside.sum()); of = lambda t, q: np.flatnonzero(cell == f"{t} {q}"); other = np.array([y[np.concatenate([of(t, q) for t in np.unique(T) if t != a])].mean() for a, q in zip(T, P["program"])])
    from marks import top
    def same(s): m = top(np.asarray(s, float), np.ones(len(real), bool), n); return float((m * wrong).sum() / m.sum())
    five = np.mean([same([y[rng.choice(np.setdiff1d(of(t, q), [i]), 5, replace=False)].mean() for t, q, i in zip(T, P["program"], P["trial"])]) for _ in range(200)])
    r["same number, other ways"] = {"models that agree": same(P["agree"]), "share of imagined runs that pass": same(P["share"]), "the judge's own score": same(P["score"]), "the program's real record on the other tasks": same(other), "5 real trials of the same program and task (never the trial itself)": float(five)}
    return r, dict(inside=inside, wrong=wrong, **{k: P[k] for k in ("task", "program", "model", "trial", *FACTS)})
if __name__ == "__main__" and sys.argv[1] == "facts": D = load(); print("rule by hand accepts", int(holds(HAND, {k: v[D["passed"]] for k, v in D.items() if k in FACTS}).sum()), "passes"); print({k: np.unique(v[D["passed"]], return_counts=True) for k, v in D.items() if k in FACTS or k in ("model", "task")})
if __name__ == "__main__" and sys.argv[1] == "rehearse": rehearse()
if __name__ == "__main__" and sys.argv[1] == "test":
    from round import guard, OUT, plain
    load(); assert os.path.exists(f"{TT}/metadata.jsonl"), "no metadata.jsonl"; c = guard("twintrial"); r, raw = test(); np.savez_compressed(f"{OUT}/twintrial_raw.npz", commit=c, **raw); json.dump(plain(r), open(f"{OUT}/twintrial.json", "w"), indent=1); print("saved")
