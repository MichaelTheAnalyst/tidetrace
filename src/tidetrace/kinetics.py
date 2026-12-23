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
    """Cathodic cap j = max(j_inner, -i_L). Declare whether i_L is measured."""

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


def limited_scan(ecorr, resistance, limit, low, high, n=41):
    potential, current = linear_scan(ecorr, resistance, low, high, n)
    return potential, np.maximum(current, -float(limit))


def oxygen_limit(
    law,
    guess,
    offset=0.020,
    min_span=0.080,
    max_rel_range=0.15,
    slope_ratio=0.35,
):
    """Read i_L from a stainless cathodic plateau. Do not invent a missing limit."""
    try:
        ecorr = intercept(law, guess)
    except ValueError as exc:
        return {
            "accepted": False,
            "i_L_A_m2": None,
            "reason": str(exc),
            "ecorr_V": None,
            "cathodic_span_V": None,
            "plateau_rel_range": None,
        }
    high = ecorr - offset
    span = high - law.E_min
    result = {
        "accepted": False,
        "i_L_A_m2": None,
        "reason": "no cathodic plateau",
        "ecorr_V": float(ecorr),
        "cathodic_span_V": float(span),
        "plateau_rel_range": None,
    }
    if span < min_span:
        result["reason"] = "cathodic window shorter than 80 mV"
        return result
    grid = np.linspace(law.E_min, high, 61)
    current = np.asarray(law.value(grid), float)
    if np.median(current) >= 0:
        result["reason"] = "cathodic branch is not negative"
        return result
    magnitude = -current
    third = len(grid) // 3
    far = magnitude[:third]
    i_far = float(np.median(far))
    rel_range = float((far.max() - far.min()) / i_far) if i_far > 0 else None
    result["plateau_rel_range"] = rel_range
    whole = float((magnitude.max() - magnitude.min()) / np.median(magnitude))
    slopes = np.abs(np.diff(current) / np.diff(grid))
    slope_far = float(np.median(slopes[: max(third - 1, 1)]))
    slope_early = float(np.max(slopes[max(third - 1, 1) :]))
    j_edge = float(-np.asarray(law.value(high)).reshape(-1)[0])
    flat_far = rel_range is not None and rel_range <= max_rel_range
    grew = i_far >= 1.10 * j_edge
    flatter = slope_early > 0 and slope_far <= slope_ratio * slope_early
    already_flat = whole <= max_rel_range and float(np.median(magnitude)) > 0
    if i_far > 0 and ((flat_far and grew and flatter) or already_flat):
        result["accepted"] = True
        result["i_L_A_m2"] = i_far if not already_flat else float(np.median(magnitude))
        result["reason"] = "cathodic plateau"
        return result
    if not flat_far and not already_flat:
        result["reason"] = "cathodic current has not flattened"
    elif not grew and not already_flat:
        result["reason"] = "cathodic current did not rise onto a plateau"
    return result


def cap_laws(laws, limit):
    return {"CS": laws["CS"], "SS": OxygenLimitLaw(laws["SS"], limit)}
