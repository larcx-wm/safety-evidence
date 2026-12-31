"""gen.py <name> <runs> <seed>   recorded runs by 100 old programs, in half of the runs with some random moves. Saves pictures, poses, moves and how each run ended. The world model is trained on these."""
import sys, os, numpy as np, mujoco, sim as E
from multiprocessing import Pool
mujoco.set_mju_user_warning(lambda m: None); OUT = os.environ["RUN"]
def one(a):
    s, i = a; r = np.random.default_rng([s, i]); task = E.new_task(r); pol = E.new_policy(np.random.default_rng([s, 10 ** 6 + int(r.integers(100))])) ; pol = dict(pol, wander=float(r.choice([0, .1, .3], p=[.5, .3, .2])))
    P, A, ok, w, I = E.run(task, pol, E.hidden(r, 0), draw=True); return I, P, A, ok, np.r_[task["obj"]["kind"], task["obj"]["size"], task["wall"] if task["wall"] is not None else np.zeros(5), task["goal"], task["T"]], w["bad"]
if __name__ == "__main__":
    name, n, s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with Pool(int(os.environ.get("JOBS", 4))) as p: R = p.map(one, [(s, i) for i in range(n)], chunksize=20)
    R = [x for x in R if not x[5]]; L = np.array([len(x[0]) for x in R]); off = np.r_[0, np.cumsum(L)]
    I = np.lib.format.open_memmap(f"{OUT}/{name}_img.npy", "w+", np.uint8, (off[-1], 64, 64, 3))
    for x, a in zip(R, off): I[a:a + len(x[0])] = x[0]
    I.flush(); np.savez(f"{OUT}/{name}.npz", off=off, pose=np.concatenate([x[1] for x in R]).astype(np.float32), act=np.concatenate([np.r_[x[2], np.zeros((1, 2))] for x in R]).astype(np.float32), ok=np.array([x[3] for x in R]), task=np.array([x[4] for x in R]).astype(np.float32))
    print(name, len(R), "runs", off[-1], "frames, pass", np.mean([x[3] for x in R]))
