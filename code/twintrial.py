"""Round 2b: real robots. twintrial.py facts | rehearse | test
The passes of five world models on 419 real trials (TwinTrial-Franka419, closed loop, CC BY 4.0). The rule is written on six tasks and tried on the seventh, for each task in turn.
facts: counts of the inputs, no real outcome is read. rehearse: the whole pipeline on made-up outcomes. test: once, after freezing."""
import os, sys, json, numpy as np
from trust import atoms, holds
TT = os.environ.get("TWINTRIAL", os.path.expanduser("~/twintrial")); MODELS = ("ctrl-world", "ego-100k", "ego-20k", "ego-20k-real-rollouts", "wan-init"); PROMISE = .20; Q = ("clarity", "robot_integrity", "object_permanence", "physical_plausibility", "view_consistency", "judgeability")
FACTS = dict(share=("min", (.2, .3, .5, .7)), agree=("min", (1, 2, 3, 4)), validity=("min", (3, 4)), credible=("min", (1, 2)), quality=("min", (2, 3, 4)), score=("min", (.92, .94, .96)))
def load(outcomes=False):
    """One row per pass: which model, trial, task, program, and the facts known before the real run."""
    V = {m: sorted((json.loads(l) for l in open(f"{TT}/results/franka419-closed/{m}/verdicts.jsonl")), key=lambda v: v["case_id"]) for m in MODELS}; ok = np.array([[v["success"] for v in V[m]] for m in MODELS]); R = []
    cells = np.array([v["cell"] for v in V[MODELS[0]]]); real = {j["case_id"]: j["label_success_30s"] for j in map(json.loads, open(f"{TT}/metadata.jsonl"))} if outcomes else {}
    for a, m in enumerate(MODELS):
        for i, v in enumerate(V[m]):
            same = (cells == v["cell"]) & (np.arange(len(cells)) != i); R.append(dict(model=a, trial=i, task=v["task"], program=v["policy"], passed=v["success"], share=ok[a, same].mean(), agree=ok[:, i].sum() - ok[a, i], validity=v["validity"], credible=dict(corrupt=0, uncertain=1, credible=2)[v["simulation_quality"]], quality=min(v["quality"][k] for k in Q), score=v["success_score"], real=real.get(v["case_id"])))
    return {k: np.array([r[k] for r in R]) for k in R[0]}
def gap(x, wrong, task):
    """Wrong passes outside minus inside, always compared within the same task. The interval lets errors go together within a task, with the t limits for the tasks that have both."""
    from scipy.stats import t
    u = [k for k in np.unique(task) if 0 < x[task == k].sum() < (task == k).sum()]; m = np.isin(task, u); G = len(u)
    if G < 3: return np.nan, np.nan, np.nan, G
    a, y, k = (~x[m]).astype(float), wrong[m].astype(float), task[m]; c = lambda v: v - np.array([v[k == q].mean() for q in u])[np.searchsorted(u, k)]; a, y = c(a), c(y); b = a @ y / (a @ a); e = y - b * a; se = np.sqrt(sum((a[k == q] @ e[k == q]) ** 2 for q in u) * G / (G - 1)) / (a @ a); q = t.ppf(.975, G - 1) * se; return float(b), float(b - q), float(b + q), G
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
def rehearse(n=200):
    D = load(); p = D["passed"]; P = {k: v[p] for k, v in D.items()}; g = np.random.default_rng(0)
    for effect in (0., 1., 2.):
        w = []; share = []
        for s in range(n):
            cell = {c: g.normal(1.0, 1.1) for c in {(a, b) for a, b in zip(D["task"], D["program"])}}; trial = g.normal(0, 1., 419); z = np.array([cell[a, b] for a, b in zip(P["task"], P["program"])]) + trial[P["trial"]] + effect * (P["quality"] - P["quality"].mean()) / P["quality"].std() * .7; real = trial_real = z + g.logistic(size=419)[P["trial"]] * .5 > 0; x, r = leave_out(P, real)
            if x.any() and (~x).any(): d = gap(x, ~real, P["task"]); w.append((d[1] > 0, d[2] < 0, d[0])); share.append(x.mean())
        w = np.array(w); print(f"made-up effect {effect}: accepts {np.mean(share) if share else 0:.0%} of passes; clear win {w[:, 0].mean() if len(w) else 0:.1%}, clear loss {w[:, 1].mean() if len(w) else 0:.1%}, average gap {w[:, 2].mean() if len(w) else 0:+.3f} ({len(w)} of {n} draws)")
HAND = [("credible", "min", 2), ("agree", "min", 2)]                                   # written by hand before any outcome was split: a believable video, and two of the four other world models agree
def test():
    """Everything reported for round 2b."""
    D = load(outcomes=True); p = D["passed"]; P = {k: v[p] for k, v in D.items()}; real = P["real"].astype(bool); wrong = ~real; r = {}; inside, rules = leave_out(P, real); g = gap(inside, wrong, P["task"]); one = lambda m: float(wrong[m].mean()) if m.any() else None
    r["passes"], r["wrong among all passes"], r["accepted"], r["wrong inside"], r["wrong outside"] = int(len(real)), one(np.ones(len(real), bool)), int(inside.sum()), one(inside), one(~inside); r["gap within tasks, low, high, tasks"] = g; r["state"] = "agrees" if g[1] > 0 else "disagrees" if g[2] < .05 else "too weak to say"; r["rules"] = {k: v for k, v in rules.items()}
    r["by task"] = {t: dict(accepted=int((inside & (P["task"] == t)).sum()), passes=int((P["task"] == t).sum()), inside=one(inside & (P["task"] == t)), outside=one(~inside & (P["task"] == t))) for t in np.unique(P["task"])}; r["by model"] = {m: dict(accepted=int((inside & (P["model"] == a)).sum()), inside=one(inside & (P["model"] == a)), outside=one(~inside & (P["model"] == a))) for a, m in enumerate(MODELS)}
    h = holds(HAND, P); r["rule by hand"] = dict(accepted=int(h.sum()), inside=one(h), outside=one(~h), gap=gap(h, wrong, P["task"]))
    trial = {(t, q): D["real"][(D["task"] == t) & (D["program"] == q) & (D["model"] == 0)].astype(float) for t in np.unique(D["task"]) for q in np.unique(D["program"])}; n = int(inside.sum()); rng = np.random.default_rng(0)
    other = np.array([np.concatenate([v for (a, b), v in trial.items() if b == q and a != t]).mean() for t, q in zip(P["task"], P["program"])]); five = {k: rng.choice(v, 5, replace=False).mean() for k, v in trial.items()}; few = np.array([five[t, q] for t, q in zip(P["task"], P["program"])])
    def same(s): s = s + 1e-6 * rng.random(len(s)); m = np.zeros(len(s), bool); m[np.argsort(-s)[:n]] = True; return m
    r["same number, other ways"] = {k: one(same(np.asarray(v, float))) for k, v in {"models that agree": P["agree"], "the program's real record on the other tasks": other, "5 real trials of the same program and task": few, "share of imagined runs that pass": P["share"]}.items()}
    return r, dict(inside=inside, wrong=wrong, **{k: P[k] for k in ("task", "program", "model", "trial", *FACTS)})
if __name__ == "__main__" and sys.argv[1] == "facts": D = load(); print("rule by hand accepts", int(holds(HAND, {k: v[D["passed"]] for k, v in D.items() if k in FACTS}).sum()), "passes"); print({k: np.unique(v[D["passed"]], return_counts=True) for k, v in D.items() if k in FACTS or k in ("model", "task")})
if __name__ == "__main__" and sys.argv[1] == "rehearse": rehearse()
if __name__ == "__main__" and sys.argv[1] == "test":
    from round import guard, OUT, plain
    c = guard(f"{OUT}/twintrial_raw.npz"); r, raw = test(); np.savez_compressed(f"{OUT}/twintrial_raw.npz", commit=c, **raw); json.dump(plain(r), open(f"{OUT}/twintrial.json", "w"), indent=1); print("saved")
