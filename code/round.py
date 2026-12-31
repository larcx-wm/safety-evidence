"""round.py write                               writes the rule of each world model from the writing pairs, into rules.json. Commit it: that is the lock.
round.py test | broken | outside | tuned      uses the locked rules once on new cases and saves results/<set>.json and results/<set>_raw.npz
round.py verdict                             applies the plan's one rule to all results
Refuses to open a set unless the plan is frozen, everything is committed, the locked rules are unchanged and no result exists yet."""
import sys, os, json, hashlib, subprocess, warnings, numpy as np; warnings.filterwarnings("ignore")
from score import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../results"; SEEDS = tuple(int(x) for x in os.environ.get("SEEDS", "1,2,3").split(",")); RULES = f"{RUN if 'DRY' in os.environ else HERE}/rules.json"
def sums(): return {f: hashlib.sha256(open(f"{RUN}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(RUN)) if f.endswith(".pt") or f in ("write.pkl", "old.pkl")}
def plain(x): return x.tolist() if hasattr(x, "tolist") else [plain(i) for i in x] if isinstance(x, (list, tuple)) else {k: plain(v) for k, v in x.items()} if isinstance(x, dict) else x
def back(rule): return None if rule is None else [(f, k, tuple(v) if isinstance(v, list) else v) for f, k, v in rule]
def guard(out):
    def git(*a):
        r = subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True)
        if r.returncode: sys.exit(f"git gave no answer: {r.stderr.strip()}")
        return r.stdout.strip()
    if not any(l.startswith("Frozen: 20") for l in open(f"{HERE}/../PLAN.md")): sys.exit("the plan is not frozen")
    if git("status", "--porcelain", "--", ".", "../PLAN.md"): sys.exit("code, rules or plan are not committed")
    if os.path.exists(out) or git("log", "--all", "--format=%h", "--", os.path.abspath(out)): sys.exit(f"{out} exists or existed: these cases were already opened")
    first = git("log", "--reverse", "--format=%H", "-SFrozen: 20", "--", "../PLAN.md").split()[0]
    if git("diff", "--name-only", first, "HEAD", "--", "trust.py", "facts.py", "marks.py", "score.py", "rivals.py", "sim.py", "world.py", "imagine.py", "tune.py", "twintrial.py"): sys.exit("the code that decides changed after freezing")
    return git("rev-parse", "HEAD")
if __name__ == "__main__":
    q = sys.argv[1]
    if q == "verdict":
        r = verdict({k: json.load(open(f"{OUT}/{k}.json"))["marks"] for k in ("test", "broken", "outside", "tuned")}, json.load(open(f"{OUT}/twintrial.json"))["state"]); print(json.dumps(r, indent=1)); json.dump(r, open(f"{OUT}/verdict.json", "w"), indent=1); sys.exit()
    Old, Wr = cases("old"), cases("write")
    if q == "write":
        r = {}
        for s in SEEDS: K = learn(Old, Wr, s); r[str(s)] = dict(rule=K["rule"], in_words=say(K["rule"]), promise="at most 10% of the passes it accepts are wrong", tried=K["log"], wrong_among_all_new_passes=K["wrong"]); print(s, say(K["rule"])); [print("    ", x) for x in K["log"]]
        r["sums"] = sums(); json.dump(plain(r), open(RULES, "w"), indent=1); sys.exit()
    dry = "DRY" in os.environ; commit = "" if dry else guard(f"{OUT}/{q}_raw.npz"); lock = json.load(open(RULES)); raw, res = {}, {}
    if not dry and lock["sums"] != sums(): sys.exit("the world models or the writing pairs are not the ones the rules were made with")
    for s in SEEDS:
        name = f"tuned_s{s}" if q == "tuned" else q; D = cases(name); K = learn(Old, Wr, s); assert plain(K["rule"]) == lock[str(s)]["rule"], "the recipe gives another rule than the locked one"; K["rule"] = back(lock[str(s)]["rule"]); R = judge(D, s, name, K); res[str(s)] = report(R, R["n"] or int(.4 * R["P"].sum()))
        raw |= {f"{s}|wrong": R["wrong"], f"{s}|who": R["who"], f"{s}|passed": R["P"], f"{s}|inside": R["inside"], **{f"{s}|score|{k}": np.asarray(v[0], np.float32) for k, v in R["scores"].items()}, **{f"{s}|fact|{k}": np.asarray(v, np.float32) for k, v in R["F"].items()}}
    res["marks"] = {str(s): decide(res[str(s)]) for s in SEEDS}
    if dry: print(json.dumps(plain(res["marks"]), indent=1)); sys.exit()
    os.makedirs(OUT, exist_ok=True); np.savez_compressed(f"{OUT}/{q}_raw.npz", commit=commit, **raw); json.dump(plain(res), open(f"{OUT}/{q}.json", "w"), indent=1); print("saved", q)
