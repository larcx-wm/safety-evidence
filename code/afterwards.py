"""Numbers thought of after the results were known. None of them is a mark, and none changed one.
afterwards.py pack     needs RUN and TWINTRIAL: keeps what is needed from the big files, before they are deleted
afterwards.py ranges   needs RUN: are the sizes and the programs' settings inside the recorded range?
afterwards.py          works everything out from the files in results/ and writes results/afterwards.json"""
import os, sys, json, numpy as np
from marks import boot, sums, share, differ, top, ALPHA, KEPT
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; S3 = "123"; SETS = ("test", "outside", "tuned", "broken", "alike"); KIND = ("box", "disc", "bar", "T-shape", "ball", "can", "chain")
def pack():
    """The confirming pairs, the fault of each broken program, ten other random draws of the imagined runs, and the shuffles of round 2b."""
    import score as S, sim as E, twintrial as T; from round import back; from imagine import load_world, imagine
    lock = json.load(open(f"{HERE}/rules.json")); W = S.cases("write"); z = {}
    for s in S3: a, j, p = S.everything(W, int(s), "write"); f = {**a, **j}; z |= {f"{s}|wrong": 1 - W["real"][:, 0, 0], f"{s}|who": W["who"], f"{s}|passed": p, f"{s}|inside": p & S.holds(back(lock[s]["rule"]), f), **{f"{s}|fact|{k}": np.float32(f[k]) for k in ("share", "miss", "kind", "wall")}}
    np.savez_compressed(f"{OUT}/confirming_pairs.npz", **z)
    B = S.cases("broken"); rows = []
    for w in np.unique(B["who"]):
        p = B["pol"][int(np.flatnonzero(B["who"] == w)[0])]; rows.append((int(w), "long delay" if p["lag"] > 5 else "steers the wrong way" if p["gain"] < 0 else "object thought too small" if p["size"] < .8 else "object thought too big" if p["size"] > 1.3 else "very shaky" if p["noise"] >= .02 else "camera off"))
    open(f"{OUT}/broken_faults.csv", "w").write("program,fault\n" + "".join(f"{a},{b}\n" for a, b in rows))
    P, d = {}, T.load(outcomes=True); q = d["passed"]; P = {k: v[q] for k, v in d.items()}; y = np.zeros(419, bool); y[d["trial"]] = d["real"]; cell = np.zeros(419, dtype="U20"); cell[d["trial"]] = [f"{a} {b}" for a, b in zip(d["task"], d["program"])]; rng, g = np.random.default_rng(1), []
    for _ in range(2000):
        v = y.copy()
        for c in np.unique(cell): i = np.flatnonzero(cell == c); v[i] = v[rng.permutation(i)]
        v = v[P["trial"]]; x, _r = T.leave_out(P, v); g.append(T.gap(x, ~v, P["task"], P["trial"])[0])
    best = P["program"] == "pi05"; g = np.nan_to_num(g); real = P["real"].astype(bool); one = {"accepted": int(best.sum()), "wrong inside": float(1 - real[best].mean()), "wrong outside": float(1 - real[~best].mean()), "gap": T.gap(best, ~real, P["task"], P["trial"])}
    json.dump({"average gap of 2,000 shuffles within task and program": float(g.mean()), "share of them at least as large as the real one": float((g >= .16373).mean()), "trusting only the program with the best real record on the other tasks": one}, open(f"{OUT}/round2b_afterwards.json", "w"), indent=1)
    r = {}
    for n in ("test", "outside", "tuned"):
        for seed in range(8, 18):
            for s in S3:
                D = S.cases(f"tuned_s{s}" if n == "tuned" else n); o, tr = imagine(load_world(int(s)), D["first"], D["task"], D["pol"], seed=seed); f = {**S.model_facts(o, tr, D["task"]), **S.job_facts(D["task"])}; i = (f["share"] > 6) & S.holds(back(lock[s]["rule"]), f); r.setdefault(n, {}).setdefault(str(seed), {})[s] = [int(i.sum()), *share(1 - D["real"][:, :, 0].mean(1), i, D["who"])]
            print(n, seed, r[n][str(seed)], flush=True); json.dump(r, open(f"{OUT}/other_draws.json", "w"), indent=1)
def ranges():
    """A plain check that needs no real run: is anything outside what was recorded or confirmed?"""
    import score as S
    Z = np.load(f"{S.RUN}/train.npz")["task"]; old, new = S.cases("old"), S.cases("write"); size = lambda D: np.array([[t["obj"]["kind"], *t["obj"]["size"]] for t in D["task"]]); keys = ("speed", "tol", "gap", "gain", "stop", "lag", "size", "noise")
    prog = lambda D: np.array([[p[k] for k in keys] + [np.abs(p["bias"]).max(), np.linalg.norm(p["blind"], axis=1).max()] for p in (D["pol"][int(np.flatnonzero(D["who"] == w)[0])] for w in np.unique(D["who"]))], float)
    a = np.r_[size(old), size(new), Z[:, :4]]; lo, hi = (np.array([f(a[a[:, 0] == k, 1:], axis=0) for k in range(7)]) for f in (np.min, np.max)); l, h = prog(old).min(0), prog(old).max(0); r = {}
    for n in ("test", "outside", "broken", "alike", "tuned_s1", "tuned_s2", "tuned_s3"): D = S.cases(n); z = size(D); k = z[:, 0].astype(int); q = prog(D); r[n] = {"jobs with a size beyond the recorded range": float(((z[:, 1:] < lo[k] - 1e-9) | (z[:, 1:] > hi[k] + 1e-9)).any(1).mean()), "programs": len(q), "programs with all settings inside the range of the 100 old programs": int(((q >= l) & (q <= h)).all(1).sum())}
    json.dump(r, open(f"{OUT}/range_check.json", "w"), indent=1); print(json.dumps(r, indent=1))
def get(n, s): z = np.load(f"{OUT}/{n}.npz"); g = lambda k: {a.split("|")[2]: z[a] for a in z.files if a.startswith(f"{s}|{k}|")}; return z[f"{s}|wrong"].astype(float), z[f"{s}|who"], z[f"{s}|passed"], z[f"{s}|inside"], g("fact"), g("score")
def main():
    R = {"what is this": "Thought of after the results were known. Shares of approved cases that really fail, 95% intervals from resampling programs. Not marks."}; kept = lambda v: bool(v[0] <= ALPHA and v[2] <= KEPT)
    for n in SETS:
        q = R[n] = {}
        for s in S3:
            w, who, P, I, F, S = get(f"{n}_raw", s); N = int(I.sum()); r = q[s] = {}; k = F["kind"].astype(int); near = F["miss"] <= 20; noball, nowall = ~np.isin(k, (3, 4) if s == "3" else (4,)), F["wall"] == 0; job = noball & nowall; every = np.ones(len(P), bool); see = lambda m: dict(cases=int(m.sum()), of_the_passes=float((m & P).sum() / P.sum()), wrong=share(w, m, who), kept=kept(share(w, m, who))) if m.any() else None
            assert ((P & near & job) == I).all()
            r["what each condition adds"] = {a: see(m) for a, m in {"every pass": P, "ends within 20 mm": P & near, "no ball": P & noball, "no wall": P & nowall, "no ball, no wall": P & job, "within 20 mm, no ball": P & near & noball, "within 20 mm, no wall": P & near & nowall, "the rule": I, "all 12 pass": P & (F["share"] == 12), "all 12 pass, no ball, no wall": P & (F["share"] == 12) & job, "no ball, no wall, without the world model": job}.items()}
            beside = lambda sc, pool: (lambda m: dict(wrong=share(w, m, who)[0], more_than_the_rule=differ(w, m, I, who)))(top(sc, pool, N))
            r["rivals that may also leave out balls and walls"] = {a: beside(S[a], P & job) for a in ("closest", "agree", "few_plain", "few_fixed", "few_agree")}; r["rivals that may also use the model's pass"] = {a: beside(S[a], P) for a in ("job", "job_5", "job_settings")}
            r["by kind of object"] = {KIND[a]: see(I & (k == a)) for a in range(7) if (I & (k == a)).any()}; r["by distance"] = {a: see(I & (F["miss"] > lo) & (F["miss"] <= hi)) for a, lo, hi in (("0 to 12 mm", -1, 12), ("12 to 16 mm", 12, 16), ("16 to 20 mm", 16, 20))}; r["by imagined passes"] = {a: see(I & np.isin(F["share"], b)) for a, b in (("7 to 10 of 12", (7, 8, 9, 10)), ("11", (11,)), ("all 12", (12,)))}
            e = np.round(12 * S["simulator"]); r["the black box, share wrong with its own interval"] = (lambda v: dict(wrong=v, kept=kept(v)))(share(w, top(S["box"], P, N), who)); r["the ordinary simulator as a rule"] = {"more than half of its runs pass": see(e > 6), "all 12 of its runs pass": see(e == 12), "at least 10 pass": see(e >= 10)}; rate = np.array([P[who == a].mean() for a in who])
            if n == "test": r["programs that do well in the model"] = {f"pass at least {int(100 * t)}%": (lambda g, m: dict(programs=len(np.unique(who[g])), rule=share(w, I & g, who), job_alone=share(w, m, who)[0], more_than_the_rule=differ(w, m, I & g, who)))(rate >= t, top(S["job"], rate >= t, int((I & (rate >= t)).sum()))) for t in (.4, .7, .8)}
            g = np.random.default_rng(0); u = [np.flatnonzero(I & (who == a)) for a in np.unique(who[I])]; u = [i for i in u if len(i) >= 5]; idx = np.flatnonzero(I); luck = []
            for _ in range(300): v = w.copy(); v[idx] = w[g.permutation(idx)]; luck.append(np.mean([v[i].mean() > ALPHA + 1e-6 for i in u]))
            r["single programs"] = {"programs with 5 or more accepted passes": len(u), "middle number of accepted passes": float(np.median([len(i) for i in u])), "more than 10% wrong": float(np.mean([w[i].mean() > ALPHA + 1e-6 for i in u])), "the same if the mistakes are dealt out at random": float(np.mean(luck))}
            if n == "broken": f = np.array([l.strip().split(",")[1] for l in open(f"{OUT}/broken_faults.csv")][1:])[who]; r["by fault"] = {a: dict(programs=len(np.unique(who[f == a])), accepted=int((I & (f == a)).sum()), wrong=float(w[I & (f == a)].mean()) if (I & (f == a)).any() else None, share_of_all_wrong=float(w[I & (f == a)].sum() / w[I].sum())) for a in np.unique(f)}
    q = R["the confirming pairs, known before the lock"] = {}
    for s in S3: w, who, P, I, F, _ = get("confirming_pairs", s); k = F["kind"].astype(int); q[s] = {"all accepted": share(w, I, who), **{KIND[a]: share(w, I & (k == a), who) for a in range(7) if (I & (k == a)).any()}, "16 to 20 mm": share(w, I & (F["miss"] > 16), who)}
    D = json.load(open(f"{OUT}/other_draws.json")); q = R["ten other random draws of the imagined runs"] = {}
    for n in D: v = [D[n][a] for a in D[n]]; q[n] = dict(draws=len(v), lowest=min(x[s][1] for x in v for s in S3), highest=max(x[s][1] for x in v for s in S3), promise_kept_by_all_three=sum(all(kept(x[s][1:]) for s in S3) for x in v), clearly_broken=sum(sum(x[s][2] > ALPHA for s in S3) >= 2 for x in v))
    q = R["the three world models together"] = {}
    for n in ("test", "outside", "broken", "alike"): z = [get(f"{n}_raw", s) for s in S3]; q[n] = share(np.concatenate([a[0] for a in z]), np.concatenate([a[3] for a in z]), np.concatenate([a[1] for a in z]))                     # the same programs in all three, so a program is drawn with all its cases
    from scipy.stats import rankdata
    def auc(a, b): r = rankdata(np.r_[a, b]); return float((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)))
    q = R["does the model warn? chance that an accepted case of a harder set looks worse than one from round 1 (0.5 is a coin toss)"] = {}
    for n in ("outside", "tuned", "broken"): q[n] = {f: {s: (lambda a, b: auc(a[4][f][a[3]], b[4][f][b[3]]))(get(f"{n}_raw", s), get("test_raw", s)) for s in S3} for f in ("unusual", "apart", "spread")}
    json.dump(R, open(f"{OUT}/afterwards.json", "w"), indent=1, default=float)
if __name__ == "__main__": pack() if sys.argv[1:] == ["pack"] else ranges() if sys.argv[1:] == ["ranges"] else main()
