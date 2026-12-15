"""Read-only SQL allowlist for the SQL assistant (task D3).

Derived directly from ``backend/sql/schema.sql``. Only the ``core`` schema
(10 base tables and 4 derived views) is readable by the SQL assistant.
The ``staging``, ``assumptions``, ``meta``, and ``app`` schemas are excluded.

This module provides the allowlist data and simple lookup helpers only.
SQL parsing and query validation live in task D6.
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

ALLOWED_SCHEMA: str = "core"
EXCLUDED_SCHEMAS: frozenset[str] = frozenset({"staging", "assumptions", "meta", "app"})

STORED_NOT_OBSERVED_FLAG: str = "stored_not_observed"

_CORE_TABLES: dict[str, frozenset[str]] = {
    "core.suppliers": frozenset(
        {
            "supplier_id",
            "supplier_name",
        }
    ),
    "core.stock_groups": frozenset(
        {
            "stock_group_id",
            "stock_group_name",
        }
    ),
    "core.products": frozenset(
        {
            "stock_item_id",
            "product_name",
            "supplier_id",
            "unit_price",
            "recommended_retail_price",
            "units_per_outer",
            "nominal_lead_time_days",
            "is_modelled",
        }
    ),
    "core.product_stock_groups": frozenset(
        {
            "stock_item_id",
            "stock_group_id",
        }
    ),
    "core.customers": frozenset(
        {
            "customer_id",
            "customer_name",
            "customer_category",
        }
    ),
    "core.sales_orders": frozenset(
        {
            "order_id",
            "customer_id",
            "order_date",
            "expected_delivery_date",
        }
    ),
    "core.invoices": frozenset(
        {
            "invoice_id",
            "order_id",
            "customer_id",
            "invoice_date",
            "confirmed_delivery_time",
        }
    ),
    "core.invoice_lines": frozenset(
        {
            "invoice_line_id",
            "invoice_id",
            "stock_item_id",
            "quantity",
            "unit_price",
            "line_profit",
        }
    ),
    "core.purchase_orders": frozenset(
        {
            "purchase_order_id",
            "supplier_id",
            "order_date",
            "expected_delivery_date",
        }
    ),
    "core.purchase_order_lines": frozenset(
        {
            "purchase_order_line_id",
            "purchase_order_id",
            "stock_item_id",
            "ordered_outers",
            "received_outers",
            "last_receipt_date",
            "expected_unit_price_per_outer",
        }
    ),
}

_CORE_VIEWS: dict[str, frozenset[str]] = {
    "core.v_daily_demand": frozenset(
        {
            "stock_item_id",
            "demand_date",
            "units_sold",
        }
    ),
    "core.v_weekly_demand": frozenset(
        {
            "stock_item_id",
            "week_start",
            "units_sold",
        }
    ),
    "core.v_lead_times": frozenset(
        {
            "purchase_order_line_id",
            "supplier_id",
            "stock_item_id",
            "order_date",
            "last_receipt_date",
            "lead_time_days",
        }
    ),
    "core.v_delivery_performance": frozenset(
        {
            "order_id",
            "customer_id",
            "order_date",
            "expected_delivery_date",
            "confirmed_delivery_date",
            "days_late",
            "is_late",
        }
    ),
}

ALLOWED_TABLES: frozenset[str] = frozenset(_CORE_TABLES.keys())
ALLOWED_VIEWS: frozenset[str] = frozenset(_CORE_VIEWS.keys())

ALLOWED_RELATIONS: Mapping[str, frozenset[str]] = MappingProxyType(
    {**_CORE_TABLES, **_CORE_VIEWS}
)

# Column-level flags for downstream layers (D4 semantic layer / D6 SQL validator).
COLUMN_FLAGS: Mapping[tuple[str, str], frozenset[str]] = MappingProxyType(
    {
        ("core.products", "nominal_lead_time_days"): frozenset({STORED_NOT_OBSERVED_FLAG}),
    }
)


def is_schema_allowed(schema: str) -> bool:
    """Return True only for the allowed ``core`` schema."""
    return schema.strip().lower() == ALLOWED_SCHEMA


def is_relation_allowed(qualified_relation: str) -> bool:
    """Return True if ``schema.table`` or ``schema.view`` is in the allowlist."""
    return qualified_relation.strip().lower() in ALLOWED_RELATIONS


def is_column_allowed(qualified_relation: str, column: str) -> bool:
    """Return True if ``column`` is allowlisted on ``qualified_relation``."""
    columns = ALLOWED_RELATIONS.get(qualified_relation.strip().lower())
    if columns is None:
        return False
    return column.strip().lower() in columns


def get_column_flags(qualified_relation: str, column: str) -> frozenset[str]:
    """Return metadata flags attached to an allowlisted column, or an empty frozenset."""
    key = (qualified_relation.strip().lower(), column.strip().lower())
    return COLUMN_FLAGS.get(key, frozenset())
