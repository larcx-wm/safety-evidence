"""The other ways to decide which cases to approve. Each gives a score to every case, higher = safer."""
import numpy as np, sim as E
def fit(X, y):
    from sklearn.ensemble import HistGradientBoostingClassifier as G
    from sklearn.linear_model import LogisticRegressionCV as L
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    a, b = G(max_iter=80, learning_rate=.06, max_leaf_nodes=8, min_samples_leaf=20, l2_regularization=1., early_stopping=False, random_state=0).fit(X, y), make_pipeline(StandardScaler(), L(Cs=np.logspace(-3, 1, 8), cv=5, max_iter=3000, scoring="neg_log_loss")).fit(X, y); return lambda Z: (a.predict_proba(Z)[:, 1] + b.predict_proba(Z)[:, 1]) / 2
def table(F): return np.concatenate([np.eye(7)[v] if k == "kind" else np.asarray(v, float)[:, None] for k, v in F.items()], 1)
def engineer_sim(task, pol, r, n=12):
    """An ordinary simulator set up by hand: sizes measured with a 5% error, every loose object taken as stiff, the slipperiness guessed too high and drawn from a range."""
    pol = E.for_job(pol, task); o = task["obj"]; k, s = o["kind"], o["size"] * r.normal(1, .05, 3); s, k = (np.array([s[0], 2 * s[1], .012]), 2) if k == 6 else (s, k); t = dict(task, obj=dict(o, kind=k, size=s)); return np.array([E.run(t, pol, dict(E.hidden(r, 0), mu=float(r.uniform(.3, .8)), dens=1.))[2] for _ in range(n)])
