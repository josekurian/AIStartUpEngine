# AI Automation ROI Calculator Framework

## Purpose

Estimate whether an Oracle AI automation assessment or pilot has a credible business case before implementation.

## Required Inputs

| Input | Description |
| --- | --- |
| Process name | Workflow being evaluated. |
| Users affected | Number of employees or customers who use the process. |
| Monthly volume | Transactions, questions, documents, or requests per month. |
| Current handling time | Average minutes per item today. |
| Target handling time | Expected minutes per item after automation. |
| Fully loaded hourly cost | Labor cost for the team performing the work. |
| Error or rework rate | Percent of work that requires correction. |
| Cost per error | Estimated cost of each error or rework event. |
| Pilot cost | Expected implementation cost. |
| Monthly operating cost | Hosting, model, support, and monitoring costs. |

## Core Formulas

Monthly hours saved:

```text
monthly_volume * (current_minutes - target_minutes) / 60
```

Monthly labor savings:

```text
monthly_hours_saved * fully_loaded_hourly_cost
```

Monthly rework savings:

```text
monthly_volume * error_rate_reduction * cost_per_error
```

Monthly gross benefit:

```text
monthly_labor_savings + monthly_rework_savings
```

Monthly net benefit:

```text
monthly_gross_benefit - monthly_operating_cost
```

Payback period in months:

```text
pilot_cost / monthly_net_benefit
```

First-year ROI:

```text
((monthly_net_benefit * 12) - pilot_cost) / pilot_cost
```

## Qualification Thresholds

- Strong pilot: payback under 9 months and clear executive owner.
- Acceptable pilot: payback under 12 months and strong strategic value.
- Defer: unclear baseline, inaccessible data, or high-risk transaction execution without mature controls.

## Example Workflow

Finance policy and invoice inquiry support:

- Monthly volume: 2,000 inquiries.
- Current handling time: 12 minutes.
- Target handling time: 4 minutes.
- Fully loaded hourly cost: $75.
- Monthly hours saved: 267.
- Monthly labor savings: $20,025.

This workflow is a strong assessment candidate if approved source documents and finance demo data are available.
