"""practice.py <world model> [sets]    the whole test on practice cases: programs 0 to 79 write, 80 to 159 are judged, and small practice versions of the harder sets. Practice material only."""
import sys, warnings; warnings.filterwarnings("ignore")
from score import *
s = int(sys.argv[1]); D = cases("prac"); a = D["who"] < 80; cut = lambda D, m: {k: (v[m] if isinstance(v, np.ndarray) else [x for x, q in zip(v, m) if q]) for k, v in D.items()}
for n, m in (("prac_write", a), ("prac_test", ~a)): pickle.dump(cut(D, m), open(f"{RUN}/{n}.pkl", "wb"))
K = learn(cases("old"), cases("prac_write"), s, nn="prac_write"); print(say(K["rule"])); [print("   ", x) for x in K["log"]]
for name in ("prac_test", *sys.argv[2:]):
    R = judge(cases(name), s, name, K); r = report(R, R["n"] or int(.4 * R["P"].sum())); print(f"\n{name}:", {k: v for k, v in r.items() if k != "others"}); [print(f"   {k:12s} {v['wrong']:.3f}  more wrong than the rule by", None if v["more"] is None else [round(x, 3) for x in v["more"]]) for k, v in r["others"].items()]; print("   ", decide(r))
