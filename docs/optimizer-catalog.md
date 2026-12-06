# Optimizer catalog: objectives and constraint modules (task O1)

- **Status:** Draft. Becomes Accepted when agreed with R4, R6 and R2 (roles to be assigned). The card also requires bounds for every module; they are **TBD** (see section 6), so the task is not done yet.
- **Date:** 2026-12-06
- **Scope:** proof of concept. Each module is kept simple. Anything fancier goes on a later list.
- **Reminder:** WWI is synthetic and US-based. EGP values are sourced or assumed, labelled with source and date (see `docs/data-and-assumptions.md`).

## 1. Rules

- The optimizer is built only from this catalog. The AI picks entries from it and fills in values; it never writes solver code or invents a new objective or limit.
- Every selection and value is validated in code. A request that needs something outside the catalog gets a clarification or refusal, never a guess.
- The manager sees a model card before anything is solved, and approves it. The model card lists **every** limit as **applied** or **not considered**.
- Every proposed plan is tested in the twin in strict plan mode (1,000 runs) before it is recommended.

## 2. Conventions

- Money in **EGP**. Quantities in **units** (not outers). Time in **days**.
- The optimizer uses **daily time steps**, matching the simulator. Period-based limits (budget, maximum ordering frequency) are counted per **week starting on Sunday**.

## 3. Goals (two)

| Goal | In words |
| --- | --- |
| **Minimize total cost** | Purchasing cost + holding cost + ordering cost + the cost of lost sales |
| **Maximize expected margin** | Margin earned on expected sales, minus holding and ordering costs. Lost sales reduce the margin automatically, so **no extra penalty** is added |

**Pricing a lost sale (decision):** a lost sale is charged at the **lost margin per unit** (selling price minus unit purchase cost), not the full revenue. Never both, to avoid double counting.

## 4. Constraint modules (six)

| Module | Always on? | Inputs (units) | Where values come from | Needs yes/no variables |
| --- | --- | --- | --- | --- |
| Stock balance with lead times | **Yes** | Forecast demand per day (units/day), lead time (days), opening stock (units), units per outer | Demand and lead time: derived (T1, T2). Opening stock: assumed. Units per outer: data column | No |
| Purchasing budget per week | Optional | Weekly budget (EGP/week), purchase cost per unit (EGP/unit) | Manager's statement or labelled assumption (G6) | No |
| Storage capacity | Optional | Maximum units on hand (units) | Manager's statement or labelled assumption | No |
| Supplier minimum order with fixed ordering cost | Optional | Minimum units per order (units), fixed cost per order (EGP/order) | Manager's statement or labelled assumption | Yes |
| Maximum ordering frequency | Optional | Most orders per week (count/week) | Manager's statement or labelled assumption | Yes |
| Service target | Optional | Most lost sales allowed, as a share of forecast demand (%) | Manager's statement | No |

Notes:
- Storage is counted in units only, because the schema has no volume or weight columns.
- The three modules marked "Yes" make the model a MILP rather than an LP. This is in scope for O4.
- The service target works on **expected** lost sales inside the optimizer. The strict twin test shows what happens under uncertainty.

## 5. Goal inputs

Holding cost, ordering cost, purchase cost and margin per unit, all in EGP, from the Egyptian cost register (G6), each marked sourced or assumed.

## 6. Bounds

**TBD for every input.** They come from the cost register (G6) and the parameter bounds document (G2). Do not fill them with guesses.

## 7. Open items (do not guess)

- Bounds and units checks for every input (G2, G6).
- Which lead-time value the deterministic model uses (average or a high percentile) (O4).
- The deterministic model plans on expected demand, so it does not account for randomness itself. The strict twin test shows the effect. The scenario-based model (O6) is the fix if it stays in scope.
- Exact wording of each model-card line.
- Agreement by R4, R6 and R2.
