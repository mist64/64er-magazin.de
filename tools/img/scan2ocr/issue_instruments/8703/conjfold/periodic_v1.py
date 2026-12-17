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
    best = (0.0, 0)
    for dy in range(-W, W + 1):
        for dx in range(-W, W + 1):
            d = max(abs(dx), abs(dy))
            if 2 <= d <= W and acn[c + dy, c + dx] > best[0]:
                best = (float(acn[c + dy, c + dx]), d)
    return best
