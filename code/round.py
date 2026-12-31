"""round.py write                                       writes the rule of each world model into rules.json. Commit it: that is the lock.
round.py test | outside | tuned | broken | alike      uses the locked rules once on new cases and saves results/<set>.json and results/<set>_raw.npz
round.py verdict                                     applies the plan's one rule to all results
A set opens only if the plan is frozen, all code is still the frozen code, the rules were committed once and after that, the models, recordings, pairs and cases are the planned ones, and the set was never opened before. The opening is committed before any real outcome of the set is used. Only a run that died before it saved a result may be repeated, with the same code and the same cases.
DRY=1 rehearses with practice sets: it can't use planned sets or models, and never writes to results/."""
import sys, os, json, subprocess, warnings, numpy as np; warnings.filterwarnings("ignore")
from score import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; DRY = "DRY" in os.environ; SEEDS = (0,) if DRY else (1, 2, 3); RULES = f"{RUN if DRY else HERE}/rules.json"
# name: programs, jobs for each, seed, real runs, with the ordinary simulator
PLANNED = dict(old=(100, 40, 51, 1, False), write=(240, 14, 52, 1, False), test=(160, 16, 53, 20, True), broken=(96, 20, 54, 20, True), outside=(96, 20, 55, 20, True), tuned_s1=(48, 20, 57, 20, True), tuned_s2=(48, 20, 58, 20, True), tuned_s3=(48, 20, 59, 20, True), alike=(96, 20, 60, 20, True))
FIXED = ["train.npz", "old.pkl", "write.pkl", *(f for s in SEEDS for f in parts(s))]
def plain(x): return x.tolist() if hasattr(x, "tolist") else [plain(i) for i in x] if isinstance(x, (list, tuple)) else {str(k): plain(v) for k, v in x.items()} if isinstance(x, dict) else x
def back(rule): return None if rule is None else [(f, k, tuple(v) if isinstance(v, list) else v) for f, k, v in rule]
def git(*a):
    r = subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True)
    if r.returncode: sys.exit(f"git gave no answer: {r.stderr.strip()}")
    return r.stdout.strip()
def frozen():
    """The commit that froze the plan. Stops if there is none, or if any code changed since then."""
    c = git("log", "--reverse", "--format=%H", "-SFrozen: 20", "--", "../PLAN.md").split()
    if not c or not any(l.startswith("Frozen: 20") for l in open(f"{HERE}/../PLAN.md")): sys.exit("the plan is not frozen")
    if git("status", "--porcelain", "--", ".", "../PLAN.md"): sys.exit("code, rules or plan are not committed")
    changed = [f for f in git("diff", "--name-only", c[0], "HEAD", "--", ".").split() if os.path.basename(f) not in ("rules.json", "charts.py")]
    if changed: sys.exit(f"changed after freezing: {changed}")
    return c[0]
def guard(q, sums=None):
    """Marks the set as opened, for good. Only a run that died before it saved any result may be repeated: same frozen code, same cases. Every opening is a commit of its own. Returns the commit."""
    frozen()
    if q != "twintrial" and len(git("log", "--format=%h", "--", "rules.json").split()) != 1: sys.exit("rules.json must have been committed exactly once")
    f, old = f"{OUT}/{q}_opened.txt", lambda x: git("log", "--all", "--format=%h", "--", os.path.abspath(f"{OUT}/{x}")).split(); what = f"cases: {json.dumps(sums, sort_keys=True)}"
    if any(os.path.exists(f"{OUT}/{x}") or old(x) for x in (f"{q}.json", f"{q}_raw.npz")): sys.exit(f"{q} was already opened")
    n = len(old(f"{q}_opened.txt"))
    if n and what not in git("log", "--all", "--format=", "-p", "--", os.path.abspath(f)): sys.exit(f"{q} was already opened, with other cases")
    os.makedirs(OUT, exist_ok=True); open(f, "a").write(f"The set '{q}' was opened with commit {git('rev-parse', 'HEAD')}, try {n + 1}. {what}\n"); git("add", os.path.abspath(f)); git("commit", "-q", "-m", f"Open the set '{q}', once" + f" (try {n + 1}: the one before died without saving a result)" * (n > 0), *(["-m", os.environ["COMMIT_FOOTER"]] if "COMMIT_FOOTER" in os.environ else []), "--", os.path.abspath(f)); return git("rev-parse", "HEAD")
def planned(n, D):
    if DRY and D["made_by"][2] in [v[2] for v in PLANNED.values()]: sys.exit("a dry run must not use planned sets")
    if not DRY and tuple(D["made_by"]) != PLANNED[n]: sys.exit(f"{n} is not the planned set: {D['made_by']}")
    return D
if __name__ == "__main__":
    q = sys.argv[1]
    if q == "verdict": r = verdict({k: json.load(open(f"{OUT}/{k}.json"))["marks"] for k in ("test", "outside", "tuned", "broken")}, json.load(open(f"{OUT}/twintrial.json"))["state"]); print(json.dumps(r, indent=1)); json.dump(r, open(f"{OUT}/verdict.json", "w"), indent=1); sys.exit()
    Old, Wr = (planned(n, cases(n)) for n in ("old", "write"))
    if q == "write":
        if not DRY: frozen()
        r = {}
        for s in SEEDS: K = learn(Old, Wr, s); r[str(s)] = dict(rule=K["rule"], in_words=say(K["rule"]), promise="at most 10% of the passes it accepts are wrong, counted over many programs", tried=K["log"], wrong_among_all_new_passes=K["wrong"]); print(s, say(K["rule"])); [print("    ", x) for x in K["log"]]
        r["sums"] = {f: sha(f) for f in FIXED}; json.dump(plain(r), open(RULES, "w"), indent=1); sys.exit()
    lock = json.load(open(RULES)); names = {s: f"tuned_s{s}" if q == "tuned" else q for s in SEEDS}; D = {n: planned(n, cases(n)) for n in set(names.values())}
    if lock["sums"] != {f: sha(f) for f in FIXED}: sys.exit("the world models, the recordings or the pairs are not the ones the rules were made with")
    KS = {s: learn(Old, Wr, s) for s in SEEDS}
    for s in SEEDS: assert plain(KS[s]["rule"]) == lock[str(s)]["rule"], "the recipe gives another rule than the locked one"; dreams(names[s], s, D[names[s]])                # what needs no real outcome of the set comes before the opening
    commit = "" if DRY else guard(q, {n: sha(f"{n}.pkl") for n in sorted(D)}); raw, res = {}, {}
    for s in SEEDS:
        K = KS[s]; R = judge(D[names[s]], s, names[s], K); res[str(s)] = report(R, R["n"] or int(.4 * R["P"].sum())); good = np.array([R["P"][R["who"] == w].mean() for w in R["who"]]) >= .4; res[str(s)]["programs that pass 40% of their jobs in the model"] = report(R, keep=good) if (R["inside"] & good).any() else None
        raw |= {f"{s}|wrong": R["wrong"], f"{s}|who": R["who"], f"{s}|passed": R["P"], f"{s}|inside": R["inside"], **{f"{s}|score|{k}": np.asarray(v[0], np.float32) for k, v in R["scores"].items()}, **{f"{s}|fact|{k}": np.asarray(v, np.float32) for k, v in R["F"].items()}}
    res["marks"] = {str(s): decide(res[str(s)]) for s in SEEDS}; res["sums"] = {n: sha(f"{n}.pkl") for n in sorted(D)}; out = f"{RUN}/dry_results" if DRY else OUT; os.makedirs(out, exist_ok=True); np.savez_compressed(f"{out}/{q}_raw.npz", commit=commit, **raw); json.dump(plain(res), open(f"{out}/{q}.json", "w"), indent=1); print("saved", q, json.dumps(plain(res["marks"]), indent=1) if DRY else "")
