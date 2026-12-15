# ADR-002: Evaluation thresholds and how they are decided

- **Status:** Accepted (confirmed by all six team members on 2026-12-15).
- **Date:** 2026-11-28

## Context

Three evaluation measures had no agreed definition: calibration error, optimizer stability and task-time reduction. The team decides them jointly, with AI help. Supervisor approval is not part of the process (team statement, 2026-11-28).

The other four draft targets in `docs/supervisor-review-v3.md` (SQL accuracy, router accuracy, extraction accuracy, p5-p95 coverage) were also confirmed by all six team members on 2026-12-15.

The data is synthetic (WWI). These thresholds show that the method works, not accuracy on real business data.

## Decision

**Rule for empty values.** Every TBD below is filled in, and dated, in this file before the system's results are scored against it.

| Measure | How it is measured | TBD |
| --- | --- | --- |
| Calibration error | Weekly demand WAPE on the held-out final 30% (split 2015-05-23, 54 test weeks), per product and overall. The forecast must beat the training-period weekly mean per product (baseline fitted on the first 70% only). | Margin by which it must win. Set after the baseline WAPE is computed (T1) and before the forecast is scored. |
| Optimizer stability | 1) Impossible requests return an infeasibility report naming the conflicting limits (O5). 2) Repeatability (provisional): same inputs, seed, solver settings and software versions on the same machine give an identical plan and objective value; across machines or versions the objective must match within a tolerance, and the plan may differ only if equally optimal. 3) Sensitivity: when one input is nudged slightly, the plan itself (order quantities per product per week) must not move more than a limit proportional to the nudge. | Repeatability tolerance (set after a same-seed test on two members' machines once O4 exists). Nudge size (smaller than the ±20% in T10/O9). Proportionality limit. |
| Task-time reduction | The tool must be a set percentage faster than the average old-way time of the measured people, on the same questions (baseline from P6). | The percentage. Set after the P6 baseline times exist. |

## Consequences

Thresholds cannot be picked after seeing results. Each TBD has a named point at which it gets filled in. The repeatability rule is provisional and can be tightened after testing.

Documents that still mention supervisor approval and should be updated separately: `PROJECT_CONTEXT.md`, `docs/supervisor-review-v3.md`, `docs/decisions/ADR-001-project-boundaries.md`.

Related Trello cards: P1, P14, T1, T7, O5, O7, O11, P5, P6, P7, P16.

## Confirmation

Confirmed by all six team members on 2026-12-15 (individual role-to-name mapping TBD in P3).

| Role | Name | Date | Confirmed |
| --- | --- | --- | --- |
| R1 | Seif | 2026-12-15 | Yes |
| R2 | Hana Mansour | 2026-12-15 | Yes |
| R3 | TBD | 2026-12-15 | Yes |
| R4 | TBD | 2026-12-15 | Yes |
| R5 | TBD | 2026-12-15 | Yes |
| R6 | TBD | 2026-12-15 | Yes |
