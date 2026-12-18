"""Time functions shared by the shots: the real ticking (five beats a second) and slowed-down escapement moves.
Everything the fork and last gear do comes from escapement.run (contact), never from hand-set keys."""
import math
import numpy as np
import escapement as X

HZ = 2.5                       # swings a second (five beats)
AMP = 250.0                    # degrees each way


class Esc:
    """beta(t) given; fork phi(t) and last gear th(t) worked out by contact, sampled finely and interpolated."""
    _cache = {}

    def __init__(self, beta, t0, t1, dt=1 / 900, vmax=2600.0, th0=None, key=None):
        self.beta = beta
        k = (key, t0, t1, dt, vmax, th0)
        if key and k in Esc._cache:
            self.ts, self.ph, self.th = Esc._cache[k]
            return
        ts = np.arange(t0, t1 + dt, dt)
        r = X.run(beta, ts, th0, vmax)
        self.ts, self.ph, self.th = ts, np.array([a for a, _ in r]), np.array([b for _, b in r])
        if key:
            Esc._cache[k] = (self.ts, self.ph, self.th)

    def phi(self, t):
        return float(np.interp(t, self.ts, self.ph))

    def gear(self, t):
        return float(np.interp(t, self.ts, self.th))


def ticking(phase=0.0, amp=AMP, hz=HZ):
    return lambda t: amp * math.cos(2 * math.pi * hz * t + phase)


def real(t0, t1, phase=0.0, amp=AMP, th0=None):
    """The watch running at true speed from t0 to t1 (seconds of the shot)."""
    return Esc(ticking(phase, amp), t0 - .2, t1 + .2, th0=th0, key=("real", phase, amp))
