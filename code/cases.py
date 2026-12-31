"""cases.py <set> <programs> <cases per program> <seed> <real runs> [simulator]    draws programs and jobs, takes the first picture, and really runs each case.
The set's name says what is drawn: old: recordings by the old programs that the world model never saw. write, test and practice sets are ordinary. broken: programs with a fault. outside: objects and physics beyond the recordings. tuned_s<k>: programs from tune.py, tuned in world model k."""
import sys, os, json, pickle, numpy as np, mujoco, sim as E
from multiprocessing import Pool
mujoco.set_mju_user_warning(lambda m: None); RUN = os.environ["RUN"]
def one(a):
    name, s, p, c, n, eng = a; r = np.random.default_rng([s, p, c]); out = name.startswith("outside"); q = np.random.default_rng([s, p]); pol = E.new_policy(q)
    if name.startswith("old"): pol = E.new_policy(np.random.default_rng([1, 10 ** 6 + p]))                       # the 100 programs that made the recordings
    if name.startswith("broken"): pol = E.break_program(q, pol)
    if name.startswith("tuned"): pol = pickle.load(open(f"{RUN}/{name}_programs.pkl", "rb"))[p]
    task = E.new_task(r, out=out); I = E.run(dict(task, T=0), pol, E.hidden(r, out), draw=True)[4][0]; R = [E.run(task, pol, E.hidden(r, out)) for _ in range(n)]; S = []
    if eng: from rivals import engineer_sim; S = engineer_sim(task, pol, np.random.default_rng([s, p, c, 1]))
    return task, pol, I, np.array([[x[2], x[3]["miss"], x[3]["fell"], x[3]["tipped"], x[3]["bad"]] for x in R], np.float32), p, S
if __name__ == "__main__":
    name, P, C, s, n = sys.argv[1], *map(int, sys.argv[2:6]); eng = "simulator" in sys.argv
    with Pool(int(os.environ.get("JOBS", 4))) as pool: R = pool.map(one, [(name, s, p, c, n, eng) for p in range(P) for c in range(C)], chunksize=10)
    D = dict(task=[x[0] for x in R], pol=[x[1] for x in R], first=np.stack([x[2] for x in R]), real=np.stack([x[3] for x in R]), who=np.array([x[4] for x in R]))
    if eng: D["eng"] = np.stack([x[5] for x in R])
    pickle.dump(D, open(f"{RUN}/{name}.pkl", "wb")); print(name, len(R), "cases with", n, "real runs each saved")                                # says nothing about outcomes
