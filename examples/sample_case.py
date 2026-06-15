"""Worked example: ROI + productivity + adoption for one illustrative case.

Runs fully offline. All numbers are illustrative defaults chosen to show the
mechanics -- they are NOT benchmarks and contain no client data.

Run with:
    python examples/sample_case.py
"""

from __future__ import annotations

from impact import (
    compute_productivity,
    compute_roi,
    impact_realized,
    logistic_adoption,
)


def main() -> None:
    # --- Illustrative scenario -------------------------------------------------
    # A 40-person customer-support team adopts an AI assistant that drafts and
    # summarises ticket responses. Assumptions are made up for the demo.
    employees = 40
    tasks_per_month = 480          # tickets handled per agent per month
    minutes_saved_per_task = 6.0   # raw time saved when AI fully handles a draft
    automation_rate = 0.45         # AI removes ~45% of the per-task effort
    loaded_hourly_cost = 38.0      # fully-loaded cost per agent-hour

    investment = 180_000.0         # upfront: integration, change mgmt, training
    recurring_cost = 60_000.0      # annual: licences and run cost
    years = 3
    discount_rate = 0.10

    # --- Productivity ----------------------------------------------------------
    prod = compute_productivity(
        tasks_per_period=tasks_per_month,
        minutes_saved_per_task=minutes_saved_per_task,
        employees=employees,
        loaded_hourly_cost=loaded_hourly_cost,
        automation_rate=automation_rate,
    )

    # --- ROI (using the modelled labour savings as the annual benefit) --------
    roi = compute_roi(
        investment=investment,
        annual_benefit=prod.annual_cost_savings,
        recurring_cost=recurring_cost,
        years=years,
        discount_rate=discount_rate,
    )

    # --- Adoption (benefit ramps over the first year) -------------------------
    curve = logistic_adoption(months=12, ceiling=0.85)
    adopt = impact_realized(prod.annual_cost_savings, curve)

    # --- Summary ---------------------------------------------------------------
    payback = (
        "never" if roi.payback_period_months is None
        else f"{roi.payback_period_months:.1f} months"
    )
    line = "-" * 58
    print(line)
    print(" Illustrative case: AI assist for customer support")
    print(line)
    print(f" Employees in scope        : {employees}")
    print(f" Hours saved / year        : {prod.hours_saved_per_year:,.0f}")
    print(f" FTE-equivalent            : {prod.fte_equivalent:.2f}")
    print(f" Annual cost savings       : {prod.annual_cost_savings:,.0f}")
    print(line)
    print(f" Investment (upfront)      : {investment:,.0f}")
    print(f" Recurring cost / year     : {recurring_cost:,.0f}")
    print(f" ROI ({years}y)                  : {roi.roi_pct:,.1f}%")
    print(f" Net benefit ({years}y)          : {roi.net_benefit:,.0f}")
    print(f" Payback period            : {payback}")
    print(f" NPV @ {discount_rate:.0%}                : {roi.npv:,.0f}")
    print(line)
    print(f" Avg adoption (year 1)     : {adopt.average_adoption:.0%}")
    print(f" Adoption-adjusted savings : {adopt.realized_benefit:,.0f}")
    print(line)
    print(" Numbers are illustrative, not financial advice.")
    print(line)


if __name__ == "__main__":
    main()
