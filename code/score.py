"""Puts everything together for one set of cases. The rule and the other methods are made from the writing pairs, then all approve the same number of new cases."""
import os, sys, json, pickle, numpy as np, sim as E
from facts import *; from trust import *; from rivals import *; from marks import *
RUN = os.environ["RUN"]; FEW = 5
def cases(n): return pickle.load(open(f"{RUN}/{n}.pkl", "rb"))
def dreams(n, s, D):
    """The imagined runs of set n in world model s, stored after the first time."""
    f = f"{RUN}/im_{n}_s{s}.npz"
    if not os.path.exists(f): from imagine import load_world, imagine; o, tr = imagine(load_world(s), D["first"], D["task"], D["pol"], seed=7); np.savez(f, o=o, tr=tr)
    q = np.load(f); return q["o"], q["tr"]
def everything(D, s, n): o, tr = dreams(n, s, D); W, J = model_facts(o, tr, D["task"]), job_facts(D["task"]); return W, J, W["share"] > 6
def record(who, y, seed=0, given=None):
    """Five real runs of the program on other jobs, drawn from its own cases. Pulled towards the average, as five runs are few. given: outcomes to draw them from (a second real run)."""
    g = np.random.default_rng(seed); r, k = np.zeros(len(who)), []
    for w in np.unique(who):
        i = np.flatnonzero(who == w)
        for c in i: j = g.choice(i[i != c], FEW, replace=False); r[c] = (y[j].sum() + 2 * y.mean()) / (FEW + 2)
    return r
def one_record(who, y, P, f, mean, seed=0):
    """New programs: five real runs per program, once, and what the model said about the same five. Returns its corrected pass rate (the model's rate on all jobs + how far the five were off) and its plain record."""
    g = np.random.default_rng(seed); plain, fixed = np.zeros(len(who)), np.zeros(len(who))
    for w in np.unique(who): i = np.flatnonzero(who == w); j = g.choice(i, FEW, replace=False); plain[i] = (y[j].sum() + 2 * mean) / (FEW + 2); fixed[i] = plain[i] + .5 * (P[i].mean() - P[j].mean())
    return plain, fixed
def join(a, b): return {k: np.concatenate([a[k], b[k]]) for k in a}
def some(f, m): return {k: v[m] for k, v in f.items()}
def smooth(F, y, who):
    """How likely each pass is to be wrong, from a fitted score that never saw a run of the same program. Less noisy than single outcomes."""
    from sklearn.model_selection import GroupKFold
    q, X = np.zeros(len(y)), table(F)
    for a, b in GroupKFold(5).split(X, y, who): q[b] = 1 - fit(X[a], y[a])(X[b])
    return q
def recorded():
    """The recordings the world model was trained on, as jobs with an outcome."""
    Z = np.load(f"{RUN}/train.npz"); return table(job_facts([dict(obj=dict(kind=int(t[0]), size=t[1:4]), wall=t[4:9] if t[6] > 0 else None, goal=t[9:11], start=q[:2], hand=q[4:6], T=int(t[11])) for t, q in zip(Z["task"], Z["pose"][Z["off"][:-1]])])), Z["ok"]
def learn(old, new, s, on="old", nn="write"):
    """Everything that is made before the test, for world model s. old: held-back recordings. new: the new real runs, one per case."""
    (Wo, Jo, Po), (Wn, Jn, Pn) = everything(old, s, on), everything(new, s, nn); Fo, Fn = {**Wo, **Jo}, {**Wn, **Jn}; yo, yn = old["real"][:, 0, 0] > .5, new["real"][:, 0, 0] > .5; f = choices(some(Fo, Po)); rule, log = write_rule(some(Fo, Po), smooth(some(Fo, Po), yo[Po], old["who"][Po]), some(Fn, Pn), yn[Pn], new["who"][Pn], f)
    F, J, P, y = join(Fo, Fn), join(Jo, Jn), np.r_[Po, Pn], np.r_[yo, yn]; X, L = recorded(); rec = np.r_[record(old["who"], yo), record(new["who"], yn)]
    return dict(rule=rule, log=log, box=fit(table(some(F, P)), y[P]), box_all=fit(table(F), y), job=fit(np.r_[X, table(J)], np.r_[L, y]), job_rec=fit(np.c_[table(J), rec], y), box_rec=fit(np.c_[table(F), rec], y), mean=float(y.mean()), wrong=float(1 - yn[Pn].mean()))
def judge(D, s, name, K):
    """All methods on a new set. wrong = the case's true share of failed real runs."""
    W, J, P = everything(D, s, name); F = {**W, **J}; who = D["who"]; p = D["real"][:, :, 0].mean(1); w = 1 - p; inside = P & holds(K["rule"], F) if K["rule"] else np.zeros(len(P), bool); n = int(inside.sum()); one = D["real"][:, 0, 0] > .5; plain, fixed = one_record(who, one, P, F, K["mean"]); every = np.ones(len(P), bool)
    S = dict(trust_all=(np.zeros(len(P)), P), all_12=(W["share"].astype(float), P), few_plain=(plain, P), few_fixed=(fixed, P), no_model=(K["job"](table(J)), every), no_model_5=(K["job_rec"](np.c_[table(J), plain]), every), box=(K["box"](table(F)), P), box_all=(K["box_all"](table(F)), every), box_5=(K["box_rec"](np.c_[table(F), plain]), every), truth=(p, every))
    if "eng" in D: S["simulator"] = (D["eng"].mean(1) , every)
    return dict(P=P, inside=inside, wrong=w, who=who, scores=S, F=F, n=n)
def report(R, n=None):
    P, I, w, who = R["P"], R["inside"], R["wrong"], R["who"]; n = n or R["n"]; r = dict(cases=len(P), passes=int(P.sum()), inside=int(I.sum()), wrong_pass=share(w, P, who), wrong_inside=share(w, I, who, (.025, .95)) if I.any() else None, gap=differ(w, P & ~I, I, who) if I.any() else None, fail_wrong=float((1 - w)[~P].mean())); r["others"] = {k: dict(wrong=float(w[top(s, pool, n)].mean()), more=differ(w, top(s, pool, n), I, who) if I.any() else None) for k, (s, pool) in R["scores"].items()}; return r
