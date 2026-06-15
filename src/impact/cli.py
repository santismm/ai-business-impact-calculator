"""Command-line interface for the impact toolkit.

Examples:
    impact roi --investment 180000 --benefit 240000 --recurring 60000
    impact productivity --tasks 480 --minutes 6 --employees 40 --rate 60 --automation 0.45
    impact scenario customer_support
    impact demo
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from . import __version__
from .adoption import impact_realized, logistic_adoption
from .productivity import compute_productivity
from .roi import compute_roi
from .scenarios import list_scenarios, run_scenario


def _money(x: float) -> str:
    return f"{x:,.0f}"


def _pct(x: float) -> str:
    return f"{x:,.1f}%"


def _cmd_roi(args: argparse.Namespace) -> int:
    r = compute_roi(
        investment=args.investment,
        annual_benefit=args.benefit,
        recurring_cost=args.recurring,
        years=args.years,
        discount_rate=args.discount_rate,
    )
    payback = "never" if r.payback_period_months is None else f"{r.payback_period_months:.1f} months"
    print("ROI analysis")
    print(f"  Investment (upfront) : {_money(r.investment)}")
    print(f"  Recurring cost/yr    : {_money(r.recurring_cost)}")
    print(f"  Annual benefit       : {_money(r.annual_benefit)}")
    print(f"  Horizon              : {r.years} years @ {_pct(r.discount_rate * 100)} discount")
    print(f"  Net benefit          : {_money(r.net_benefit)}")
    print(f"  ROI                  : {_pct(r.roi_pct)}")
    print(f"  Payback period       : {payback}")
    print(f"  NPV                  : {_money(r.npv)}")
    return 0


def _cmd_productivity(args: argparse.Namespace) -> int:
    p = compute_productivity(
        tasks_per_period=args.tasks,
        minutes_saved_per_task=args.minutes,
        employees=args.employees,
        loaded_hourly_cost=args.rate,
        automation_rate=args.automation,
        periods_per_year=args.periods,
    )
    print("Productivity analysis")
    print(f"  Tasks / year         : {_money(p.tasks_per_year)}")
    print(f"  Effective min/task   : {p.minutes_saved_per_task:.2f}")
    print(f"  Hours saved / year   : {_money(p.hours_saved_per_year)}")
    print(f"  FTE-equivalent       : {p.fte_equivalent:.2f}")
    print(f"  Annual cost savings  : {_money(p.annual_cost_savings)}")
    return 0


def _cmd_adoption(args: argparse.Namespace) -> int:
    curve = logistic_adoption(args.months, ceiling=args.ceiling)
    a = impact_realized(args.benefit, curve)
    print("Adoption analysis")
    print(f"  Horizon              : {args.months} months (ceiling {_pct(args.ceiling * 100)})")
    print(f"  Average adoption     : {_pct(a.average_adoption * 100)}")
    print(f"  Realized benefit     : {_money(a.realized_benefit)}")
    return 0


def _print_scenario(key: str) -> None:
    res = run_scenario(key)
    s, p, r = res.scenario, res.productivity, res.roi
    payback = "never" if r.payback_period_months is None else f"{r.payback_period_months:.1f} months"
    print(f"Scenario: {s.name}  [{s.key}]")
    print(f"  {s.description}")
    print(f"  Employees in scope   : {s.employees}")
    print(f"  Hours saved / year   : {_money(p.hours_saved_per_year)}")
    print(f"  FTE-equivalent       : {p.fte_equivalent:.2f}")
    print(f"  Annual cost savings  : {_money(p.annual_cost_savings)}")
    print(f"  Investment / recurring: {_money(s.investment)} / {_money(s.recurring_cost)}")
    print(f"  ROI ({s.years}y)            : {_pct(r.roi_pct)}")
    print(f"  Net benefit          : {_money(r.net_benefit)}")
    print(f"  Payback period       : {payback}")
    print(f"  NPV                  : {_money(r.npv)}")
    print(f"  Avg adoption (ramp)  : {_pct(res.average_adoption * 100)}")
    print(f"  Adoption-adj savings : {_money(res.adoption_adjusted_savings)}")


def _cmd_scenario(args: argparse.Namespace) -> int:
    _print_scenario(args.name)
    return 0


def _cmd_demo(_: argparse.Namespace) -> int:
    print("=" * 64)
    print(" AI Business Impact Calculator -- illustrative demo")
    print(" Numbers are illustrative defaults, not advice.")
    print("=" * 64)
    for key in list_scenarios():
        print()
        _print_scenario(key)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="impact",
        description="Estimate the business impact of AI initiatives (offline).",
    )
    parser.add_argument("--version", action="version", version=f"impact {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_roi = sub.add_parser("roi", help="ROI, payback and NPV for one initiative")
    p_roi.add_argument("--investment", type=float, required=True, help="upfront one-off cost")
    p_roi.add_argument("--benefit", type=float, required=True, help="gross annual benefit")
    p_roi.add_argument("--recurring", type=float, default=0.0, help="recurring annual cost")
    p_roi.add_argument("--years", type=int, default=3, help="analysis horizon in years")
    p_roi.add_argument("--discount-rate", type=float, default=0.10, help="annual discount rate")
    p_roi.set_defaults(func=_cmd_roi)

    p_prod = sub.add_parser("productivity", help="hours saved, FTE-equiv and cost savings")
    p_prod.add_argument("--tasks", type=float, required=True, help="tasks per employee per period")
    p_prod.add_argument("--minutes", type=float, required=True, help="minutes saved per task")
    p_prod.add_argument("--employees", type=int, required=True, help="employees in scope")
    p_prod.add_argument("--rate", type=float, required=True, help="loaded hourly cost")
    p_prod.add_argument("--automation", type=float, default=1.0, help="automation/assist rate [0,1]")
    p_prod.add_argument("--periods", type=int, default=12, help="periods per year (12 = monthly)")
    p_prod.set_defaults(func=_cmd_productivity)

    p_adopt = sub.add_parser("adoption", help="logistic adoption curve and realized benefit")
    p_adopt.add_argument("--benefit", type=float, required=True, help="full-adoption annual benefit")
    p_adopt.add_argument("--months", type=int, default=12, help="adoption horizon in months")
    p_adopt.add_argument("--ceiling", type=float, default=0.85, help="max adoption fraction [0,1]")
    p_adopt.set_defaults(func=_cmd_adoption)

    p_scn = sub.add_parser("scenario", help="run a named illustrative scenario")
    p_scn.add_argument("name", choices=list_scenarios(), help="scenario key")
    p_scn.set_defaults(func=_cmd_scenario)

    p_demo = sub.add_parser("demo", help="run every illustrative scenario")
    p_demo.set_defaults(func=_cmd_demo)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
