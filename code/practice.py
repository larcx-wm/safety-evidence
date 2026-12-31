"""practice.py <world model>    the whole test on practice cases: 80 programs write, 80 others are judged, and small practice versions of round 2a"""
import sys, warnings; warnings.filterwarnings("ignore")
from score import *
s = int(sys.argv[1]); D = cases("prac"); o, tr = dreams("prac", s, D); a = D["who"] < 80; cut = lambda D, m: {k: (v[m] if isinstance(v, np.ndarray) else [x for x, q in zip(v, m) if q]) for k, v in D.items()}
for n, m in (("pw", a), ("pt", ~a)): np.savez(f"{RUN}/im_{n}_s{s}.npz", o=o[m], tr=tr[m])
K = learn(cases("old"), cut(D, a), s, nn="pw"); print(say(K["rule"])); [print("   ", x) for x in K["log"]]
for name in ("pt", *sys.argv[2:]):
    E_ = cut(D, ~a) if name == "pt" else cases(name); R = judge(E_, s, name, K); r = report(R, R["n"] or int(.25 * R["P"].sum())); p = E_["real"][:, :, 0].mean(1); print(f"\n{name}: real pass {p.mean():.3f}, verdict right {np.where(R['P'], p, 1 - p).mean():.3f}, accepts {R['n']} of {R['P'].sum()} passes"); print({k: v for k, v in r.items() if k != "others"}); [print(f"   {k:12s} {v['wrong']:.3f}  more wrong than the rule by", None if v["more"] is None else [round(x, 3) for x in v["more"]]) for k, v in r["others"].items()]
