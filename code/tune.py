"""tune.py <world model> <programs> <seed>    programs tuned inside one world model. The jobs used for tuning are drawn with other seeds than any test job.
Programs tuned inside the world model: the maker tries many settings and keeps those that pass most often there. This is what makers really do, and it can also find and use the model's mistakes.
Tuned are the six settings of the controller and where it thinks each kind of object is. The delay and the shaky camera stay: they belong to the robot."""
import numpy as np, sim as E
from imagine import imagine
KNOBS = dict(speed=(.008, .045), tol=(.001, .035), gap=(.001, .03), gain=(-.2, 2.), stop=(.002, .034), size=(.6, 1.6))
def knobs(p): return np.r_[[p[k] for k in KNOBS], p["bias"], p["blind"].ravel()]
def program(v, p): return dict(p, **{k: float(np.clip(x, *KNOBS[k])) for k, x in zip(KNOBS, v)}, bias=np.clip(v[6:8], -.03, .03), blind=np.clip(v[8:22], -.03, .03).reshape(7, 2))
def tune(W, start, jobs, first, seed, rounds=10, tries=48, keep=8):
    g = np.random.default_rng(seed); m = knobs(start); s = np.r_[[(b - a) / 5 for a, b in KNOBS.values()], np.full(16, .008)]; log = []; n = len(jobs); ball = np.array([t["obj"]["kind"] == 4 for t in jobs * tries])
    for r in range(rounds):
        V = m + s * g.normal(size=(tries, len(m))); V[0] = m; o, _ = imagine(W, np.concatenate([first] * tries), jobs * tries, [p for v in V for p in [program(v, start)] * n], D=1, seed=seed * 100 + r); a = E.passes(o[..., 5], o[..., 2], o[..., 3], ball[:, None, None]).mean((1, 2)).reshape(tries, n).mean(1); q = a - .5 * np.minimum(o[..., 5], .2).mean((1, 2)).reshape(tries, n).mean(1)
        b = np.argsort(-q)[:keep]; m, s = V[b].mean(0), V[b].std(0) * 1.15 + 1e-4; log.append((float(a[0]), float(a[b].mean())))
    return program(m, start), log
if __name__ == "__main__":
    import os, sys, pickle, mujoco; from imagine import load_world
    mujoco.set_mju_user_warning(lambda m: None); s, n, seed = map(int, sys.argv[1:4]); W = load_world(s); P = []
    for i in range(n):
        r = np.random.default_rng([seed, s, i]); p = E.new_policy(r); jobs = [E.new_task(r) for _ in range(40)]; first = np.stack([E.run(dict(t, T=0), p, E.hidden(r), draw=True)[4][0] for t in jobs]); q, log = tune(W, p, jobs, first, 1000 * s + i); P.append(q); print(i, "passes in the model, start and end:", round(log[0][0], 2), round(log[-1][1], 2), flush=True)
    pickle.dump(P, open(f"{os.environ['RUN']}/tuned_s{s}_programs.pkl", "wb"))
