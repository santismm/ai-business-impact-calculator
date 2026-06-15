"""Return-on-investment math for AI initiatives.

All functions are pure, stdlib-only, and deterministic. Money is treated as
plain floats (currency-agnostic); the caller decides the unit.
"""

from __future__ import annotations

from dataclasses import dataclass, field

__all__ = ["ROIResult", "compute_roi", "payback_months", "npv"]


@dataclass(frozen=True)
class ROIResult:
    """Structured ROI outcome for a single initiative.

    Attributes:
        investment: One-off upfront cost.
        recurring_cost: Recurring cost per year.
        annual_benefit: Gross benefit per year at full ramp.
        years: Horizon used for net benefit and NPV.
        discount_rate: Annual discount rate used for NPV (e.g. 0.10).
        total_cost: Investment plus recurring cost over the horizon.
        total_benefit: Ramp-adjusted gross benefit over the horizon.
        net_benefit: total_benefit - total_cost.
        roi_pct: net_benefit / total_cost, as a percentage.
        payback_period_months: Months to recover the upfront investment from
            net annual cash flow, or None if it never pays back.
        npv: Net present value over the horizon at the discount rate.
        annual_net_cash_flows: Per-year ramp-adjusted net cash flow.
    """

    investment: float
    recurring_cost: float
    annual_benefit: float
    years: int
    discount_rate: float
    total_cost: float
    total_benefit: float
    net_benefit: float
    roi_pct: float
    payback_period_months: float | None
    npv: float
    annual_net_cash_flows: list[float] = field(default_factory=list)


def _ramp_factors(years: int, ramp: list[float] | None) -> list[float]:
    """Return a benefit-realization factor in [0, 1] for each year.

    If ``ramp`` is provided it is used verbatim (clamped to [0, 1]); shorter
    ramps are extended with their last value, longer ramps are truncated.
    Without a ramp every year realizes the full benefit (factor 1.0).
    """
    if ramp is None:
        return [1.0] * years
    clamped = [min(1.0, max(0.0, float(f))) for f in ramp]
    if not clamped:
        return [1.0] * years
    if len(clamped) >= years:
        return clamped[:years]
    return clamped + [clamped[-1]] * (years - len(clamped))


def payback_months(investment: float, annual_net_cash_flow: float) -> float | None:
    """Months to recover ``investment`` from a constant annual net cash flow.

    Returns None when the cash flow is non-positive (never pays back).
    """
    if annual_net_cash_flow <= 0:
        return None
    return investment / annual_net_cash_flow * 12.0


def npv(cash_flows: list[float], discount_rate: float, initial_outlay: float = 0.0) -> float:
    """Net present value of ``cash_flows`` (year 1..N) minus an initial outlay.

    ``cash_flows[0]`` is discounted by one period. ``initial_outlay`` is a
    time-zero cost and is not discounted.
    """
    total = -initial_outlay
    for t, cf in enumerate(cash_flows, start=1):
        total += cf / (1.0 + discount_rate) ** t
    return total


def compute_roi(
    investment: float,
    annual_benefit: float,
    recurring_cost: float = 0.0,
    years: int = 3,
    discount_rate: float = 0.10,
    ramp: list[float] | None = None,
) -> ROIResult:
    """Compute ROI, payback and NPV for an AI initiative.

    Args:
        investment: Upfront one-off cost (must be > 0).
        annual_benefit: Gross annual benefit at full ramp.
        recurring_cost: Recurring annual cost (e.g. licences, run cost).
        years: Analysis horizon in whole years (must be >= 1).
        discount_rate: Annual discount rate for NPV (e.g. 0.10 for 10%).
        ramp: Optional per-year realization factors in [0, 1]. Useful when
            benefits build up over time rather than landing on day one.

    Returns:
        An :class:`ROIResult`.

    Raises:
        ValueError: If ``investment <= 0`` or ``years < 1``.
    """
    if investment <= 0:
        raise ValueError("investment must be positive")
    if years < 1:
        raise ValueError("years must be at least 1")

    factors = _ramp_factors(years, ramp)

    annual_net_cash_flows = [annual_benefit * f - recurring_cost for f in factors]
    total_benefit = sum(annual_benefit * f for f in factors)
    total_cost = investment + recurring_cost * years
    net_benefit = total_benefit - total_cost
    roi_pct = net_benefit / total_cost * 100.0

    # Payback uses the steady-state (full-ramp) net annual cash flow so the
    # figure is a clean, interpretable headline number.
    steady_net = annual_benefit - recurring_cost
    payback = payback_months(investment, steady_net)

    net_present_value = npv(annual_net_cash_flows, discount_rate, initial_outlay=investment)

    return ROIResult(
        investment=investment,
        recurring_cost=recurring_cost,
        annual_benefit=annual_benefit,
        years=years,
        discount_rate=discount_rate,
        total_cost=total_cost,
        total_benefit=total_benefit,
        net_benefit=net_benefit,
        roi_pct=roi_pct,
        payback_period_months=payback,
        npv=net_present_value,
        annual_net_cash_flows=annual_net_cash_flows,
    )
