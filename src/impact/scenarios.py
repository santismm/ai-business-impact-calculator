"""Illustrative business-area scenarios.

These bundle the ROI, productivity and adoption models into named, end-to-end
examples. ALL numbers are illustrative defaults for demonstration only -- they
contain no real client data and are not benchmarks. Override them with your own
assumptions before drawing any conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass

from .adoption import impact_realized, logistic_adoption
from .productivity import ProductivityResult, compute_productivity
from .roi import ROIResult, compute_roi

__all__ = ["Scenario", "ScenarioResult", "SCENARIOS", "run_scenario", "list_scenarios"]


@dataclass(frozen=True)
class Scenario:
    """A named, parameterised business-area scenario (illustrative)."""

    key: str
    name: str
    description: str
    # Productivity inputs
    tasks_per_period: float
    minutes_saved_per_task: float
    employees: int
    loaded_hourly_cost: float
    automation_rate: float
    # ROI inputs
    investment: float
    recurring_cost: float
    years: int
    discount_rate: float
    # Adoption inputs
    adoption_months: int
    adoption_ceiling: float


@dataclass(frozen=True)
class ScenarioResult:
    """The combined model outputs for a scenario."""

    scenario: Scenario
    productivity: ProductivityResult
    roi: ROIResult
    average_adoption: float
    adoption_adjusted_savings: float


# Illustrative defaults only. Not advice, not benchmarks.
SCENARIOS: dict[str, Scenario] = {
    "customer_support": Scenario(
        key="customer_support",
        name="Customer Support",
        description="AI assist for ticket drafting, summarisation and triage.",
        tasks_per_period=480,
        minutes_saved_per_task=6.0,
        employees=40,
        loaded_hourly_cost=38.0,
        automation_rate=0.45,
        investment=180_000.0,
        recurring_cost=60_000.0,
        years=3,
        discount_rate=0.10,
        adoption_months=12,
        adoption_ceiling=0.85,
    ),
    "software_engineering": Scenario(
        key="software_engineering",
        name="Software Engineering",
        description="AI coding assistant for boilerplate, tests and review.",
        tasks_per_period=160,
        minutes_saved_per_task=12.0,
        employees=60,
        loaded_hourly_cost=72.0,
        automation_rate=0.30,
        investment=240_000.0,
        recurring_cost=140_000.0,
        years=3,
        discount_rate=0.12,
        adoption_months=12,
        adoption_ceiling=0.80,
    ),
    "document_processing": Scenario(
        key="document_processing",
        name="Document Processing",
        description="AI extraction and classification of inbound documents.",
        tasks_per_period=2200,
        minutes_saved_per_task=4.5,
        employees=18,
        loaded_hourly_cost=32.0,
        automation_rate=0.70,
        investment=120_000.0,
        recurring_cost=45_000.0,
        years=3,
        discount_rate=0.10,
        adoption_months=9,
        adoption_ceiling=0.90,
    ),
}


def list_scenarios() -> list[str]:
    """Return the available scenario keys."""
    return list(SCENARIOS.keys())


def run_scenario(key: str) -> ScenarioResult:
    """Run the full model stack for a named scenario.

    Args:
        key: One of :func:`list_scenarios`.

    Returns:
        A :class:`ScenarioResult` combining productivity, ROI and adoption.

    Raises:
        KeyError: If ``key`` is unknown.
    """
    if key not in SCENARIOS:
        raise KeyError(f"unknown scenario: {key!r}; choose from {list_scenarios()}")
    s = SCENARIOS[key]

    prod = compute_productivity(
        tasks_per_period=s.tasks_per_period,
        minutes_saved_per_task=s.minutes_saved_per_task,
        employees=s.employees,
        loaded_hourly_cost=s.loaded_hourly_cost,
        automation_rate=s.automation_rate,
    )

    # Use the modelled labour savings as the gross annual benefit for ROI.
    roi = compute_roi(
        investment=s.investment,
        annual_benefit=prod.annual_cost_savings,
        recurring_cost=s.recurring_cost,
        years=s.years,
        discount_rate=s.discount_rate,
    )

    curve = logistic_adoption(s.adoption_months, ceiling=s.adoption_ceiling)
    adopt = impact_realized(prod.annual_cost_savings, curve)

    return ScenarioResult(
        scenario=s,
        productivity=prod,
        roi=roi,
        average_adoption=adopt.average_adoption,
        adoption_adjusted_savings=adopt.realized_benefit,
    )
