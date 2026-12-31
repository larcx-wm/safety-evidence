"""Puts everything together for one set of cases. The rule and the other ways are made from the held-back recordings and the new pairs. On a new set, all of them approve the same number of cases."""
import os, json, pickle, hashlib, numpy as np, sim as E
from facts import *; from trust import *; from rivals import *; from marks import *
RUN = os.environ["RUN"]; FEW = 5
def cases(n): return pickle.load(open(f"{RUN}/{n}.pkl", "rb"))
def sha(f): return hashlib.sha256(open(f"{RUN}/{f}", "rb").read()).hexdigest()
def parts(s): return [f"eye_s{s}.pt", *(f"roll_s{s}_{k}.pt" for k in range(3))]
def dreams(n, s, D):
    """The imagined runs of set n in world model s, stored after the first time, together with the checksums of the cases and the model that made them."""
    f = f"{RUN}/im_{n}_s{s}.npz"; made = json.dumps([sha(x) for x in (f"{n}.pkl", *parts(s))])
    if not os.path.exists(f) or str(np.load(f)["made"]) != made: from imagine import load_world, imagine; o, tr = imagine(load_world(s), D["first"], D["task"], D["pol"], seed=7); np.savez(f + ".part.npz", o=o, tr=tr, made=made); os.replace(f + ".part.npz", f)
    q = np.load(f); return q["o"], q["tr"]
def everything(D, s, n): o, tr = dreams(n, s, D); W, J = model_facts(o, tr, D["task"]), job_facts(D["task"]); return W, J, W["share"] > 6
def settings(D):
    """The program's own settings, as an engineer who may read the code would see them."""
    P = [E.for_job(p, t) for p, t in zip(D["pol"], D["task"])]; return np.array([[p[k] for k in ("speed", "tol", "gap", "gain", "stop", "lag", "size")] + [np.log(p["noise"]), *p["bias"], np.linalg.norm(p["bias"])] for p in P])
def join(a, b): return {k: np.concatenate([a[k], b[k]]) for k in a}
def some(f, m): return {k: v[m] for k, v in f.items()}
def record(who, y, seed=0):
    """Five real runs of the same program on other jobs. Pulled towards the average, as five runs are few."""
    g = np.random.default_rng(seed); r = np.zeros(len(who))
    for w in np.unique(who):
        i = np.flatnonzero(who == w)
        for c in i: r[c] = (y[g.choice(i[i != c], FEW, replace=False)].sum() + 2 * y.mean()) / (FEW + 2)
    return r
def new_record(who, y, P, mean, seed=0):
    """New programs: five real runs per program, once, and what the model said about the same five. Returns the plain record, and the record corrected by the model's rate on all its jobs (the idea of prediction-powered inference, half weight)."""
    g = np.random.default_rng(seed); plain, fixed = np.zeros(len(who)), np.zeros(len(who))
    for w in np.unique(who): i = np.flatnonzero(who == w); j = g.choice(i, FEW, replace=False); plain[i] = (y[j].sum() + 2 * mean) / (FEW + 2); fixed[i] = plain[i] + .5 * (P[i].mean() - P[j].mean())
    return plain, fixed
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
    """Everything that is made before the test, for world model s. old: runs by the old programs that the model never saw. new: the new real runs, one per case."""
    (Wo, Jo, Po), (Wn, Jn, Pn) = everything(old, s, on), everything(new, s, nn); Fo, Fn = {**Wo, **Jo}, {**Wn, **Jn}; yo, yn = old["real"][:, 0, 0] > .5, new["real"][:, 0, 0] > .5; f = choices(some(Fo, Po)); rule, log = write_rule(some(Fo, Po), smooth(some(Fo, Po), yo[Po], old["who"][Po]), some(Fn, Pn), yn[Pn], new["who"][Pn], f)
    F, J, P, y = join(Fo, Fn), join(Jo, Jn), np.r_[Po, Pn], np.r_[yo, yn]; X, L = recorded(); rec = np.r_[record(old["who"], yo), record(new["who"], yn)]; H = np.r_[settings(old), settings(new)]
    return dict(rule=rule, log=log, box=fit(table(some(F, P)), y[P]), box_all=fit(table(F), y), job=fit(np.r_[X, table(J)], np.r_[L, y]), job_5=fit(np.c_[table(J), rec], y), job_settings=fit(np.c_[table(J), H], y), box_5=fit(np.c_[table(F), rec], y), mean=float(y.mean()), wrong=float(1 - yn[Pn].mean()))
def judge(D, s, name, K):
    """All ways on a new set. wrong = the case's true share of failed real runs."""
    W, J, P = everything(D, s, name); F = {**W, **J}; who = D["who"]; p = D["real"][:, :, 0].mean(1); inside = P & holds(K["rule"], F) if K["rule"] else np.zeros(len(P), bool); plain, fixed = new_record(who, D["real"][:, 0, 0] > .5, P, K["mean"]); every = np.ones(len(P), bool); T, X = table(J), table(F)
    S = dict(trust_all=(np.zeros(len(P)), P), agree=(W["share"], P), closest=(-W["miss"], P), few_plain=(plain, P), few_fixed=(fixed, P), few_agree=(plain + W["share"] / 12, P), job=(K["job"](T), every), job_5=(K["job_5"](np.c_[T, plain]), every), job_settings=(K["job_settings"](np.c_[T, settings(D)]), every), box=(K["box"](X), P), box_all=(K["box_all"](X), every), box_5=(K["box_5"](np.c_[X, plain]), every), truth=(p, every))
    if "eng" in D: S["simulator"] = (np.asarray(D["eng"], float).mean(1), every)
    return dict(P=P, inside=inside, wrong=1 - p, who=who, scores=S, F=F, n=int(inside.sum()))
def report(R, n=None, keep=None):
    """keep: only these cases count (used once, for programs that do well in the model)."""
    k = np.ones(len(R["P"]), bool) if keep is None else keep; P, I, w, who = R["P"] & k, R["inside"] & k, R["wrong"], R["who"]; n = n or int(I.sum()); r = dict(cases=int(k.sum()), passes=int(P.sum()), inside=int(I.sum()), approved_by_each=n, real_pass=float(1 - w[k].mean()), verdict_right=float(np.where(R["P"], 1 - w, w)[k].mean()), wrong_pass=share(w, P, who), wrong_inside=share(w, I, who) if I.any() else None, gap=differ(w, P & ~I, I, who) if I.any() else None, fail_wrong=float((1 - w)[k & ~P].mean()))
    r["others"] = {}
    for a, (s, pool) in R["scores"].items(): m = top(s, pool & k, n); r["others"][a] = dict(wrong=share(w, m, who)[0], more=differ(w, m, I, who) if I.any() else None)
    if I.any(): u = [w[I & (who == q)].mean() for q in np.unique(who) if (I & (who == q)).sum() >= 5]; r["programs with 5 or more accepted passes"] = dict(number=len(u), more_than_10_percent_wrong=float(np.mean(np.array(u) > .1)) if u else None, more_than_20_percent_wrong=float(np.mean(np.array(u) > .2)) if u else None, worst=float(max(u)) if u else None)
    return r
