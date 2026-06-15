"""impact -- estimate the business impact of AI initiatives.

Offline, stdlib-only models for ROI, productivity, adoption and combined
business-area scenarios. All scenario numbers are illustrative, not advice.
"""

from __future__ import annotations

from .adoption import (
    AdoptionResult,
    impact_realized,
    logistic_adoption,
    staged_adoption,
)
from .productivity import ProductivityResult, compute_productivity
from .roi import ROIResult, compute_roi, npv, payback_months
from .scenarios import (
    SCENARIOS,
    Scenario,
    ScenarioResult,
    list_scenarios,
    run_scenario,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # roi
    "ROIResult",
    "compute_roi",
    "npv",
    "payback_months",
    # productivity
    "ProductivityResult",
    "compute_productivity",
    # adoption
    "AdoptionResult",
    "logistic_adoption",
    "staged_adoption",
    "impact_realized",
    # scenarios
    "Scenario",
    "ScenarioResult",
    "SCENARIOS",
    "list_scenarios",
    "run_scenario",
]
