"""Polarisation laws. Linear resistance remains the verified baseline."""

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator


class OutOfRange(ValueError):
    """Raised when a boundary potential sits outside the measured scan."""


class LinearLaw:
    def __init__(self, ecorr, resistance):
        if resistance <= 0:
            raise ValueError("resistance")
        self.ecorr = float(ecorr)
        self.resistance = float(resistance)
        self.E_min = -np.inf
        self.E_max = np.inf

    def value(self, potential):
        return (np.asarray(potential) - self.ecorr) / self.resistance

    def slope(self, potential):
        return np.full(np.shape(potential), 1 / self.resistance)


class ScanLaw:
    """Monotone interpolation of a measured net-current scan. No extrapolation."""

    def __init__(self, potential, current):
        frame = (
            pd.DataFrame(
                {"E": np.asarray(potential, float), "j": np.asarray(current, float)}
            )
            .dropna()
            .groupby("E", as_index=False)
            .mean()
            .sort_values("E")
        )
        if len(frame) < 3:
            raise ValueError("Need at least three distinct scan potentials")
        if not np.isfinite(frame[["E", "j"]].to_numpy()).all():
            raise ValueError("Scan contains non-finite values")
        self.E = frame.E.to_numpy()
        self.j = frame.j.to_numpy()
        self.E_min = float(self.E[0])
        self.E_max = float(self.E[-1])
        self._curve = PchipInterpolator(self.E, self.j, extrapolate=False)
        self._slope = self._curve.derivative()

    def _check(self, potential):
        e = np.asarray(potential, float)
        if np.any(e < self.E_min - 1e-12) or np.any(e > self.E_max + 1e-12):
            raise OutOfRange("Boundary potential lies outside the polarisation scan")
        return np.clip(e, self.E_min, self.E_max)

    def value(self, potential):
        return self._curve(self._check(potential))

    def slope(self, potential):
        return self._slope(self._check(potential))


class OxygenLimitLaw:
    """Illustrative cathodic cap. Not a measured alloy curve."""

    def __init__(self, inner, limit):
        if limit <= 0:
            raise ValueError("limit")
        self.inner = inner
        self.limit = float(limit)
        self.E_min = inner.E_min
        self.E_max = inner.E_max

    def value(self, potential):
        raw = np.asarray(self.inner.value(potential), float)
        return np.where(raw < -self.limit, -self.limit, raw)

    def slope(self, potential):
        raw = np.asarray(self.inner.value(potential), float)
        slope = np.asarray(self.inner.slope(potential), float)
        return np.where(raw < -self.limit, 0.0, slope)


def from_frame(frame, metal):
    part = frame.query("metal == @metal")
    if {"E_V", "j_A_m2"}.issubset(part.columns) and part.E_V.notna().all():
        return ScanLaw(part.E_V, part.j_A_m2)
    if {"E_min_V", "E_max_V"}.issubset(part.columns):
        return None
    raise ValueError(f"Polarisation rows for {metal} need E_V and j_A_m2")


def replicate_laws(frame, metal):
    part = frame.query("metal == @metal")
    if "scan_id" not in part.columns:
        raise ValueError("scan_id is required for replicate scans")
    laws = []
    for scan_id, group in part.groupby("scan_id"):
        laws.append((str(scan_id), ScanLaw(group.E_V, group.j_A_m2)))
    if not laws:
        raise ValueError(f"No polarisation replicates for {metal}")
    return laws


def mean_law(laws):
    low = max(law.E_min for _, law in laws)
    high = min(law.E_max for _, law in laws)
    if high <= low:
        raise ValueError("Replicate scans have no overlapping potential window")
    grid = np.linspace(low, high, 81)
    current = np.mean([law.value(grid) for _, law in laws], axis=0)
    return ScanLaw(grid, current)


def replicate_summary(laws, guess):
    rows = []
    for scan_id, law in laws:
        ecorr = intercept(law, guess)
        rows.append(
            {
                "scan_id": scan_id,
                "ecorr_V": ecorr,
                "rp_ohm_m2": local_resistance(law, ecorr),
                "E_min_V": law.E_min,
                "E_max_V": law.E_max,
            }
        )
    return pd.DataFrame(rows)


def intercept(law, guess):
    grid = np.linspace(law.E_min, law.E_max, 401)
    current = np.asarray(law.value(grid), float)
    sign = np.sign(current)
    changes = np.where(np.diff(sign) != 0)[0]
    if len(changes) == 0:
        raise ValueError("Scan does not cross zero current")
    i = changes[np.argmin(np.abs(grid[changes] - guess))]
    e0, e1 = grid[i], grid[i + 1]
    j0, j1 = current[i], current[i + 1]
    if j1 == j0:
        return float(e0)
    return float(e0 - j0 * (e1 - e0) / (j1 - j0))


def local_resistance(law, ecorr, window=0.010):
    low = max(law.E_min, ecorr - window)
    high = min(law.E_max, ecorr + window)
    grid = np.linspace(low, high, 21)
    current = np.asarray(law.value(grid), float)
    slope = np.polyfit(grid - ecorr, current, 1)[0]
    if slope <= 0:
        raise ValueError("Local polarisation slope is not positive")
    return float(1 / slope)


def linear_scan(ecorr, resistance, low, high, n=41):
    potential = np.linspace(low, high, n)
    current = (potential - ecorr) / resistance
    return potential, current
