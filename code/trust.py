"""Turns paired runs into a written trust rule, and the other methods into scores.
A case that passed in the model has facts x (all known before the real run), one real outcome y and the program it belongs to."""
import numpy as np, itertools
from scipy.stats import beta
ALPHA = .10
def limit(wrong, who, side=.95, n=1000, seed=0):
    """Upper limit of the share of wrong passes, resampling whole programs. Never below the exact limit for independent runs."""
    k, m = wrong.sum(), len(wrong)
    if m == 0: return 1.
    u, i = np.unique(who, return_inverse=True); a, b = np.bincount(i, wrong), np.bincount(i); g = np.random.default_rng(seed).multinomial(len(u), np.full(len(u), 1 / len(u)), n); return max(float(np.quantile((g @ a) / np.maximum(g @ b, 1), side)), float(beta.ppf(side, k + 1, m - k)))
def atoms(F, facts):
    """All single conditions. facts: name -> ('max'|'min'|'not', values)."""
    A = []
    for f, (kind, vals) in facts.items():
        for v in vals: A.append(((f, kind, v), F[f] <= v if kind == "max" else F[f] >= v if kind == "min" else ~np.isin(F[f], v)))
    return A
def holds(rule, F): m = np.ones(len(next(iter(F.values()))), bool); [m.__iand__(F[f] <= v if k == "max" else F[f] >= v if k == "min" else ~np.isin(F[f], v)) for f, k, v in rule]; return m
def suggest(F, bad, facts, longest=3, least=.2):
    """The front: rules for which no other rule trusts as many passes with fewer mistakes. At most `longest` conditions, each on another fact. least: smallest share of the passes a rule may keep. bad: how likely each pass is to be wrong."""
    A = atoms(F, facts); names = [n for n, _ in A]; X, bad, C, E, N = np.stack([m for _, m in A]).astype(np.float32), bad.astype(np.float32), [], [], []
    for L in range(1, longest + 1):
        c = np.array([c for c in itertools.combinations(range(len(A)), L) if len({names[i][0] for i in c}) == L])
        for q in range(0, len(c), 4000): d = c[q:q + 4000]; m = np.ones((len(d), len(bad)), np.float32); [m.__imul__(X[d[:, j]]) for j in range(L)]; n = m.sum(1); k = m @ bad; ok = n >= least * len(bad); C += [tuple(x) for x in d[ok]]; N += list(n[ok]); E += list(k[ok] / n[ok])
    e, n = np.array(E), np.array(N); short = []
    for i in np.lexsort(([len(c) for c in C], e, -n)):
        if not short or e[i] < e[short[-1]] - 1e-9: short.append(i)
    return [dict(rule=[names[j] for j in C[i]], old_cases=int(n[i]), old_wrong=float(e[i])) for i in short]
def write_rule(F, bad, G, z, who, facts, alpha=ALPHA):
    """F, bad: the passes in the held-back recordings and how likely each is to be wrong. They suggest a list of rules. G, z, who: the passes among the new pairs, their one real outcome and their program. They confirm: start at the rule that looks safest and go on for as long as the upper limit of wrong passes stays within the promise. The widest rule confirmed on the way wins.
    Stopping at the first miss keeps the 95% honest although several rules are tried."""
    short, best, log = [r for r in suggest(F, bad, facts) if r["old_wrong"] <= alpha], None, []
    for r in short: m = len(z) * r["old_cases"] / len(bad); r["expected_limit"] = float(beta.ppf(.95, r["old_wrong"] * m + 1, m - r["old_wrong"] * m))        # what the new pairs would say if the old ones were right
    for r in sorted(short, key=lambda r: r["expected_limit"]):
        m = holds(r["rule"], G); up = limit((~z)[m], who[m]) if m.any() else 1.; log.append(dict(r, new_cases=int(m.sum()), new_wrong=float((~z)[m].mean()) if m.any() else None, new_limit=up))
        if up > alpha: break
        if best is None or m.sum() > best[1]: best = r["rule"], m.sum()
    return (best[0] if best else None), log
