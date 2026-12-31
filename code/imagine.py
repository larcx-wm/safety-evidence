"""Runs a robot program inside the world model: it acts on what the read-out says, the networks answer with the next code. Every case is run by 3 networks x D draws of the program's own noise."""
import os, numpy as np, torch, sim as E
from world import Eye, World, P_, A_, RUN, DZ
torch.set_grad_enabled(False)
def load_world(seed):
    e = Eye(); e.load_state_dict(torch.load(f"{RUN}/eye_s{seed}.pt")); w = World(); q = [torch.load(f"{RUN}/roll_s{seed}_{k}.pt") for k in range(3)]
    for k in range(3): w.f[k].load_state_dict(q[k]["f"]); w.r[k].load_state_dict(q[k]["r"])
    return e.eval(), w.eval(), q[0]["m"], q[0]["s"]
def stack(pols): return {k: np.stack([np.asarray(p[k], float) for p in pols]) for k in pols[0]}
def imagine(W, first, tasks, pols, D=4, seed=0, B=4096):
    """first: the first picture of every case. Returns for every case, network and draw: where the object ends, its height, does it stand, and signs of trouble on the way."""
    e, w, m, s = W; N = len(tasks); g = np.random.default_rng(seed); z0 = torch.cat([e(torch.from_numpy(first[i:i + 512])) for i in range(0, N, 512)]); z0 = (z0 - m) / s; T = np.array([t["T"] for t in tasks]); goal = np.stack([t["goal"] for t in tasks]); rad = np.array([E.reach(t["obj"]) for t in tasks]); hand = np.stack([t["hand"] for t in tasks]); pol = stack([E.for_job(p, t) for p, t in zip(pols, tasks)]); out = np.zeros((N, 3, D, 6), np.float32); track = np.zeros((N, 3, D, 61, 4), np.float32)
    for k in range(3):
        for i in range(0, N, B // D):
            ix = np.repeat(np.arange(i, min(N, i + B // D)), D); n = len(ix); c = {a: b[ix] for a, b in pol.items()}; z = z0[ix]; p = torch.tensor(hand[ix] / P_).float(); h = w.f[k].start(n); hist = []; far = np.zeros(n); end = None
            for t in range(T[ix].max() + 1):
                o = w.r[k](z); q = o.numpy(); obj = q[:, :2] * P_; hist.append(obj); far = np.where(t <= T[ix], np.maximum(far, (z ** 2).mean(1).numpy()), far); now = np.concatenate([obj, q[:, 2:4], p.numpy() * P_], 1); end = now if end is None else np.where((t <= T[ix])[:, None], now, end); track.reshape(N * 3, D, 61, 4)[ix * 3 + k, np.tile(np.arange(D), n // D), t] = np.concatenate([obj, now[:, 4:6]], 1)
                if t == T[ix].max(): break
                lag = np.maximum(0, t - c["lag"].astype(int)); seen = np.stack(hist)[lag, np.arange(n)] + g.normal(size=(n, 2)) * c["noise"][:, None]; a = E.act(c, seen, now[:, 4:6], goal[ix], rad[ix]); z, p, h = w.f[k](z, p, torch.tensor((a + g.normal(size=(n, 2)) * .0015) / A_).float(), h, o)
            out[ix, k, np.tile(np.arange(D), n // D)] = np.concatenate([end[:, :4], far[:, None], np.linalg.norm(end[:, :2] - goal[ix], axis=1)[:, None]], 1)
    return out, track
def passed(out): return (out[..., 5] < E.GOAL) & (out[..., 2] > -.02) & (out[..., 3] > .8)
