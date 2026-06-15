"""Adoption-curve tests: monotonicity, bounds and realized impact."""

from __future__ import annotations

import pytest

from impact.adoption import (
    impact_realized,
    logistic_adoption,
    staged_adoption,
)


def test_logistic_length_and_bounds():
    curve = logistic_adoption(12, ceiling=0.85)
    assert len(curve) == 12
    assert all(0.0 <= x <= 0.85 + 1e-9 for x in curve)


def test_logistic_is_monotonic_non_decreasing():
    curve = logistic_adoption(24, ceiling=1.0)
    for earlier, later in zip(curve, curve[1:]):
        assert later >= earlier - 1e-12


def test_logistic_invalid_inputs():
    with pytest.raises(ValueError):
        logistic_adoption(0)
    with pytest.raises(ValueError):
        logistic_adoption(12, ceiling=1.5)


def test_staged_adoption_steps():
    # months 1-2 = 0 (before first stage at month 3), then 0.4, then 0.8 from month 6.
    curve = staged_adoption(8, stages=[(3, 0.4), (6, 0.8)])
    assert curve == [0.0, 0.0, 0.4, 0.4, 0.4, 0.8, 0.8, 0.8]


def test_staged_adoption_unordered_stages():
    # stages provided out of order are sorted internally.
    curve = staged_adoption(4, stages=[(3, 0.9), (1, 0.2)])
    assert curve == [0.2, 0.2, 0.9, 0.9]


def test_impact_realized_scales_by_average():
    # constant 50% adoption over the curve -> half the benefit realized.
    curve = [0.5, 0.5, 0.5, 0.5]
    res = impact_realized(100_000, curve)
    assert res.average_adoption == pytest.approx(0.5)
    assert res.realized_benefit == pytest.approx(50_000)


def test_impact_realized_empty_raises():
    with pytest.raises(ValueError):
        impact_realized(100, [])
