# API contracts (task I1)

- **Status:** Signed off by all six team members (including R3, R4 and R5) on 2026-12-15. Formal JSON Schema files and mock responses (served by the stub API, task I2) remain open.
- **Date:** 2026-12-06
- **Reminder:** WWI is synthetic and US-based. Every example value below is a placeholder shown as `<like this>` unless noted. Placeholders are not results.

## 1. How the three endpoints are used

- **`POST /ask`** is the single entry point for typed questions. The router (I3) infers the type from the question; the manager never picks it. The reply's `kind` is `sql`, `simulation`, `optimization`, `clarification` or `refusal`.
- **`POST /simulate`** and **`POST /optimize`** can also be called directly by the screens (sliders, presets, approval screen) after the router has decided. No AI is involved in those calls.
- Deterministic code does all calculations. The AI only reads the question and writes the explanation text.

## 2. Fields on every response

| Field | Meaning |
| --- | --- |
| `kind` | `sql`, `simulation`, `optimization`, `clarification`, `refusal` |
| `status` | `ok`, `running` (with `job_id`) or `error` |
| `request_id` | Ties the response to the decision log (I19) |
| `version` | Model and code version that produced it |
| `evidence` | The SQL that ran, the simulation settings, or the model card |
| `assumptions` | List of assumed values used, each labelled |
| `labels` | Each number or column tagged `observed`, `derived`, `model` or `assumed`. Stockouts, fill rate and lost sales are always `model` |
| `data_note` | Fixed text, always visible: "Synthetic WWI data; EGP costs are sourced or assumed" |

Clarification and refusal responses use the same fields, with `reason` in place of results.

## 3. Two layers in every answer

**Manager view (shown by default):** `headline`, `key_numbers` (each with a plain label and unit), `explanation`, `definitions` (business terms in plain words), the chart, and `data_note`.

**Technical view (behind a "Show how this was calculated" toggle):** the SQL, column labels, checks, settings, percentiles, assumptions and version.

All AI-written manager text (`headline`, `key_numbers`, `explanation`) goes through the numeric answer checker (D8). A number that fails is flagged, not shown as fact.

## 4. `kind: sql` (look-back question)

Extra fields: `question`, `sql`, `columns` (name, type, label `observed` or `derived`), `rows`, `row_count`, `truncated`, `chart` (type and which columns go on each axis), `insight`, `checks` (each number in the text and whether it matched the data).

Questions about stockouts, fill rate or lost sales are simulation-only. They return `kind: clarification` offering a simulation.

Example (SQL not yet run; numbers are from the reconciliation in `docs/d2-load-report.md`):

```json
{
  "kind": "sql", "status": "ok",
  "manager_view": {
    "headline": "About 6% of delivered orders arrived late.",
    "key_numbers": [{"label": "Late orders", "value": 4470, "unit": "orders"},
                    {"label": "Delivered orders", "value": 70426, "unit": "orders"}],
    "definitions": {"late order": "Confirmed delivery date is after the expected delivery date."}
  },
  "technical_view": {
    "sql": "<validated SELECT using core.v_delivery_performance>",
    "columns": [{"name": "late_orders", "label": "derived"}],
    "checks": [{"claim": "4,470 of 70,426", "matched": true}]
  },
  "data_note": "Synthetic WWI data; EGP costs are sourced or assumed"
}
```

## 5. `kind: simulation` (`/simulate`)

Technical view fields:
- `parameters`: `demand_multiplier`, `lead_time_multiplier`, `reorder_point`, `order_quantity`, `safety_stock`, `safety_net`. Any value the system changed is listed under `adjusted` with original and new value. Clamp-or-reject rules: **TBD (G2)**.
- `mode`: `policy`, `plan` or `plan_safety_net`.
- `horizon_days`, `run_count`, `seed`, `scenario` (preset name or empty).
- `results`: one entry per product; each metric has `p5`, `p50`, `p95`, all labelled `model`. Metric names and definitions: **TBD (T8)**.
- `baseline`: the same metrics for the current policy (an assumption, labelled as such).

Placeholder example:

```json
{"kind": "simulation", "status": "ok", "mode": "policy", "horizon_days": "<n>", "run_count": "<n>",
 "results": [{"stock_item_id": 191, "metrics": {"<metric_name>": {"p5": "<x>", "p50": "<x>", "p95": "<x>", "label": "model"}}}]}
```

## 6. `kind: optimization` (`/optimize`), two steps

**Step 1: propose.** Response: `spec` (the structured request from the tested catalog), `model_card` (plain-words description: objective, limits, units, which values are sourced and which assumed), `status: awaiting_approval`. Nothing is solved yet.

**Step 2: after the manager approves.** Response: `plan` (schedule per product: order days and quantities), `binding_constraints` (which limits hold the plan back, with the effect of relaxing each), `twin_validation` (strict 1,000-run test; safety-net result beside it if that flag was on), `tradeoff_curve` (cost against service level), `approval` (decision, who, when).

**Infeasible request:** `infeasibility` names the clashing limits instead of a plan. Nothing is relaxed silently.

Manager view: the plan in plain terms, its cost in EGP with a "sourced" or "assumed" label, how often the plan ran out of stock in the test, and what is limiting it.

## 7. Request bodies (proposed, to confirm)

- `/ask`: `question` (text), optional `conversation_id`.
- `/simulate`: `parameters`, `mode`, optional `scenario`, optional `plan_id`.
- `/optimize`: `step` (`propose` or `solve`), `spec` or `approved_spec_id`.

## 8. Running jobs

If a simulation or solve is slow, the response is `status: running` with a `job_id`; the screen checks back. Timing is unmeasured and will be tested once T6 and O4 exist.

## 9. Open items (do not guess)

- Metric names and definitions, including fill rate (T8).
- Parameter bounds and clamp-or-reject rules (G2).
- Error codes and their wording.
- Final request bodies.
- Formal JSON Schema files and stub mock responses (after sign-off; I2).
- Sign-off by R3, R4 and R5 (completed 2026-12-15).
