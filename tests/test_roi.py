"""ROI math tests with hand-computed expected values."""

from __future__ import annotations

import math

import pytest

from impact.roi import compute_roi, npv, payback_months


def test_basic_roi_no_recurring():
    # investment 100k, benefit 60k/yr, 3 yrs, no recurring cost.
    # total_benefit = 180k; total_cost = 100k; net = 80k.
    # roi = 80k / 100k = 80%.
    r = compute_roi(investment=100_000, annual_benefit=60_000, years=3, discount_rate=0.0)
    assert r.total_benefit == pytest.approx(180_000)
    assert r.total_cost == pytest.approx(100_000)
    assert r.net_benefit == pytest.approx(80_000)
    assert r.roi_pct == pytest.approx(80.0)


def test_roi_with_recurring_cost():
    # benefit 60k, recurring 10k, 3 yrs.
    # total_benefit = 180k; total_cost = 100k + 30k = 130k; net = 50k.
    # roi = 50k / 130k * 100 = 38.4615...%
    r = compute_roi(investment=100_000, annual_benefit=60_000, recurring_cost=10_000, years=3,
                    discount_rate=0.0)
    assert r.total_cost == pytest.approx(130_000)
    assert r.net_benefit == pytest.approx(50_000)
    assert r.roi_pct == pytest.approx(50_000 / 130_000 * 100)


def test_payback_period_months():
    # steady net annual = 60k - 0 = 60k. payback = 100k/60k*12 = 20 months.
    r = compute_roi(investment=100_000, annual_benefit=60_000, years=3)
    assert r.payback_period_months == pytest.approx(20.0)


def test_payback_never_when_costs_exceed_benefit():
    # recurring 60k == benefit 60k -> steady net 0 -> never pays back.
    r = compute_roi(investment=100_000, annual_benefit=60_000, recurring_cost=60_000, years=3)
    assert r.payback_period_months is None


def test_payback_helper_direct():
    assert payback_months(120_000, 60_000) == pytest.approx(24.0)
    assert payback_months(100_000, 0) is None
    assert payback_months(100_000, -5) is None


def test_npv_known_value():
    # 100 at year1 and year2, rate 10%, outlay 150.
    # npv = -150 + 100/1.1 + 100/1.21 = -150 + 90.909... + 82.644... = 23.5537...
    val = npv([100, 100], 0.10, initial_outlay=150)
    expected = -150 + 100 / 1.1 + 100 / 1.21
    assert val == pytest.approx(expected)
    assert val == pytest.approx(23.5537, abs=1e-3)


def test_compute_roi_npv_matches_manual():
    # investment 100k, benefit 60k, recurring 10k, 3 yrs, 10%.
    # net annual cash flow = 50k each year (no ramp).
    # npv = -100k + 50k/1.1 + 50k/1.21 + 50k/1.331
    r = compute_roi(investment=100_000, annual_benefit=60_000, recurring_cost=10_000, years=3,
                    discount_rate=0.10)
    expected = -100_000 + 50_000 / 1.1 + 50_000 / 1.1**2 + 50_000 / 1.1**3
    assert r.npv == pytest.approx(expected)


def test_ramp_reduces_total_benefit():
    # ramp [0.5, 1.0, 1.0] over 3 yrs with benefit 60k.
    # total_benefit = 30k + 60k + 60k = 150k.
    r = compute_roi(investment=100_000, annual_benefit=60_000, years=3, discount_rate=0.0,
                    ramp=[0.5, 1.0, 1.0])
    assert r.total_benefit == pytest.approx(150_000)
    # ramp is clamped and extended; verify the per-year net cash flows.
    assert r.annual_net_cash_flows == pytest.approx([30_000, 60_000, 60_000])


def test_short_ramp_extended_with_last_value():
    # ramp [0.5] over 3 yrs -> [0.5, 0.5, 0.5]; benefit 60k -> total 90k.
    r = compute_roi(investment=100_000, annual_benefit=60_000, years=3, discount_rate=0.0,
                    ramp=[0.5])
    assert r.total_benefit == pytest.approx(90_000)


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        compute_roi(investment=0, annual_benefit=10)
    with pytest.raises(ValueError):
        compute_roi(investment=100, annual_benefit=10, years=0)


def test_roi_pct_can_be_negative():
    # benefit too small to cover cost -> negative ROI.
    r = compute_roi(investment=100_000, annual_benefit=10_000, years=2, discount_rate=0.0)
    assert r.net_benefit < 0
    assert r.roi_pct < 0
    assert not math.isnan(r.roi_pct)
