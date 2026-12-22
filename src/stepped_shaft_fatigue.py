"""Fatigue life of a stepped shaft in bending under variable-amplitude load.

The chain is: nominal stress, stress concentration at the shoulder fillet, notch
sensitivity, rainflow cycle counting, mean-stress correction, stress-life curve and
Palmgren-Miner damage. Stresses are in MPa and lengths in mm.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

_KT_LOW = (
    (0.947, 1.206, -0.131),
    (0.022, -3.405, 0.915),
    (0.869, 1.777, -0.555),
    (-0.810, 0.422, -0.260),
)
_KT_HIGH = (
    (1.232, 0.832, -0.008),
    (-3.813, 0.968, -0.260),
    (7.423, -4.868, 0.869),
    (-3.839, 3.070, -0.600),
)


def nominal_bending_stress(moment: float, diameter: float) -> float:
    """Surface stress (MPa) for a bending moment in N mm on a solid round shaft."""
    return 32 * moment / (np.pi * diameter**3)


def fillet_kt(large: float, small: float, radius: float) -> float:
    """Elastic stress concentration factor for a shoulder fillet in bending.

    Curve fit published in Peterson's Stress Concentration Factors, for step height over
    radius between 0.1 and 20. The factor applies to the stress in the smaller diameter.
    """
    if not 0 < small < large or radius <= 0:
        raise ValueError("diameters must satisfy 0 < small < large and radius must be positive")
    height = (large - small) / 2
    ratio = height / radius
    if not 0.1 <= ratio <= 20:
        raise ValueError(f"step height / radius is {ratio:.2f}; the fit covers 0.1 to 20")
    table = _KT_LOW if ratio <= 2 else _KT_HIGH
    x = 2 * height / large
    return float(
        sum((a + b * np.sqrt(ratio) + c * ratio) * x**i for i, (a, b, c) in enumerate(table))
    )


def fatigue_factor(kt: float, radius: float, tensile_strength: float) -> float:
    """Fatigue notch factor for steel, using Peterson's notch sensitivity."""
    length = 0.0254 * (2070 / tensile_strength) ** 1.8
    return 1 + (kt - 1) / (1 + length / radius)


def turning_points(history) -> np.ndarray:
    """Keep only the peaks and valleys of a load history."""
    x = np.asarray(history, dtype=float).ravel()
    if not np.all(np.isfinite(x)):
        raise ValueError("history contains missing or infinite values")
    x = x[np.insert(np.diff(x) != 0, 0, True)] if x.size else x
    if x.size < 3:
        return x
    turn = np.diff(x)[:-1] * np.diff(x)[1:] < 0
    return x[np.concatenate(([True], turn, [True]))]


def rainflow(history) -> list[tuple[float, float, float]]:
    """Count cycles by the ASTM E1049 rainflow method as (range, mean, count)."""
    stack: list[float] = []
    cycles = []

    def record(a: float, b: float, count: float) -> None:
        cycles.append((abs(a - b), (a + b) / 2, count))

    for point in turning_points(history):
        stack.append(float(point))
        while len(stack) >= 3:
            newest, previous = abs(stack[-1] - stack[-2]), abs(stack[-2] - stack[-3])
            if newest < previous:
                break
            if len(stack) == 3:
                record(stack[0], stack[1], 0.5)
                stack.pop(0)
            else:
                record(stack[-3], stack[-2], 1.0)
                del stack[-3:-1]
    for a, b in zip(stack, stack[1:]):
        record(a, b, 0.5)
    return cycles


@dataclass(frozen=True)
class Steel:
    """Stress-life data: amplitude = strength_coefficient * (2 N) ** exponent."""

    tensile_strength: float
    strength_coefficient: float
    exponent: float

    def __post_init__(self) -> None:
        if min(self.tensile_strength, self.strength_coefficient) <= 0 or self.exponent >= 0:
            raise ValueError("strengths must be positive and the exponent negative")

    def life(self, amplitude: float, mean: float = 0.0) -> float:
        """Cycles to crack initiation, with a Goodman correction for tensile mean stress."""
        if amplitude <= 0:
            return float("inf")
        if mean >= self.tensile_strength:
            return 0.0
        corrected = amplitude / (1 - max(mean, 0.0) / self.tensile_strength)
        return 0.5 * (corrected / self.strength_coefficient) ** (1 / self.exponent)


def damage(history, steel: Steel, factor: float = 1.0) -> float:
    """Palmgren-Miner damage for one pass of a nominal stress history."""
    total = 0.0
    for stress_range, mean, count in rainflow(np.asarray(history, dtype=float) * factor):
        life = steel.life(stress_range / 2, mean)
        total += count / life if life > 0 else float("inf")
    return total


def cycle_table(history) -> dict[float, float]:
    """Total cycle count for each distinct range."""
    table: dict[float, float] = defaultdict(float)
    for stress_range, _, count in rainflow(history):
        table[round(stress_range, 9)] += count
    return dict(table)
