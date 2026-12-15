# Data Dictionary (`core` Schema)

**Task:** D3  
**Source of truth:** `backend/sql/schema.sql` and `backend/scripts/migrate_wwi_to_postgres.py` (row counts verified in `docs/d2-load-report.md`).

> **Scope note:** This data dictionary documents the `core` schema only (10 base tables and 4 derived views), which is the only schema readable by the SQL assistant (via the `ask_ro` role and the allowlist in `backend/src/ask_simulate/sql/allowlist.py`). Other schemas (`staging`, `assumptions`, `meta`, and `app`) exist in PostgreSQL for validation, labelled assumptions, provenance/settings, and future application logs, and are not readable by the SQL assistant.

## Important dataset and interpretation rules

- **Synthetic US-based data:** All base tables in `core` are migrated from Microsoft Wide World Importers (WWI), a synthetic, US-based wholesale/importer sample database (invoice dates `2013-01-01` to `2016-05-31`).
- **Simulation-only metrics:** Stockouts, fill rate, and lost sales are **not** observed in `core`; they are simulation-only outputs. Historical stock levels cannot be rebuilt from WWI.
- **Observed vs stored lead times:** Observed supplier lead times come from `core.v_lead_times`. Do **not** treat `core.products.nominal_lead_time_days` as an observed lead time; it is flagged `stored_not_observed` in the allowlist and kept only for the 14-day stress scenario.
- **Units vs outers:** Purchase order quantities (`ordered_outers`, `received_outers`) are in **outers**, not units. Multiply by `core.products.units_per_outer` before comparing with sales `quantity` (which is in units).
- **Many-to-many stock groups:** A product can belong to multiple rows in `core.product_stock_groups`. Summing sales or counts across stock groups can double count items; exact aggregation rules belong in the semantic layer (D4).
- **Weekly grain:** `core.v_weekly_demand` buckets weeks starting on **Sunday** (team decision, matching Egypt and the D1 spike test).
- **Currency of WWI price/profit columns:** Exact currency metadata in WWI is **TBD** (WWI is US-based synthetic data; Egyptian EGP cost inputs live in the `assumptions` schema, not `core`).

## Column classification legend

| Label | Meaning |
| --- | --- |
| `observed (synthetic WWI data)` | Loaded directly from WWI source tables in `migrate_wwi_to_postgres.py`. Synthetic sample data, not real operational records. |
| `derived` | Computed in PostgreSQL views or assigned by project migration logic (such as `is_modelled`). |
| `stored-not-observed` | Stored reference value in WWI that does not represent observed historical outcomes (used only for `core.products.nominal_lead_time_days`). |

---

## Base Tables (`core`)

### 1. `core.suppliers` (13 rows)

Source: `Purchasing.Suppliers`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `supplier_id` | `integer` | NOT NULL, PK | `Purchasing.Suppliers.SupplierID` | `observed (synthetic WWI data)` | Unique supplier identifier. Supplier `7` (Litware, Inc.) supplies all modelled products. |
| `supplier_name` | `text` | NOT NULL | `Purchasing.Suppliers.SupplierName` | `observed (synthetic WWI data)` | Supplier display name. |

### 2. `core.stock_groups` (10 rows)

Source: `Warehouse.StockGroups`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `stock_group_id` | `integer` | NOT NULL, PK | `Warehouse.StockGroups.StockGroupID` | `observed (synthetic WWI data)` | Unique stock group identifier. |
| `stock_group_name` | `text` | NOT NULL | `Warehouse.StockGroups.StockGroupName` | `observed (synthetic WWI data)` | Stock group name (D1 selected group: `Packaging Materials`). |

### 3. `core.products` (227 rows)

Source: `Warehouse.StockItems` (plus `is_modelled` set during migration)

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `stock_item_id` | `integer` | NOT NULL, PK | `Warehouse.StockItems.StockItemID` | `observed (synthetic WWI data)` | Unique product identifier. |
| `product_name` | `text` | NOT NULL | `Warehouse.StockItems.StockItemName` | `observed (synthetic WWI data)` | Product display name. |
| `supplier_id` | `integer` | NOT NULL, FK -> `core.suppliers(supplier_id)` | `Warehouse.StockItems.SupplierID` | `observed (synthetic WWI data)` | Primary supplier for the product. |
| `unit_price` | `numeric(18,2)` | NOT NULL | `Warehouse.StockItems.UnitPrice` | `observed (synthetic WWI data)` | Stored catalog or planned value, not an outcome. Currency/tax basis: TBD. |
| `recommended_retail_price` | `numeric(18,2)` | NULL | `Warehouse.StockItems.RecommendedRetailPrice` | `observed (synthetic WWI data)` | Stored catalog or planned value, not an outcome. Currency/tax basis: TBD. |
| `units_per_outer` | `integer` | NOT NULL | `Warehouse.StockItems.QuantityPerOuter` | `observed (synthetic WWI data)` | Number of individual units per outer pack; used to convert purchase `outers` to units. |
| `nominal_lead_time_days` | `integer` | NULL | `Warehouse.StockItems.LeadTimeDays` | `stored-not-observed` | Flagged `stored_not_observed` in `allowlist.py`. Stored WWI value kept for the 14-day stress scenario; **observed lead times come from `core.v_lead_times`**. |
| `is_modelled` | `boolean` | NOT NULL, DEFAULT `false` | Set by `migrate_wwi_to_postgres.py` | `derived` | Project flag set in D1: `true` for the top 5 products by units sold in Packaging Materials (`191`, `177`, `199`, `184`, `193`), `false` for all other products. |

### 4. `core.product_stock_groups` (442 rows)

Source: `Warehouse.StockItemStockGroups`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `stock_item_id` | `integer` | NOT NULL, PK, FK -> `core.products(stock_item_id)` | `Warehouse.StockItemStockGroups.StockItemID` | `observed (synthetic WWI data)` | Product identifier. Items can map to multiple stock groups; summing by group can double count. |
| `stock_group_id` | `integer` | NOT NULL, PK, FK -> `core.stock_groups(stock_group_id)` | `Warehouse.StockItemStockGroups.StockGroupID` | `observed (synthetic WWI data)` | Stock group identifier. |

### 5. `core.customers` (663 rows)

Source: `Sales.Customers` left-joined with `Sales.CustomerCategories`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `customer_id` | `integer` | NOT NULL, PK | `Sales.Customers.CustomerID` | `observed (synthetic WWI data)` | Unique customer identifier (synthetic wholesale/retail accounts; no real personal data). |
| `customer_name` | `text` | NOT NULL | `Sales.Customers.CustomerName` | `observed (synthetic WWI data)` | Synthetic customer name. |
| `customer_category` | `text` | NULL | `Sales.CustomerCategories.CustomerCategoryName` | `observed (synthetic WWI data)` | Customer category label from `LEFT JOIN Sales.CustomerCategories`. Full category list/business definitions: TBD. |

### 6. `core.sales_orders` (73,595 rows)

Source: `Sales.Orders`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `order_id` | `integer` | NOT NULL, PK | `Sales.Orders.OrderID` | `observed (synthetic WWI data)` | Unique sales order identifier. |
| `customer_id` | `integer` | NOT NULL, FK -> `core.customers(customer_id)` | `Sales.Orders.CustomerID` | `observed (synthetic WWI data)` | Customer who placed the order. |
| `order_date` | `date` | NOT NULL | `Sales.Orders.OrderDate` | `observed (synthetic WWI data)` | Date the sales order was placed. |
| `expected_delivery_date` | `date` | NULL | `Sales.Orders.ExpectedDeliveryDate` | `observed (synthetic WWI data)` | Stored catalog or planned value, not an outcome. Used with `core.invoices.confirmed_delivery_time` in `core.v_delivery_performance`. |

### 7. `core.invoices` (70,510 rows)

Source: `Sales.Invoices`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `invoice_id` | `integer` | NOT NULL, PK | `Sales.Invoices.InvoiceID` | `observed (synthetic WWI data)` | Unique invoice identifier. |
| `order_id` | `integer` | NULL, FK -> `core.sales_orders(order_id)` | `Sales.Invoices.OrderID` | `observed (synthetic WWI data)` | Linked sales order identifier. Nullability reason if any rows are NULL: TBD. |
| `customer_id` | `integer` | NOT NULL, FK -> `core.customers(customer_id)` | `Sales.Invoices.CustomerID` | `observed (synthetic WWI data)` | Invoiced customer identifier. |
| `invoice_date` | `date` | NOT NULL | `Sales.Invoices.InvoiceDate` | `observed (synthetic WWI data)` | Invoice date (`2013-01-01` to `2016-05-31`); used as `demand_date` in `core.v_daily_demand`. |
| `confirmed_delivery_time` | `timestamp` | NULL | `Sales.Invoices.ConfirmedDeliveryTime` | `observed (synthetic WWI data)` | Delivery confirmation timestamp (populated on 70,426 of 70,510 invoices). Timezone semantics in WWI: TBD. |

### 8. `core.invoice_lines` (228,265 rows)

Source: `Sales.InvoiceLines`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `invoice_line_id` | `integer` | NOT NULL, PK | `Sales.InvoiceLines.InvoiceLineID` | `observed (synthetic WWI data)` | Unique invoice line identifier. |
| `invoice_id` | `integer` | NOT NULL, FK -> `core.invoices(invoice_id)` | `Sales.InvoiceLines.InvoiceID` | `observed (synthetic WWI data)` | Parent invoice identifier. |
| `stock_item_id` | `integer` | NOT NULL, FK -> `core.products(stock_item_id)` | `Sales.InvoiceLines.StockItemID` | `observed (synthetic WWI data)` | Sold product identifier. |
| `quantity` | `integer` | NOT NULL | `Sales.InvoiceLines.Quantity` | `observed (synthetic WWI data)` | Units sold on the invoice line (the project's demand signal). |
| `unit_price` | `numeric(18,2)` | NOT NULL | `Sales.InvoiceLines.UnitPrice` | `observed (synthetic WWI data)` | Invoiced unit price on the line. Currency/tax/discount rules: TBD. |
| `line_profit` | `numeric(18,2)` | NULL | `Sales.InvoiceLines.LineProfit` | `observed (synthetic WWI data)` | WWI-supplied line profit figure. Exact internal WWI cost formula: TBD. |

### 9. `core.purchase_orders` (2,074 rows)

Source: `Purchasing.PurchaseOrders`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `purchase_order_id` | `integer` | NOT NULL, PK | `Purchasing.PurchaseOrders.PurchaseOrderID` | `observed (synthetic WWI data)` | Unique purchase order identifier. Note: WWI purchase orders were generated independently of sales (D1). |
| `supplier_id` | `integer` | NOT NULL, FK -> `core.suppliers(supplier_id)` | `Purchasing.PurchaseOrders.SupplierID` | `observed (synthetic WWI data)` | Supplier identifier. |
| `order_date` | `date` | NOT NULL | `Purchasing.PurchaseOrders.OrderDate` | `observed (synthetic WWI data)` | Date the purchase order was placed. |
| `expected_delivery_date` | `date` | NULL | `Purchasing.PurchaseOrders.ExpectedDeliveryDate` | `observed (synthetic WWI data)` | Stored catalog or planned value, not an outcome. |

### 10. `core.purchase_order_lines` (8,367 rows)

Source: `Purchasing.PurchaseOrderLines`

| Column | Type | Nullable / Key | WWI Source | Classification | Notes |
| --- | --- | --- | --- | --- | --- |
| `purchase_order_line_id` | `integer` | NOT NULL, PK | `Purchasing.PurchaseOrderLines.PurchaseOrderLineID` | `observed (synthetic WWI data)` | Unique purchase order line identifier. |
| `purchase_order_id` | `integer` | NOT NULL, FK -> `core.purchase_orders(purchase_order_id)` | `Purchasing.PurchaseOrderLines.PurchaseOrderID` | `observed (synthetic WWI data)` | Parent purchase order identifier. |
| `stock_item_id` | `integer` | NOT NULL, FK -> `core.products(stock_item_id)` | `Purchasing.PurchaseOrderLines.StockItemID` | `observed (synthetic WWI data)` | Ordered product identifier. |
| `ordered_outers` | `integer` | NOT NULL | `Purchasing.PurchaseOrderLines.OrderedOuters` | `observed (synthetic WWI data)` | Quantity ordered in **outers**; multiply by `core.products.units_per_outer` for units. |
| `received_outers` | `integer` | NULL | `Purchasing.PurchaseOrderLines.ReceivedOuters` | `observed (synthetic WWI data)` | Quantity received in **outers**; multiply by `core.products.units_per_outer` for units. Exact meaning when NULL (open/unreceived vs missing): TBD. |
| `last_receipt_date` | `date` | NULL | `Purchasing.PurchaseOrderLines.LastReceiptDate` | `observed (synthetic WWI data)` | Last receipt date recorded for the line; used in `core.v_lead_times` when NOT NULL. |
| `expected_unit_price_per_outer` | `numeric(18,2)` | NULL | `Purchasing.PurchaseOrderLines.ExpectedUnitPricePerOuter` | `observed (synthetic WWI data)` | Stored catalog or planned value, not an outcome. Unit is per outer; currency/tax basis: TBD. |

---

## Derived Views (`core`)

All four views are defined in `backend/sql/schema.sql` and labelled `derived` in `meta.data_provenance`.

### 11. `core.v_daily_demand`

Definition: Joins `core.invoice_lines` (`il`) to `core.invoices` (`i`) on `invoice_id` and groups by `il.stock_item_id, i.invoice_date`.

| Column | Type | Formula / Source | Classification | Notes |
| --- | --- | --- | --- | --- |
| `stock_item_id` | `integer` | `il.stock_item_id` | `observed (synthetic WWI data)` | Product identifier (grouping key). |
| `demand_date` | `date` | `i.invoice_date` | `observed (synthetic WWI data)` | Invoice date (grouping key). |
| `units_sold` | `bigint` | `SUM(il.quantity)` | `derived` | Total units invoiced for the product on `demand_date`. Days with zero sales have no row in this view. |

### 12. `core.v_weekly_demand`

Definition: Groups `core.v_daily_demand` by `stock_item_id` and Sunday week start.

| Column | Type | Formula / Source | Classification | Notes |
| --- | --- | --- | --- | --- |
| `stock_item_id` | `integer` | `v_daily_demand.stock_item_id` | `observed (synthetic WWI data)` | Product identifier (grouping key). |
| `week_start` | `date` | `demand_date - EXTRACT(DOW FROM demand_date)::int` | `derived` | Sunday start date of the week (`EXTRACT(DOW)` returns `0` for Sunday). |
| `units_sold` | `numeric` / `bigint` (exact PG sum-of-bigint type: `numeric`) | `SUM(units_sold)` | `derived` | Total units invoiced for the product in the Sunday-start week. Weeks with zero sales have no row in this view. |

### 13. `core.v_lead_times`

Definition: Joins `core.purchase_order_lines` (`pol`) to `core.purchase_orders` (`po`) on `purchase_order_id`, filtered to `pol.last_receipt_date IS NOT NULL`.

| Column | Type | Formula / Source | Classification | Notes |
| --- | --- | --- | --- | --- |
| `purchase_order_line_id` | `integer` | `pol.purchase_order_line_id` | `observed (synthetic WWI data)` | Purchase order line identifier. |
| `supplier_id` | `integer` | `po.supplier_id` | `observed (synthetic WWI data)` | Supplier identifier. For modelled products, lead times are pooled at supplier `7` (2,474 lines; min 1, avg 1.43, max 3 days). |
| `stock_item_id` | `integer` | `pol.stock_item_id` | `observed (synthetic WWI data)` | Product identifier. |
| `order_date` | `date` | `po.order_date` | `observed (synthetic WWI data)` | Purchase order date. |
| `last_receipt_date` | `date` | `pol.last_receipt_date` | `observed (synthetic WWI data)` | Receipt date (guaranteed NOT NULL by view filter). |
| `lead_time_days` | `integer` | `pol.last_receipt_date - po.order_date` | `derived` | **Observed** supplier lead time in whole days. Use this view — not `core.products.nominal_lead_time_days` — for observed lead-time questions. |

### 14. `core.v_delivery_performance`

Definition: Joins `core.sales_orders` (`o`) to `core.invoices` (`i`) on `i.order_id = o.order_id`, filtered to `i.confirmed_delivery_time IS NOT NULL`.

| Column | Type | Formula / Source | Classification | Notes |
| --- | --- | --- | --- | --- |
| `order_id` | `integer` | `o.order_id` | `observed (synthetic WWI data)` | Sales order identifier. |
| `customer_id` | `integer` | `o.customer_id` | `observed (synthetic WWI data)` | Customer identifier. |
| `order_date` | `date` | `o.order_date` | `observed (synthetic WWI data)` | Sales order date. |
| `expected_delivery_date` | `date` | `o.expected_delivery_date` | `observed (synthetic WWI data)` | Stored catalog or planned value, not an outcome. |
| `confirmed_delivery_date` | `date` | `i.confirmed_delivery_time::date` | `derived` | Date portion of `confirmed_delivery_time` (guaranteed NOT NULL by view filter; 70,426 rows). |
| `days_late` | `integer` | `i.confirmed_delivery_time::date - o.expected_delivery_date` | `derived` | Whole days between confirmed delivery date and expected delivery date (positive = late; 0 or negative = on time or early). NULL if `expected_delivery_date` is NULL. |
| `is_late` | `boolean` | `i.confirmed_delivery_time::date > o.expected_delivery_date` | `derived` | `true` when confirmed delivery date is strictly after `expected_delivery_date` (4,470 of 70,426 delivered orders in D2 load report). |
