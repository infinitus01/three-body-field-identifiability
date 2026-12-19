"""Independent DOP853 history and free-flight replay for ThreeBody R5.

Usage: python -B verify_ind.py results/reference.json results/check.json

The reference release modes are comparison targets only. The independently
prepared modes initialize the free flight. Neither computation imports the
referee, learner, or stored simulator state. Units are dimensionless.
"""
from functools import lru_cache
from hashlib import sha256
from math import cos, hypot, isfinite, pi, sin
from pathlib import Path
import argparse
import json

import numpy as np
import scipy
from scipy.integrate import solve_ivp

RTOL, ATOL, TOL = 1.5e-13, 2e-15, 1e-8
OPTIONS = dict(method="DOP853", rtol=RTOL, atol=ATOL)
OPPOSITE = ((1, 2), (2, 0), (0, 1))


def field_rhs(q, s, dh, w2, eps, coupling):
    if len(q) == 1:
        return [w2 * (s - q[0])]
    center = sum(q) / 3
    return [w2 * (s - z + eps * dz) + coupling * (center - z)
            for z, dz in zip(q, dh)]


@lru_cache(maxsize=4096)
def slot(start, stroke, tau, w2, eps, coupling):
    """Directly integrate one full pulse on its dimensionless fraction u."""
    n = len(start) // 2
    def rhs(u, y):
        a = sin(pi*u)
        g = a**4
        rate = 4*pi*a**3*cos(pi*u) / tau
        s = stroke[0]*g
        dh = [f*rate for f in stroke[1:]]
        z = y.tolist()
        # p = dq/dt. Rescale both derivatives since this IVP uses u.
        return [tau*k for k in z[n:] + field_rhs(z[:n], s, dh, w2, eps, coupling)]
    sol = solve_ivp(rhs, (0., 1.), start, max_step=1/16, **OPTIONS)
    if not sol.success:
        raise ValueError("pulse integration failed: " + sol.message)
    return tuple(sol.y[:, -1].tolist())


def prepare(row):
    kind = row["kind"]
    if kind not in ("single", "strict", "local"):
        raise ValueError(f"unsupported world {kind!r}")
    tau, w, eps, c = map(float, (row["tau"], row["omega"], row["eps"], row["coupling"]))
    if not all(map(isfinite, (tau, w, eps, c))) or tau <= 0:
        raise ValueError("invalid oscillator or slot parameters")
    if kind != "local":
        eps = 0.
    state = (0., 0.) if kind == "single" else (0.,)*6
    for stroke in row["strokes"]:
        f = tuple(map(float, stroke))
        if len(f) != 4 or not all(map(isfinite, f)) or abs(sum(f[1:])) > 1e-10:
            raise ValueError("invalid pulse or nonzero sum over shape changes")
        state = slot(state, f, tau, w*w, eps, c)
    return state, w*w, eps, c


def release(row, state, w2, eps, c):
    """Compute r_i squared and its rate from the *opposite* pair j,k."""
    beta = float(row["beta"])
    x, v, m, t = [np.asarray(row[key], dtype=float) for key in ("x", "v", "m", "t")]
    if (x.shape != (3, 2) or v.shape != (3, 2) or m.shape != (3,)
            or t.ndim != 1 or not t.size or t[0] != 0. or np.any(np.diff(t) <= 0)
            or not all(np.isfinite(a).all() for a in (x, v, m, t, state, beta))):
        raise ValueError("invalid release geometry, times or parameters")
    mass = m.tolist()
    n = len(state)//2
    def rhs(_time, y):
        z = y.tolist()
        q = z[12:12+n]
        vel = z[6:12]
        acc = [0.]*6
        ds, rates = [], []
        for j, k in OPPOSITE:
            dx = z[2*j] - z[2*k]
            dy = z[2*j+1] - z[2*k+1]
            vx = vel[2*j] - vel[2*k]
            vy = vel[2*j+1] - vel[2*k+1]
            norm2 = dx*dx + dy*dy
            if norm2 <= 0.:
                raise ValueError("coincident stars")
            ds.append(norm2)
            rates.append(2*(dx*vx + dy*vy))
            inv = norm2**(-1.5)
            for l, delta in enumerate((dx, dy)):
                acc[2*j+l] -= mass[k]*delta*inv
                acc[2*k+l] += mass[j]*delta*inv
        for l in (0, 1):
            mean = sum(z[l:6:2])/3
            for i in range(3):
                acc[2*i+l] -= beta*q[i % n]*(z[2*i+l]-mean)
        R, rate = sum(ds)/3, sum(rates)/3
        dh = [(d*R-h*rate)/(R*R) for h, d in zip(ds, rates)]
        ddq = field_rhs(q, R/2.25-1., dh, w2, eps, c)
        return vel + acc + z[12+n:] + ddq

    if len(t) == 1:
        path = x[None]
    else:
        y0 = np.concatenate([x.ravel(), v.ravel(), np.array(state)])
        sol = solve_ivp(rhs, (0., t[-1]), y0, t_eval=t, **OPTIONS)
        if not sol.success or len(sol.t) != len(t):
            raise ValueError("free-flight integration failed: " + sol.message)
        path = sol.y[:6].T.reshape(-1, 3, 2)
    return np.array([sorted(hypot(*(pos[i]-pos[j])) for i, j in OPPOSITE)
                     for pos in path])


def check(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty list of trajectories")
    kinds = {}
    for idx, row in enumerate(rows):
        state, w2, eps, c = prepare(row)
        dist = release(row, state, w2, eps, c)
        sample = np.array(state).reshape(2, -1)
        if sample.shape[1] == 1:
            sample = np.repeat(sample, 3, axis=1)
        ref_state = np.array([row["q"], row["p"]], dtype=float)
        ref = np.array(row["d"], dtype=float)
        if (ref_state.shape != (2, 3) or dist.shape != ref.shape
                or np.any(np.diff(ref, axis=1) < 0.) or np.any(ref < 0.)
                or not all(np.isfinite(a).all() for a in (dist, sample, ref, ref_state))):
            raise ValueError(f"case {idx}: invalid or nonfinite trajectory data")
        errs = {"q": np.abs(sample[0]-ref_state[0]),
                "p": np.abs(sample[1]-ref_state[1]), "d": np.abs(dist-ref)}
        result = kinds.setdefault(row["kind"], dict(cases=0, frames=0, passed=True))
        result["cases"] += 1
        result["frames"] += len(dist)
        for name, err in errs.items():
            peak = float(err.max())
            key = name + "_max_abs"
            if peak > result.get(key, -1.):
                result[key] = peak
                result[name + "_peak_case"] = idx
                result[name + "_peak_index"] = [int(i) for i in np.unravel_index(err.argmax(), err.shape)]
            result["passed"] &= peak < TOL
    peaks = {k: max(r[k] for r in kinds.values()) for k in
             ("q_max_abs", "p_max_abs", "d_max_abs")}
    return dict(cases=len(rows), frames=sum(s["frames"] for s in kinds.values()),
                kinds=kinds, passed=all(s["passed"] for s in kinds.values()),
                integrator="DOP853", numpy=np.__version__, scipy=scipy.__version__,
                rtol=RTOL, atol=ATOL, tol=TOL, test="max_abs < tol",
                scope="Release q,p and sorted pair distances at every recorded time. No mechanism inferred.",
                **peaks)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("reference", type=Path)
    args.add_argument("report", type=Path)
    run = args.parse_args()
    if run.reference.resolve() == run.report.resolve():
        args.error("input and output paths must differ")
    data = run.reference.read_bytes()
    report = check(json.loads(data))
    report["reference_sha256"] = sha256(data).hexdigest()
    run.report.write_bytes((json.dumps(report, sort_keys=True, indent=2,
                                       allow_nan=False) + "\n").encode())
    print({k: report[k] for k in ("cases", "q_max_abs", "p_max_abs", "d_max_abs", "passed")})
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
