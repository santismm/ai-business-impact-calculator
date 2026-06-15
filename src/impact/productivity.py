"""Productivity and cost-savings math for AI assist/automation.

Estimates the time and money freed up when an AI tool handles or assists with
a repetitive task. Stdlib-only and deterministic.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["ProductivityResult", "compute_productivity", "HOURS_PER_FTE_YEAR"]

# Conventional full-time-equivalent capacity: 1 FTE-year of working hours.
# 52 weeks - ~6 weeks (leave/holidays/training) ~= 46 productive weeks * 40h.
HOURS_PER_FTE_YEAR = 1840.0


@dataclass(frozen=True)
class ProductivityResult:
    """Structured productivity outcome.

    Attributes:
        tasks_per_year: Total in-scope tasks across all employees per year.
        minutes_saved_per_task: Effective minutes saved per task after
            applying the automation/assist rate.
        hours_saved_per_year: Total hours freed up per year.
        fte_equivalent: Hours saved expressed as full-time equivalents.
        annual_cost_savings: Hours saved valued at the loaded hourly cost.
    """

    tasks_per_year: float
    minutes_saved_per_task: float
    hours_saved_per_year: float
    fte_equivalent: float
    annual_cost_savings: float


def compute_productivity(
    tasks_per_period: float,
    minutes_saved_per_task: float,
    employees: int,
    loaded_hourly_cost: float,
    automation_rate: float = 1.0,
    periods_per_year: int = 12,
    hours_per_fte_year: float = HOURS_PER_FTE_YEAR,
) -> ProductivityResult:
    """Estimate hours saved, FTE-equivalent and cost savings.

    Args:
        tasks_per_period: Tasks handled per employee per period (e.g. per month).
        minutes_saved_per_task: Raw minutes saved when the AI fully handles a task.
        employees: Number of employees in scope (must be >= 0).
        loaded_hourly_cost: Fully-loaded hourly labour cost.
        automation_rate: Share of task effort the AI removes, in [0, 1]. Use
            1.0 for full automation, e.g. 0.4 for a 40% assist.
        periods_per_year: How many periods make up a year (12 = monthly).
        hours_per_fte_year: Working hours in one FTE-year.

    Returns:
        A :class:`ProductivityResult`.

    Raises:
        ValueError: For negative employees, a bad rate, or a non-positive
            FTE-hour basis.
    """
    if employees < 0:
        raise ValueError("employees must be non-negative")
    if not 0.0 <= automation_rate <= 1.0:
        raise ValueError("automation_rate must be in [0, 1]")
    if hours_per_fte_year <= 0:
        raise ValueError("hours_per_fte_year must be positive")

    tasks_per_year = tasks_per_period * periods_per_year * employees
    effective_minutes = minutes_saved_per_task * automation_rate
    hours_saved_per_year = tasks_per_year * effective_minutes / 60.0
    fte_equivalent = hours_saved_per_year / hours_per_fte_year
    annual_cost_savings = hours_saved_per_year * loaded_hourly_cost

    return ProductivityResult(
        tasks_per_year=tasks_per_year,
        minutes_saved_per_task=effective_minutes,
        hours_saved_per_year=hours_saved_per_year,
        fte_equivalent=fte_equivalent,
        annual_cost_savings=annual_cost_savings,
    )
