"""world.py eye <seed>      stage 1: a small JEPA. An encoder turns each picture into 96 numbers. It learns by predicting its own later codes from the code now and the hand's moves, and by reading off what the recordings also tell: where the object is, how big it is, where the wall is.
world.py roll <seed> <k>    stage 2: network k that rolls a run forward, trained on the stored codes, first over 14 steps and then over whole runs, plus a read-out (code -> where the object is, its height, does it stand)."""
import os, sys, time, copy, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
RUN = os.environ["RUN"]; DZ, DP, H = 96, 2, 256; torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 1)))
class Eye(nn.Module):
    def __init__(s, c=(24, 48, 64, 64)):
        super().__init__(); L, i = [], 5
        for o in c: L += [nn.Conv2d(i, o, 4, 2, 1), nn.GroupNorm(8, o), nn.SiLU()]; i = o
        s.c = nn.Sequential(*L); s.o = nn.Sequential(nn.Flatten(), nn.Linear(i * 16, 256), nn.SiLU(), nn.Linear(256, DZ)); g = torch.linspace(-1, 1, 64); s.register_buffer("xy", torch.stack(torch.meshgrid(g, g, indexing="ij"))[None])
    def forward(s, x): 
        x = x.permute(0, 3, 1, 2).float() / 127.5 - 1
        with torch.autocast("cpu", torch.bfloat16): y = s.c(torch.cat([x, s.xy.expand(len(x), -1, -1, -1)], 1))
        return s.o(y.float())
class Roll(nn.Module):
    """Code and hand position now + move -> code and hand position next. h carries what was seen so far (how the object slides)."""
    def __init__(s): super().__init__(); s.i = nn.Sequential(nn.Linear(DZ + DP + 2 + 6, H), nn.LayerNorm(H), nn.SiLU()); s.g = nn.GRUCell(H, H); s.o = nn.Sequential(nn.Linear(2 * H, H), nn.SiLU(), nn.Linear(H, H), nn.SiLU(), nn.Linear(H, DZ + DP)); nn.init.zeros_(s.o[-1].weight); nn.init.zeros_(s.o[-1].bias)
    def start(s, n): return torch.zeros(n, H)
    def forward(s, z, p, a, h, o=None): i = s.i(torch.cat([z, p, a, torch.zeros(len(z), 6) if o is None else torch.cat([(o[:, :2] - p) * 4, ((o[:, :2] - p) * 12).clamp(-3, 3), o[:, 2:4]], -1)], -1)); h = s.g(i, h); d = s.o(torch.cat([i, h], -1)); return z + d[:, :DZ], p + d[:, DZ:], h
A_, P_ = .03, .15                                                      # units of moves and hand positions
def adam(ps, lr, n): o = torch.optim.AdamW(ps, lr, weight_decay=1e-4); return o, torch.optim.lr_scheduler.LambdaLR(o, lambda i: min(1, (i + 1) / 200) * (.5 + .5 * np.cos(np.pi * min(1, i / n))))
def load(n): D = np.load(f"{RUN}/{n}.npz"); return D, np.load(f"{RUN}/{n}_img.npy", mmap_mode="r")
def codes(e, I):
    with torch.no_grad(): return torch.cat([e(torch.from_numpy(np.array(I[i:i + 512]))) for i in range(0, len(I), 512)])
def eye(seed, n=int(os.environ.get("N1", 3000)), B=48, K=10):
    torch.manual_seed(seed); np.random.seed(seed); D, I = load("train"); off = D["off"]; L = np.diff(off); e, f, w = Eye(), Roll(), nn.Linear(DZ, 17); t = copy.deepcopy(e); o, sch = adam([*e.parameters(), *f.parameters(), *w.parameters()], 1.5e-3, n); Y, kind = labels(D); T0 = time.time(); pose, act = torch.tensor(D["pose"][:, 4:6] / P_), torch.tensor(D["act"] / A_)
    for it in range(n):
        r = np.random.randint(len(L), size=B); s = off[r] + (np.random.rand(B) * (L[r] - K)).astype(int); ix = s[:, None] + np.arange(K + 1); x = torch.from_numpy(I[np.sort(ix.ravel())].reshape(-1, 64, 64, 3)); inv = np.argsort(np.argsort(ix.ravel(), kind="stable"), kind="stable"); x = x[inv]
        x = (x.float() * (1 + .1 * (torch.rand(B, 1, 1, 1).repeat_interleave(K + 1, 0) - .5))).clamp(0, 255)
        z = e(x).view(B, K + 1, DZ)
        with torch.no_grad(): zt = t(x).view(B, K + 1, DZ)
        p, a = pose[ix], act[ix]; h = f.start(B); q, qp = z[:, 0], p[:, 0]; l = 0
        for k in range(K):
            if k == 1 or (k < 4 and np.random.rand() < .5): q, qp = z[:, k], p[:, k]
            q, qp, h = f(q, qp, a[:, k], h); l = l + F.smooth_l1_loss(q, zt[:, k + 1]) + F.smooth_l1_loss(qp, p[:, k + 1])
        zz = z.reshape(-1, DZ); u = w(zz); y = Y[ix.ravel()]; on = (y[:, 2] > -.5).float()[:, None]; lab = 5 * (F.smooth_l1_loss(u[:, :2], y[:, :2], reduction="none", beta=.05) * on).mean() + F.mse_loss(u[:, 2:10], y[:, 2:]) + .3 * F.cross_entropy(u[:, 10:], kind[ix.ravel()]); zz = zz - zz.mean(0); v = F.relu(1 - (zz.var(0) + 1e-4).sqrt()).mean(); c = (zz.T @ zz / (len(zz) - 1)); c = (c - torch.diag(torch.diag(c))).pow(2).sum() / DZ; loss = l / K + 1. * v + .04 * c + lab
        o.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_([*e.parameters(), *f.parameters()], 1.); o.step(); sch.step(); m = .99 + .009 * it / n
        with torch.no_grad():
            for old, new in zip(t.parameters(), e.parameters()): old.lerp_(new, 1 - m)
        if it % 250 == 0 or it == n - 1: print(it, f"pred {l.item() / K:.4f} var {v.item():.3f} cov {c.item():.3f} labels {lab.item():.3f} {time.time() - T0:.0f}s", flush=True)
    torch.save(t.state_dict(), f"{RUN}/eye_s{seed}.pt"); probe(seed, t)
def target(D):
    """What the read-out must say: where the object is, its height, does it stand. A ball always counts as standing: when it rolls, nobody can see how it is turned."""
    p = D["pose"]; ball = np.repeat(D["task"][:, 0] == 4, np.diff(D["off"]))[:, None]; return np.concatenate([p[:, :2] / P_, np.clip(p[:, 2:3], -.05, .1) / .05, np.where(ball, 1, p[:, 3:4])], 1).astype(np.float32)
def labels(D):
    """What the recordings also tell: where the object is, its height, does it stand, its size, the wall (there or not, place, half length), its kind."""
    t = np.repeat(D["task"], np.diff(D["off"]), 0); there = (t[:, 7:8] > 0).astype(np.float32); return torch.tensor(np.concatenate([target(D), t[:, 1:3] / .03, there, t[:, 4:6] / P_ * there, t[:, 7:8] / .05], 1)).float(), torch.tensor(t[:, 0]).long()
def probe(seed, e):
    from sklearn.linear_model import Ridge
    D, I = load("train"); s = np.sort(np.random.default_rng(0).permutation(len(I))[:12000]); Z = codes(e, I[s]).numpy(); V, J = load("val"); s2 = np.arange(0, len(J), 3); Q = codes(e, J[s2]).numpy(); y, q = target(D)[s], target(V)[s2]; on = np.abs(q[:, :2]).max(1) < .26 / P_
    r = Ridge(1.).fit(Z, y); d = np.linalg.norm(r.predict(Q)[:, :2] - q[:, :2], axis=1)[on] * P_ * 1000; print("straight-line read-out: object is off by", np.round(np.quantile(d, [.5, .9]), 1), "mm (median, 90%)", flush=True)
def cache(seed):
    e = Eye(); e.load_state_dict(torch.load(f"{RUN}/eye_s{seed}.pt")); e.eval()
    for n in ("train", "val"):
        if not os.path.exists(f"{RUN}/z_{n}_s{seed}.npy"): np.save(f"{RUN}/z_{n}_s{seed}.npy", codes(e, load(n)[1]).numpy())
class World(nn.Module):
    """Three networks that roll a run forward, each with its own read-out."""
    def __init__(s, n=3): super().__init__(); s.f = nn.ModuleList([Roll() for _ in range(n)]); s.r = nn.ModuleList([nn.Sequential(nn.Linear(DZ, 128), nn.SiLU(), nn.Linear(128, 4)) for _ in range(n)])
def roll(seed, k, n=int(os.environ.get("N2", 2500)), B=128):
    torch.manual_seed(100 * seed + k); np.random.seed(100 * seed + k); D = np.load(f"{RUN}/train.npz"); Z = np.load(f"{RUN}/z_train_s{seed}.npy"); m, s = Z.mean(0), Z.std(0) + 1e-3; Z = torch.tensor((Z - m) / s); off, L = D["off"], np.diff(D["off"]); pose, act, Y = torch.tensor(D["pose"][:, 4:6] / P_), torch.tensor(D["act"] / A_), torch.tensor(target(D)); f, r = Roll(), nn.Sequential(nn.Linear(DZ, 128), nn.SiLU(), nn.Linear(128, 4)); o, sch = adam([*f.parameters(), *r.parameters()], 2e-3, n); T0 = time.time(); order = np.argsort(L)
    for it in range(n):
        j = np.random.randint(len(L) - B + 1) if np.random.rand() < .7 else None; i = order[j:j + B] if j is not None else np.random.randint(len(L), size=B); short = it < n * .6; T = 14 if short else int(L[i].min()) - 1; ix = (off[i] + (np.where(np.random.rand(B) < .3, 0, np.random.rand(B) * (L[i] - T)).astype(int) if short else 0))[:, None] + np.arange(T + 1); z, p, a, y = Z[ix], pose[ix], act[ix], Y[ix]; h = f.start(B); q, qp = z[:, 0], p[:, 0]; l = lp = 0; on = (y[..., 2:3] > -.5).float()
        def off_by(u, v, w): return 10 * (F.smooth_l1_loss(u[:, :2], v[:, :2], reduction="none", beta=.05) * w).mean() + F.mse_loss(u[:, 2:], v[:, 2:])
        for t in range(T):
            q, qp, h = f(q, qp, a[:, t], h, r(q)); l = l + F.smooth_l1_loss(q, z[:, t + 1]) + 3 * F.smooth_l1_loss(qp, p[:, t + 1]); lp = lp + off_by(r(q), y[:, t + 1], on[:, t + 1])
        x = np.random.randint(len(Z), size=1024); loss = l / T + lp / T + off_by(r(Z[x]), Y[x], (Y[x, 2:3] > -.5).float())
        o.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_([*f.parameters(), *r.parameters()], 1.); o.step(); sch.step()
        if it % 250 == 0 or it == n - 1: print(it, f"codes {l.item() / T:.4f} pose {lp.item() / T:.4f} {time.time() - T0:.0f}s", flush=True)
    torch.save(dict(f=f.state_dict(), r=r.state_dict(), m=torch.tensor(m), s=torch.tensor(s)), f"{RUN}/roll_s{seed}_{k}.pt")
    V = np.load(f"{RUN}/val.npz"); Zv = (torch.tensor(np.load(f"{RUN}/z_val_s{seed}.npy")) - m) / s; e = {5: [], 15: [], 30: [], 50: []}
    with torch.no_grad():
        for b, c in zip(V["off"][:-1], V["off"][1:]):
            q, qp, h = Zv[b:b + 1].float(), torch.tensor(V["pose"][b:b + 1, 4:6] / P_).float(), f.start(1)
            for t in range(c - b - 1):
                q, qp, h = f(q, qp, torch.tensor(V["act"][b + t:b + t + 1] / A_).float(), h, r(q))
                if t + 1 in e and V["pose"][b + t + 1, 2] > 0: e[t + 1].append(np.linalg.norm(r(q)[0, :2].numpy() * P_ - V["pose"][b + t + 1, :2]) * 1000)
    print("object off by, mm (median, 90%) after n steps:", {k: [round(float(x), 1) for x in np.quantile(v, [.5, .9])] for k, v in e.items()}, flush=True)
if __name__ == "__main__":
    if sys.argv[1] == "eye": eye(int(sys.argv[2])); cache(int(sys.argv[2]))
    if sys.argv[1] == "roll": roll(int(sys.argv[2]), int(sys.argv[3]))
