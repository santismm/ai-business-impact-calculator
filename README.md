# AI Business Impact Calculator

[![CI](https://github.com/santismm/ai-business-impact-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/santismm/ai-business-impact-calculator/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg)](LICENSE)

> Turn AI assumptions into the numbers a business actually decides on: ROI, payback, productivity and adoption-adjusted savings.

![Architecture](docs/architecture.png)

## What this is

A small, dependency-free Python toolkit (plus an interactive web calculator) for
estimating the **business impact of AI initiatives**. It turns a handful of
assumptions into the figures that show up in a business case:

- **ROI model** (`roi.py`) — ROI %, net benefit, payback period in months, and a
  multi-year NPV with a discount rate and optional benefit ramp.
- **Productivity model** (`productivity.py`) — hours saved, FTE-equivalent and
  annual cost savings from a task-level time-saving and an automation/assist rate.
- **Adoption model** (`adoption.py`) — a logistic (S-curve) or staged adoption
  ramp, and an "impact realized" calculation that scales benefit by adoption.
- **Scenarios** (`scenarios.py`) — illustrative business areas (customer support,
  software engineering, document processing) wiring the models together.
- **CLI** (`cli.py`) and a single-file **GitHub Pages calculator** whose
  JavaScript mirrors the Python formulas exactly.

Everything runs **offline** on the Python standard library — no API keys, no
network, no data leaves your machine.

## Why it matters

Most AI proposals die on a vague "it'll save time" claim. The people who approve
budget want ROI, payback and a defensible NPV. This toolkit makes those numbers
**explicit, reproducible and easy to stress-test**: change an assumption, see the
decision metric move. Because the same formulas back the CLI, the Python API and
the web calculator, a number you demo in the browser is the number your tests
pin down.

## Architecture

Assumptions you control flow into three independent models; their outputs are the
metrics a sponsor decides on. The CLI and the static web calculator are two thin
surfaces over the same core.

![Architecture](docs/architecture.png)

```
inputs (assumptions) -> roi.py / productivity.py / adoption.py -> ROI %, payback, NPV, savings, FTE
                         scenarios.py combines them
surfaces: cli.py  +  docs/index.html (GitHub Pages)
```

## Demo / screenshots

![Demo](docs/demo.png)

**Live interactive calculator:** <https://santismm.github.io/ai-business-impact-calculator/>

Real CLI output (illustrative scenario, no client data):

```text
$ impact scenario customer_support
Scenario: Customer Support  [customer_support]
  AI assist for ticket drafting, summarisation and triage.
  Employees in scope   : 40
  Hours saved / year   : 10,368
  FTE-equivalent       : 5.63
  Annual cost savings  : 393,984
  Investment / recurring: 180,000 / 60,000
  ROI (3y)            : 228.3%
  Net benefit          : 821,952
  Payback period       : 6.5 months
  NPV                  : 650,569
  Avg adoption (ramp)  : 42.5%
  Adoption-adj savings : 167,443
```

```text
$ impact roi --investment 180000 --benefit 240000 --recurring 60000
ROI analysis
  Investment (upfront) : 180,000
  Recurring cost/yr    : 60,000
  Annual benefit       : 240,000
  Horizon              : 3 years @ 10.0% discount
  Net benefit          : 360,000
  ROI                  : 100.0%
  Payback period       : 12.0 months
  NPV                  : 267,633
```

## How to run

```bash
git clone https://github.com/santismm/ai-business-impact-calculator.git
cd ai-business-impact-calculator

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Worked example (ROI + productivity + adoption)
python examples/sample_case.py

# CLI
impact demo
impact roi --investment 180000 --benefit 240000 --recurring 60000
impact productivity --tasks 480 --minutes 6 --employees 40 --rate 38 --automation 0.45
impact scenario software_engineering

# Tests
pytest -q
```

The interactive calculator is just `docs/index.html` — open it directly in a
browser, or serve the `docs/` folder with any static server.

## Business use case

A team is weighing an AI assistant for customer support. They estimate ~480
tickets/agent/month, ~6 minutes saved per ticket, and that the assistant removes
~45% of that effort across 40 agents at a loaded cost of ~$38/hour, against a
$180k build and $60k/year run cost. The toolkit turns that into hours saved,
FTE-equivalent, ROI, payback, NPV and an adoption-adjusted view of year-one
savings — a one-page business case the sponsor can challenge line by line.
(All figures here are illustrative.)

## Responsible AI considerations

- **Avoid overclaiming ROI.** These are model outputs, not promises. Present a
  range, and prefer conservative assumptions when sponsoring a decision.
- **Garbage in, garbage out.** Every output is only as good as the assumptions.
  Source your minutes-saved and automation-rate figures from real measurement
  (e.g. a pilot), not optimism.
- **Keep human judgement in the loop.** Use these numbers to inform a decision,
  not to make it. Cost savings expressed as "FTE-equivalent" are a capacity
  measure, not a headcount-cut plan.
- **Frame workforce impact ethically.** Time freed up is most valuable when
  reinvested in higher-judgement work, quality and reskilling. State explicitly
  how realized capacity will be used before citing FTE figures.
- **No real data.** All scenarios ship illustrative defaults only.

## Limitations

- Deterministic point estimates — no Monte Carlo or confidence intervals (yet).
- Payback uses the steady-state (full-ramp) net annual cash flow for a clean
  headline figure; the ramp affects total benefit and NPV but not the headline
  payback number.
- A single discount rate; no inflation, tax or risk-adjusted cash-flow modelling.
- Benefits are modelled as labour-cost savings; revenue uplift, quality and risk
  benefits must be supplied as an explicit annual benefit override.
- Adoption is modelled at the cohort level, not per individual.

## Roadmap

- [ ] Monte Carlo / sensitivity ranges on key assumptions
- [ ] Per-year ramped payback and cumulative cash-flow chart
- [ ] CSV / JSON export of results
- [ ] Revenue-uplift and risk-reduction benefit types
- [ ] Side-by-side scenario comparison in the web calculator

## License

Apache-2.0 — see [LICENSE](LICENSE).

## Disclaimer

Opinions are my own. No confidential client or employer information is shared
here. All estimates are illustrative and are not financial advice.
