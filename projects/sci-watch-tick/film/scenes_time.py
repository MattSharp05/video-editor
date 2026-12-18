"""Time warps shared by scenes.py and sound/mix.py (no bpy)."""
import numpy as np


def pchip(xs, ys):
    """Monotone cubic through (xs, ys): a time warp that never runs backwards and has no speed jumps."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h = np.diff(xs); d = np.diff(ys) / h
    m = np.zeros_like(ys)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        if x <= xs[0]:
            return float(ys[0] + m[0] * (x - xs[0]))
        if x >= xs[-1]:
            return float(ys[-1] + m[-1] * (x - xs[-1]))
        i = int(np.searchsorted(xs, x) - 1)
        t = (x - xs[i]) / h[i]
        h00, h10, h01, h11 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
        return float(h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1])
    return f


# s14: one minute shown in four seconds (seconds of watch time at each second of the shot)
def tau14(t):
    """Real time for 1 s, then the same ease-out the count card uses (assemble.py: 1-(1-u)^2 over 2.9 s) up to 60 s."""
    if t <= 1.0:
        return max(0.0, t)
    u = min(1.0, (t - 1.0) / 2.9)
    return 1.0 + 59.0 * (1 - (1 - u) ** 2)
