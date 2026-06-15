"""Productivity math tests with hand-computed expected values."""

from __future__ import annotations

import pytest

from impact.productivity import HOURS_PER_FTE_YEAR, compute_productivity


def test_full_automation_savings():
    # 10 tasks/month * 12 months * 5 employees = 600 tasks/yr.
    # 30 min/task fully automated -> 600 * 30 / 60 = 300 hours/yr.
    # at 50/hr -> 15,000 cost savings.
    p = compute_productivity(
        tasks_per_period=10, minutes_saved_per_task=30, employees=5,
        loaded_hourly_cost=50, automation_rate=1.0,
    )
    assert p.tasks_per_year == pytest.approx(600)
    assert p.hours_saved_per_year == pytest.approx(300)
    assert p.annual_cost_savings == pytest.approx(15_000)


def test_automation_rate_scales_minutes():
    # automation 0.5 halves effective minutes saved.
    full = compute_productivity(tasks_per_period=10, minutes_saved_per_task=30, employees=5,
                                loaded_hourly_cost=50, automation_rate=1.0)
    half = compute_productivity(tasks_per_period=10, minutes_saved_per_task=30, employees=5,
                                loaded_hourly_cost=50, automation_rate=0.5)
    assert half.hours_saved_per_year == pytest.approx(full.hours_saved_per_year / 2)
    assert half.minutes_saved_per_task == pytest.approx(15.0)


def test_fte_equivalent():
    # 1840 hours saved == exactly 1 FTE.
    # need hours = 1840 -> tasks*min/60 = 1840 -> with 60 min/task, tasks=1840.
    p = compute_productivity(
        tasks_per_period=1840, minutes_saved_per_task=60, employees=1,
        loaded_hourly_cost=10, automation_rate=1.0, periods_per_year=1,
    )
    assert p.hours_saved_per_year == pytest.approx(HOURS_PER_FTE_YEAR)
    assert p.fte_equivalent == pytest.approx(1.0)


def test_zero_employees_zero_savings():
    p = compute_productivity(tasks_per_period=100, minutes_saved_per_task=10, employees=0,
                             loaded_hourly_cost=50)
    assert p.hours_saved_per_year == 0
    assert p.annual_cost_savings == 0
    assert p.fte_equivalent == 0


def test_invalid_automation_rate_raises():
    with pytest.raises(ValueError):
        compute_productivity(tasks_per_period=1, minutes_saved_per_task=1, employees=1,
                             loaded_hourly_cost=1, automation_rate=1.5)


def test_negative_employees_raises():
    with pytest.raises(ValueError):
        compute_productivity(tasks_per_period=1, minutes_saved_per_task=1, employees=-1,
                             loaded_hourly_cost=1)
