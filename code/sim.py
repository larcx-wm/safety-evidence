import numpy as np, mujoco, functools
KINDS = ["box", "disc", "bar", "tee", "ball", "tall", "chain"]; DT, CTRL, HALF, RP, GOAL = .004, .2, .25, .012, .035
def vol(t, s): return 8 * s[0] * s[1] * s[2] if t == "box" else 2 * np.pi * s[0] ** 2 * s[1] if t == "cylinder" else 4 / 3 * np.pi * s[0] ** 3
def new_object(r, k, out=False):
    """out: sizes up to a third of the range beyond what the recordings hold, on either side."""
    def w(lo, hi):
        if not out or lo == .15: return r.uniform(lo, hi)
        d = (hi - lo) * r.uniform(.05, .33); return hi + d if r.random() < .5 else lo - d
    s = {0: lambda: [w(.018, .034), w(.018, .034), .015], 1: lambda: [w(.018, .034), .015, 0], 2: lambda: [w(.012, .018), w(.04, .06), .015], 3: lambda: [w(.012, .016), w(.03, .045), .015], 4: lambda: [w(.018, .028), 0, 0], 5: lambda: [w(.013, .020), w(.035, .055), 0], 6: lambda: [w(.012, .015), w(.018, .024), 0]}[k]()
    return dict(kind=k, size=np.array(s), rgb=np.array([w(.15, 1) for _ in range(3)]))
def parts(o):
    k, s = o["kind"], o["size"]
    if k in (0, 2): return [("box", s, (0, 0, 0))], s[2]
    if k == 1: return [("cylinder", (s[0], s[1]), (0, 0, 0))], s[1]
    if k == 3: return [("box", s, (0, -.412 * s[1], 0)), ("box", (s[1] * .7, s[0], s[2]), (0, .588 * s[1], 0))], s[2]                                   # the middle of its weight is the point that counts
    if k == 4: return [("sphere", (s[0],), (0, 0, 0))], s[0]
    if k == 5: return [("cylinder", (s[0], s[1]), (0, 0, 0))], s[1]
    return None, .012
f = lambda v: " ".join("%.6g" % x for x in np.atleast_1d(v))
def reach(o): s = o["size"]; return {0: max(s[0], s[1]), 1: s[0], 2: s[1], 3: s[1] * 1.2, 4: s[0], 5: s[0], 6: s[1] * 2 + s[0]}[o["kind"]]
def xml(o, wall):
    g, z = parts(o); rgb = f([*o["rgb"], 1]); fr = 'friction=".4 .003 .0002" condim="4"' if o["kind"] != 4 else 'friction=".4 .003 .0009" condim="6"'
    if g: body = f'<body name="obj" pos="0 0 {z + .0003}"><freejoint/>' + "".join(f'<geom type="{t}" size="{f(s)}" pos="{f(p)}" density="500" rgba="{rgb}" {fr}/>' for t, s, p in g) + "</body>"
    else:
        a, b = o["size"][:2]; link = lambda x: f'<geom type="box" size="{b * .92:.5g} {a:.5g} .012" pos="{x:.5g} 0 0" density="500" rgba="{rgb}" {fr}/>'; hinge = '<joint type="hinge" axis="0 0 1" damping=".0003"/>'
        body = f'<body name="obj" pos="0 0 {z + .0003}"><freejoint/>{link(0)}<body pos="{b:.5g} 0 0">{hinge}{link(b)}</body><body pos="{-b:.5g} 0 0">{hinge}{link(-b)}</body></body>'
    w = f'<geom name="wall" type="box" size="{f(wall[2:4])} .02" pos="{f(wall[:2])} .02" euler="0 0 {wall[4]:.4g}" rgba=".25 .25 .28 1" friction=".3 .003 .0002"/>' if wall is not None else ""
    return f'''<mujoco><compiler angle="radian"/><option timestep="{DT}" integrator="Euler" cone="pyramidal" iterations="30" ls_iterations="20"/><visual><global offwidth="64" offheight="64"/><headlight ambient=".45 .45 .45" diffuse=".5 .5 .5" specular="0 0 0"/><quality shadowsize="0"/></visual>
<worldbody><light pos=".2 .1 1" dir="-.2 -.1 -1" diffuse=".3 .3 .3" castshadow="false"/><camera name="top" pos="0 -.12 .78" xyaxes="1 0 0 0 .988 .152" fovy="42"/>
<geom name="table" type="box" size="{HALF} {HALF} .02" pos="0 0 -.02" rgba=".72 .68 .60 1" friction=".4 .003 .0002"/>
<geom type="plane" size="2 2 .1" pos="0 0 -.4" rgba=".12 .12 .14 1"/>{w}
<body name="hand" pos="0 0 0" gravcomp="1"><joint name="x" type="slide" axis="1 0 0" damping="8"/><joint name="y" type="slide" axis="0 1 0" damping="8"/><geom type="capsule" fromto="0 0 .014 0 0 .06" size="{RP}" mass=".4" rgba=".85 .1 .1 1" friction=".3 .003 .0002" condim="4"/></body>{body}</worldbody>
<actuator><position joint="x" kp="400" dampratio="1" forcerange="-6 6"/><position joint="y" kp="400" dampratio="1" forcerange="-6 6"/></actuator></mujoco>'''
@functools.lru_cache(64)
def _model(key): return mujoco.MjModel.from_xml_string(key)
def passes(miss, z, up, ball):
    """Did it work? At the goal, on the table and not fallen over. A ball can't fall over. The same test for real and for imagined ends."""
    return (miss < GOAL) & (z > -.02) & (ball | (up > .8))
def new_task(r, kinds=range(7), out=False):
    """What is known before a run: object, start, goal, wall, where the hand starts."""
    while True:
        o = new_object(r, int(r.choice(list(kinds))), out); a = r.uniform(-.17, .17, 2); b = r.uniform(-.21, .21, 2); d = np.linalg.norm(a - b); wall = None
        if not .06 < d < .36: continue
        if r.random() < .35: c = a + (b - a) * r.uniform(.3, .7) + r.normal(0, .06, 2); wall = np.r_[c, r.uniform(.008, .015), r.uniform(.03, .07), r.uniform(0, np.pi)]
        h = r.uniform(-.2, .2, 2)
        if np.linalg.norm(h - a) < reach(o) + .03: continue
        if wall is not None and min(np.linalg.norm(wall[:2] - a), np.linalg.norm(wall[:2] - b), np.linalg.norm(wall[:2] - h)) < wall[3] + reach(o) + .015: continue
        return dict(obj=o, start=a, yaw=r.uniform(-np.pi, np.pi), goal=b, wall=wall, hand=h, T=int(r.integers(20, 61)))
def new_policy(r):
    """A plain 'get behind it and push' controller. Its settings differ from program to program. How good it is overall: skill (0 good, 1 bad). Blind spots: kinds of object whose place it always misjudges."""
    q = r.beta(.8, .8); u = r.uniform; blind = np.where(r.random((7, 1)) < .08 + .3 * q, r.normal(size=(7, 2)), 0); blind *= u(.012, .03, (7, 1)) / np.maximum(np.linalg.norm(blind, axis=1, keepdims=True), 1e-9)
    return dict(speed=u(.022, .04) - .012 * q, tol=u(.004, .022), gap=u(.004, .02), gain=u(.3, 1.4), stop=u(.006, .025), lag=int(r.binomial(5, .75 * q)), bias=r.normal(0, .002 + .009 * q, 2), noise=float(np.exp(u(np.log(.0005), np.log(.003)) + 1.6 * q)), size=u(.8, 1.3), blind=blind)
def first_programs(r):
    """The programs of the first version of this simulation. They differ less, and have no blind spots."""
    u = r.uniform; return dict(speed=u(.014, .04), tol=u(.004, .022), gap=u(.004, .02), gain=u(.2, 1.4), stop=u(.006, .03), lag=int(r.choice(4, p=[.5, .25, .15, .1])), bias=r.normal(0, .005, 2), noise=float(np.exp(u(np.log(.0005), np.log(.006)))), size=u(.8, 1.3), blind=np.zeros((7, 2)))
def for_job(pol, task): return dict({k: v for k, v in pol.items() if k != "blind"}, bias=pol["bias"] + pol["blind"][task["obj"]["kind"]]) if "blind" in pol else pol
def act(pol, o, p, goal, rad):
    """o, p: where the program thinks the object and the hand are, (n,2). pol: its knobs, one number each or one per row. Returns the step of the hand, (n,2)."""
    c = {k: np.reshape(v, (-1, 1)) if k != "bias" else np.atleast_2d(v) for k, v in pol.items() if k != "wander"}; o, p, goal = np.atleast_2d(o) + c["bias"], np.atleast_2d(p), np.atleast_2d(goal); d = goal - o; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; u = d / L; n = np.stack([-u[:, 1], u[:, 0]], 1); R = np.reshape(rad, (-1, 1)) * c["size"] + RP; q = p - o; al, la = (q * u).sum(1, keepdims=True), (q * n).sum(1, keepdims=True)
    back = o - u * (R + c["gap"]); to = back - p; far = np.linalg.norm(to, axis=1, keepdims=True); go = to / (far + 1e-9) * np.minimum(far, .045)
    rr = np.linalg.norm(q, axis=1, keepdims=True) + 1e-9; side = np.concatenate([-q[:, 1:], q[:, :1]], 1) / rr; side = np.where((side * -u).sum(1, keepdims=True) >= 0, side, -side); ring = R + c["gap"]; around = side * .038 + q / rr * np.clip(ring - rr, -.02, .02); go = np.where((al > -R * .5) & (rr < ring * 1.6), around, go)      # circle around the object, not through it
    push = (al < 0) & (np.abs(la) < c["tol"] + .004) & (al > -(R + c["gap"] + .03)); s = np.where(push, u * np.minimum(c["speed"], np.maximum(L, .004)) - n * la * c["gain"], go); s = np.where(L < c["stop"], 0, s); k = np.linalg.norm(s, axis=1, keepdims=True); return s * np.minimum(1, .045 / (k + 1e-9))
def hidden(r, out=False):
    """What nobody can see and what differs in every real run: how slippery and how heavy the object is, and the hand's small errors. out: more slippery or stickier than anything recorded."""
    lo, hi = np.log(.2), np.log(.6); mu = r.uniform(lo, hi) if not out else (hi + r.uniform(.05, .5) if r.random() < .5 else lo - r.uniform(.05, .5)); return dict(mu=float(np.exp(mu)), dens=float(np.exp(r.normal(0, .3) + (r.choice([-.8, .8]) if out else 0))), shake=.0015, seed=int(r.integers(1 << 31)))
def break_program(r, p):
    """One thing in an ordinary program is wrong, by more than anything in the recordings."""
    f = int(r.integers(5)); a = r.uniform(0, 2 * np.pi); return dict(p, **[dict(lag=int(r.integers(6, 10))), dict(bias=r.uniform(.03, .045) * np.array([np.cos(a), np.sin(a)])), dict(size=float(r.choice([r.uniform(.2, .5), r.uniform(1.8, 2.4)]))), dict(gain=-float(r.uniform(.3, 1.))), dict(noise=float(r.uniform(.02, .035)))][f])
_ren = {}
def run(task, pol, hid, draw=False, full=False):
    """One real run. Returns the poses at every control step (object x y z, up, hand x y), the actions, and what happened."""
    pol = for_job(pol, task); o = task["obj"]; m = _model(xml(o, task["wall"])); d = mujoco.MjData(m); r = np.random.default_rng(hid["seed"]); j = m.body("obj").jntadr[0]; qa = m.jnt_qposadr[j]
    ob = [g for g in range(m.ngeom) if m.geom_bodyid[g] >= m.body("obj").id]; m.geom_friction[ob, 0] = hid["mu"]; m.geom_friction[m.geom("table").id, 0] = .1; base = _mass(m, o); m.body_mass[m.body("obj").id:] = base[0] * hid["dens"]; m.body_inertia[m.body("obj").id:] = base[1] * hid["dens"]
    d.qpos[:2] = task["hand"]; d.qpos[qa:qa + 7] = [*task["start"], parts(o)[1] + .0003, np.cos(task["yaw"] / 2), 0, 0, np.sin(task["yaw"] / 2)]; d.ctrl[:] = task["hand"]; mujoco.mj_forward(m, d); bid = m.body("obj").id; n = int(CTRL / DT); P, A, I = [], [], []; tgt = np.array(task["hand"], float); hist = []; w = None; hg = m.body_geomadr[m.body('hand').id]; m.geom_contype[hg] = m.geom_conaffinity[hg] = 1; before = d.warning.number.sum()
    snap = lambda: np.r_[d.xpos[bid], d.xmat[bid].reshape(3, 3)[2, 2], d.qpos[:2]].copy()
    for t in range(task["T"] + 1):
        P.append(snap()); lost = P[-1][2] < parts(o)[1] - .006 or np.abs(P[-1][:2]).max() > HALF + .004
        if lost: m.geom_contype[hg] = m.geom_conaffinity[hg] = 0                       # it goes over the edge: the hand can do nothing more
        if draw: R = _ren.setdefault("r", None) ; I.append(_draw(m, d))
        if t == task["T"]: break
        hist.append(P[-1]); s = hist[max(0, len(hist) - 1 - pol["lag"])]; e = r.normal(size=6)
        a = act(pol, s[:2] + e[:2] * pol["noise"], P[-1][4:6], task["goal"], reach(o))[0]
        if pol.get("wander") and (t % 6 == 0 or w is not None): w = r.normal(size=2) * .03 if (t % 6 == 0 and r.random() < pol["wander"]) else None if t % 6 == 0 else w
        if w is not None: a = w
        A.append(a); new = np.clip(d.qpos[:2] + a + e[2:4] * hid["shake"], -.3, .3)
        old = d.ctrl[:2].copy()
        for i in range(5): d.ctrl[:] = old + (new - old) * min(1, (i + 1) / 4); mujoco.mj_step(m, d, n // 5)
    e = P[-1]; bad = d.warning.number.sum() > before or not np.isfinite(e).all(); ok = passes(np.linalg.norm(e[:2] - task["goal"]), e[2], e[3], o["kind"] == 4)
    return np.array(P), np.array(A), bool(ok), dict(bad=bool(bad), fell=bool(e[2] < 0), tipped=bool(o["kind"] != 4 and e[3] <= .8), miss=float(np.linalg.norm(e[:2] - task["goal"]))), np.array(I, np.uint8)
_m0 = {}
def _mass(m, o):
    k = id(m)
    if k not in _m0: b = m.body("obj").id; _m0[k] = (m.body_mass[b:].copy(), m.body_inertia[b:].copy(), m)
    return _m0[k]
def _draw(m, d):
    if "m" not in _ren or _ren["m"] is not m:
        if "R" in _ren: _ren["R"].close()
        _ren["R"] = mujoco.Renderer(m, 64, 64); _ren["m"] = m
    _ren["R"].update_scene(d, camera="top"); return _ren["R"].render().copy()
