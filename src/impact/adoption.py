"""Adoption-curve modelling.

Benefits rarely land in full on launch day. These helpers model how adoption
ramps over time and scale a steady-state benefit accordingly. Stdlib-only.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

__all__ = [
    "AdoptionResult",
    "logistic_adoption",
    "staged_adoption",
    "impact_realized",
]


@dataclass(frozen=True)
class AdoptionResult:
    """Adoption over a horizon and the benefit it unlocks.

    Attributes:
        adoption_by_month: Adoption fraction in [0, 1] for each month.
        average_adoption: Mean adoption across the horizon.
        realized_benefit: full_benefit * average_adoption (period total).
    """

    adoption_by_month: list[float]
    average_adoption: float
    realized_benefit: float


def logistic_adoption(months: int, ceiling: float = 1.0, midpoint: float | None = None,
                      steepness: float = 0.6) -> list[float]:
    """Logistic (S-curve) adoption fraction for each month 1..months.

    Args:
        months: Horizon length in months (must be >= 1).
        ceiling: Maximum adoption fraction reached, in [0, 1].
        midpoint: Month at which adoption hits half the ceiling. Defaults to
            the middle of the horizon.
        steepness: Curve steepness; larger is a sharper take-off.

    Returns:
        A list of ``months`` adoption fractions, each in [0, ceiling],
        monotonically non-decreasing.
    """
    if months < 1:
        raise ValueError("months must be at least 1")
    if not 0.0 <= ceiling <= 1.0:
        raise ValueError("ceiling must be in [0, 1]")
    mid = midpoint if midpoint is not None else (months + 1) / 2.0
    return [ceiling / (1.0 + math.exp(-steepness * (m - mid))) for m in range(1, months + 1)]


def staged_adoption(months: int, stages: list[tuple[int, float]]) -> list[float]:
    """Step-function adoption from explicit (start_month, level) stages.

    Args:
        months: Horizon length in months (must be >= 1).
        stages: (start_month, adoption_level) pairs. From ``start_month``
            onward, adoption holds at ``level`` until the next stage.

    Returns:
        A list of ``months`` adoption fractions in [0, 1].
    """
    if months < 1:
        raise ValueError("months must be at least 1")
    ordered = sorted(stages, key=lambda s: s[0])
    out: list[float] = []
    for m in range(1, months + 1):
        level = 0.0
        for start, value in ordered:
            if m >= start:
                level = min(1.0, max(0.0, value))
            else:
                break
        out.append(level)
    return out


def impact_realized(full_benefit: float, adoption_by_month: list[float]) -> AdoptionResult:
    """Scale a full-adoption benefit by an adoption curve.

    Args:
        full_benefit: Benefit per analysed period assuming 100% adoption.
        adoption_by_month: Adoption fraction per month, each in [0, 1].

    Returns:
        An :class:`AdoptionResult` whose ``realized_benefit`` is the benefit
        scaled by mean adoption over the horizon.
    """
    if not adoption_by_month:
        raise ValueError("adoption_by_month must be non-empty")
    average = sum(adoption_by_month) / len(adoption_by_month)
    return AdoptionResult(
        adoption_by_month=list(adoption_by_month),
        average_adoption=average,
        realized_benefit=full_benefit * average,
    )
