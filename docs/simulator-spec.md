# Simulator specification (task T3)

- **Status:** Accepted (confirmed by all six team members, including R5 and R2, on 2026-12-15). Open items in section 8 remain TBD until their linked tasks are completed.
- **Date:** 2026-12-06
- **Reminder:** WWI is synthetic and US-based. Results show that the method works, not accuracy on a real business.

## 1. Purpose

The simulator (the "digital twin") runs one stock group's replenishment process forward in time, many times with random demand and delivery times, and reports ranges (percentiles), not single numbers. It has three modes: policy, plan and plan with safety net.

## 2. Scope and starting point

- One stock group (Packaging Materials), five products: 191, 177, 199, 184, 193 (reserve: 204). One replenishment process.
- **Starting stock is an assumed opening stock, labelled "assumed"** (decision: follow D1, which found that past stock cannot be rebuilt). Values live in `assumptions.opening_stock` with a rationale. How the value is chosen: **TBD** after the demand data is seen (D11).
- **Horizon:** 90 days by default, **provisional**. A training-data-only experiment (30, 60, 90 and 120 days; checks: does the answer settle, enough reorders, forecast error by distance, fits the 14-day stress case) confirms or changes it. The result is recorded before the held-out test (T7).

## 3. Daily loop (same in every mode)

Each simulated day, in this order:

1. **Deliveries arrive.** Orders due today are added to shelf stock.
2. **Customers buy.** Demand for the day is drawn at random. Demand above shelf stock is a **lost sale** (customers buy elsewhere; nothing is carried over). Backorders are a stretch switch only (T16).
3. **Evening: orders are placed** according to the mode (section 4). An order placed on day d with lead time L days arrives on the morning of day d + L. Lead times are whole days.

Demand comes from the forecast fitted on the first 70% of history (T1), scaled by `demand_multiplier`. Lead time comes from the supplier-level distribution (T2; supplier 7, Litware, Inc.), scaled by `lead_time_multiplier`. Rounding of scaled lead times to whole days: **TBD** (G2).

## 4. Modes

**Policy mode.** Each evening, inventory position = shelf stock + stock already on order. If it is at or below the effective reorder point (`reorder_point + safety_stock`), place **one** order of `order_quantity` units. Never more than one order per day. `order_quantity` is in units; whether it must be a whole number of outers: **TBD** (G2).

**Plan mode.** The optimizer's plan is a schedule: for each product, the days and quantities to order. The simulator places the planned orders exactly as given, on the evening of the planned day, and **adds nothing**. Only demand and delivery times vary between runs. Every proposed plan must be tested in this mode (1,000 runs, task O7).

**Plan with safety net (optional, proposed).** Plan mode plus the policy rule each evening: after placing the planned orders, if inventory position is at or below the effective reorder point, place one extra order of `order_quantity`. Controlled by a flag `safety_net`, **off by default**. Rules: the required test of every plan (O7) always uses the strict version (flag off); the strict result is always shown beside the safety-net result; the mode is labelled on screen. This is the first item in the cut order. R4, R5 and R2 must confirm it, because it touches the formats in I1 and O8.

## 5. Parameters

Five parameters: `demand_multiplier`, `lead_time_multiplier`, `reorder_point`, `order_quantity`, `safety_stock`. Bounds and clamp-or-reject rules: **TBD** (G2). Plus the proposed `safety_net` flag (on/off).

## 6. What is observed, derived, assumed or modelled

| Item | Label |
| --- | --- |
| Past sales and past supplier lead times (WWI) | Observed (synthetic) |
| Fitted demand and lead-time distributions | Derived |
| Opening stock | Assumed |
| "Current policy" baseline | Assumed |
| Stockouts, lost sales, fill rate | Simulation output only (not observed) |
| Costs in EGP | Sourced or assumed, with source and date |

## 7. Repeatability

Simulation tests use fixed seeds. Expected values in core unit tests are calculated by hand by a human (T5).

## 8. Open items (do not guess)

- How the opening stock value is chosen (after D11).
- Rounding of scaled lead times; whole outers for `order_quantity` (G2).
- Whether products share a delivery-time draw when ordered on the same day, and whether product demands are independent.
- Exact output fields and metric definitions, including how fill rate is calculated (T8).
- Final horizon (training-data experiment).
- Confirmation of `safety_net` by R4, R5 and R2.
