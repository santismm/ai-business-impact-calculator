"""Scenario integration and CLI smoke tests."""

from __future__ import annotations

import pytest

from impact.cli import main
from impact.scenarios import list_scenarios, run_scenario


def test_all_scenarios_run_and_are_consistent():
    keys = list_scenarios()
    assert "customer_support" in keys
    for key in keys:
        res = run_scenario(key)
        # The ROI benefit must equal the modelled labour savings.
        assert res.roi.annual_benefit == pytest.approx(res.productivity.annual_cost_savings)
        # Adoption-adjusted savings cannot exceed the full savings.
        assert res.adoption_adjusted_savings <= res.productivity.annual_cost_savings + 1e-6
        assert 0.0 <= res.average_adoption <= 1.0


def test_unknown_scenario_raises():
    with pytest.raises(KeyError):
        run_scenario("does_not_exist")


def test_cli_roi_smoke(capsys):
    rc = main(["roi", "--investment", "100000", "--benefit", "60000", "--discount-rate", "0"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "ROI analysis" in out
    assert "80.0%" in out  # 80% ROI for this case


def test_cli_productivity_smoke(capsys):
    rc = main([
        "productivity", "--tasks", "10", "--minutes", "30",
        "--employees", "5", "--rate", "50", "--automation", "1.0",
    ])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Productivity analysis" in out
    assert "15,000" in out  # annual cost savings


def test_cli_scenario_smoke(capsys):
    rc = main(["scenario", "customer_support"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Customer Support" in out


def test_cli_demo_smoke(capsys):
    rc = main(["demo"])
    assert rc == 0
    out = capsys.readouterr().out
    for key in list_scenarios():
        assert key in out
