"""Unit tests for the SQL assistant allowlist (task D3).

Reads ``backend/sql/schema.sql`` directly and never connects to a database.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from ask_simulate.sql.allowlist import (
    ALLOWED_RELATIONS,
    ALLOWED_SCHEMA,
    ALLOWED_TABLES,
    ALLOWED_VIEWS,
    COLUMN_FLAGS,
    EXCLUDED_SCHEMAS,
    STORED_NOT_OBSERVED_FLAG,
    get_column_flags,
    is_column_allowed,
    is_relation_allowed,
    is_schema_allowed,
)

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"


def _strip_sql_comments(sql: str) -> str:
    without_block = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return re.sub(r"--[^\n]*", "", without_block)


def _split_top_level_commas(text: str) -> list[str]:
    parts: list[str] = []
    current: list[str] = []
    depth = 0
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == "," and depth == 0:
            part = "".join(current).strip()
            if part:
                parts.append(part)
            current = []
            continue
        current.append(ch)
    tail = "".join(current).strip()
    if tail:
        parts.append(tail)
    return parts


def _extract_top_level_select_list(view_body: str) -> str:
    """Return the SELECT projection list up to the top-level FROM keyword."""
    depth = 0
    upper = view_body.upper()
    for match in re.finditer(r"\(|\)|\bFROM\b", upper):
        token = match.group(0)
        if token == "(":
            depth += 1
        elif token == ")":
            depth -= 1
        elif token == "FROM" and depth == 0:
            return view_body[: match.start()].strip()
    raise ValueError(f"No top-level FROM found in view definition: {view_body!r}")


def _parse_schema_sql(sql: str) -> tuple[set[str], dict[str, set[str]], dict[str, set[str]]]:
    cleaned = _strip_sql_comments(sql)

    schemas = {
        m.group(1).lower()
        for m in re.finditer(
            r"CREATE\s+SCHEMA\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-zA-Z_][a-zA-Z0-9_]*)",
            cleaned,
            flags=re.IGNORECASE,
        )
    }

    tables: dict[str, set[str]] = {}
    table_pattern = re.compile(
        r"CREATE\s+TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*\.[a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*?)\)\s*;",
        flags=re.IGNORECASE | re.DOTALL,
    )
    constraint_prefixes = ("PRIMARY", "FOREIGN", "UNIQUE", "CHECK", "CONSTRAINT")
    for match in table_pattern.finditer(cleaned):
        qualified = match.group(1).lower()
        body = match.group(2)
        cols: set[str] = set()
        for item in _split_top_level_commas(body):
            first_token = item.split()[0].upper()
            if first_token in constraint_prefixes:
                continue
            cols.add(item.split()[0].lower())
        tables[qualified] = cols

    views: dict[str, set[str]] = {}
    view_pattern = re.compile(
        r"CREATE\s+VIEW\s+([a-zA-Z_][a-zA-Z0-9_]*\.[a-zA-Z_][a-zA-Z0-9_]*)\s+AS\s+"
        r"SELECT\s+(.*?);",
        flags=re.IGNORECASE | re.DOTALL,
    )
    for match in view_pattern.finditer(cleaned):
        qualified = match.group(1).lower()
        select_list = _extract_top_level_select_list(match.group(2))
        cols = set()
        for expr in _split_top_level_commas(select_list):
            alias_match = re.search(
                r"\bAS\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*$",
                expr,
                flags=re.IGNORECASE,
            )
            if alias_match:
                cols.add(alias_match.group(1).lower())
            else:
                cols.add(expr.strip().split(".")[-1].lower())
        views[qualified] = cols

    return schemas, tables, views


def test_allowlist_matches_schema_sql_core_objects() -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    schemas, tables, views = _parse_schema_sql(sql)

    assert ALLOWED_SCHEMA in schemas
    assert EXCLUDED_SCHEMAS == schemas - {ALLOWED_SCHEMA}

    expected_core_tables = {
        name: frozenset(cols)
        for name, cols in tables.items()
        if name.startswith(f"{ALLOWED_SCHEMA}.")
    }
    expected_core_views = {
        name: frozenset(cols)
        for name, cols in views.items()
        if name.startswith(f"{ALLOWED_SCHEMA}.")
    }

    assert ALLOWED_TABLES == frozenset(expected_core_tables.keys())
    assert ALLOWED_VIEWS == frozenset(expected_core_views.keys())
    assert dict(ALLOWED_RELATIONS) == {**expected_core_tables, **expected_core_views}


def test_non_core_schemas_and_tables_are_excluded() -> None:
    sql = SCHEMA_PATH.read_text(encoding="utf-8")
    _, tables, views = _parse_schema_sql(sql)

    for schema in ("staging", "assumptions", "meta", "app"):
        assert not is_schema_allowed(schema)

    assert is_schema_allowed("core")
    assert is_schema_allowed("CORE")

    non_core_relations = [
        name for name in (*tables.keys(), *views.keys()) if not name.startswith("core.")
    ]
    assert non_core_relations, "Expected non-core tables in schema.sql"
    for relation in non_core_relations:
        assert relation not in ALLOWED_RELATIONS
        assert not is_relation_allowed(relation)


def test_nominal_lead_time_days_is_allowlisted_and_flagged() -> None:
    assert is_column_allowed("core.products", "nominal_lead_time_days")
    assert get_column_flags("core.products", "nominal_lead_time_days") == frozenset(
        {STORED_NOT_OBSERVED_FLAG}
    )
    assert get_column_flags("CORE.PRODUCTS", "NOMINAL_LEAD_TIME_DAYS") == frozenset(
        {STORED_NOT_OBSERVED_FLAG}
    )

    assert is_column_allowed("core.v_lead_times", "lead_time_days")
    assert get_column_flags("core.v_lead_times", "lead_time_days") == frozenset()
    assert get_column_flags("core.products", "is_modelled") == frozenset()


def test_lookup_helpers_reject_unknown_and_unqualified_names() -> None:
    assert is_relation_allowed("core.products")
    assert is_relation_allowed("CORE.V_WEEKLY_DEMAND")
    assert not is_relation_allowed("products")
    assert not is_relation_allowed("core.does_not_exist")

    assert is_column_allowed("core.invoice_lines", "quantity")
    assert is_column_allowed("CORE.INVOICE_LINES", "QUANTITY")
    assert not is_column_allowed("core.invoice_lines", "nonexistent_col")
    assert not is_column_allowed("staging.stock_item_holdings", "quantity_on_hand")


def test_allowlist_structures_are_immutable() -> None:
    with pytest.raises(TypeError):
        ALLOWED_RELATIONS["core.fake"] = frozenset({"id"})  # type: ignore[index]

    with pytest.raises(TypeError):
        COLUMN_FLAGS[("core.products", "unit_price")] = frozenset()  # type: ignore[index]
