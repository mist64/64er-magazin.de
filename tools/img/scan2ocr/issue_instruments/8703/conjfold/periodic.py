"""Patch periodicity from the SOURCE patch alone (never the target, never the mapping): normalised autocorrelation;
the strongest secondary peak at Chebyshev distance 2..W px gives (value, distance).  A patch is PERIODIC when that
value >= R: a pattern repeating every p px cannot be located to better than p."""
import numpy as np
from numpy.fft import fft2, ifft2


def autocorr_peak(pa, W):
    a = pa - pa.mean()
    if not a.any():
        return 0.0, 0
    n = a.shape[0]
    pad = np.zeros((2 * n, 2 * n)); pad[:n, :n] = a
    F = fft2(pad); ac = np.real(ifft2(F * np.conj(F)))
    ac = np.fft.fftshift(ac); c = n                       # zero shift at (n, n)
    # normalise by the overlap area so a shift is not penalised for having less overlap
    ov = np.fft.fftshift(np.real(ifft2(np.abs(fft2(np.pad(np.ones((n, n)), ((0, n), (0, n))))) ** 2)))
    acn = ac / np.maximum(ov, 1) / (a.var() if a.var() > 0 else 1)
    # v2: a REPEAT is a secondary peak -- a strict LOCAL MAXIMUM of the autocorrelation, away from the
    # central peak and strictly inside the window.  v1 took the largest value at distance >= 2, which is the
    # SHOULDER of the central peak on any smooth patch (584 of 864 'periodic' at 2 px) and the window's edge
    # on a slow decay (19-20 px): it measured smoothness and called it periodicity.
    best = (0.0, 0)
    for dy in range(-W + 1, W):
        for dx in range(-W + 1, W):
            d = max(abs(dx), abs(dy))
            if d < 2:
                continue
            v = acn[c + dy, c + dx]
            nb = acn[c + dy - 1:c + dy + 2, c + dx - 1:c + dx + 2]
            if v >= nb.max() and v > best[0] and v > acn[c + dy - 1:c + dy + 2, c + dx - 1:c + dx + 2].mean():
                # and it must rise above the straight path back to the centre (not a shoulder)
                k = max(abs(dx), abs(dy)); path = [acn[c + round(dy * t / k), c + round(dx * t / k)] for t in range(1, k)]
                if path and v > min(path) + 0.02:
                    best = (float(v), d)
    return best
