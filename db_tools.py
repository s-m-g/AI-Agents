import os
import re

try:
    import mysql.connector
except Exception:
    mysql = None


def _get_mysql_connection():
    if mysql is None:
        raise RuntimeError(
            "mysql-connector-python is not installed. Run: pip install mysql-connector-python"
        )

    required_envs = [
        "MYSQL_HOST",
        "MYSQL_PORT",
        "MYSQL_USER",
        "MYSQL_PASSWORD",
        "MYSQL_DATABASE",
    ]
    # missing = [key for key in required_envs if not os.getenv(key)]
    missing = []
    for key in required_envs:
        value = os.getenv(key)
        if not value:
            missing.append(key)
    if missing:
        raise RuntimeError(
            f"Missing DB configuration: {', '.join(missing)}. Set them in your .env file."
        )

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
    )


def _validate_identifier(name, field_name):
    if not re.fullmatch(r"[A-Za-z0-9_]+", name):
        raise ValueError(
            f"Invalid {field_name}. Use only letters, numbers, and underscore."
        )


def _validate_select_query(sql, max_limit):
    normalized = sql.strip().rstrip(";")
    lowered = normalized.lower()

    if not lowered.startswith("select"):
        raise ValueError("Only SELECT queries are allowed.")

    blocked_tokens = [
        "insert",
        "update",
        "delete",
        "drop",
        "alter",
        "truncate",
        "grant",
        "revoke",
        "create",
        "replace",
        "rename",
        "call",
        "execute",
        "set",
        "show",
        "use",
    ]
    for token in blocked_tokens:
        if re.search(rf"\b{re.escape(token)}\b", lowered):
            raise ValueError(f"Blocked SQL keyword detected: {token}")

    if ";" in normalized:
        raise ValueError("Only a single SQL statement is allowed.")

    if re.search(r"\blimit\s+\d+\b", lowered):
        return re.sub(
            r"\blimit\s+\d+\b",
            f"LIMIT {max_limit}",
            normalized,
            flags=re.IGNORECASE,
        )
    return f"{normalized} LIMIT {max_limit}"


def list_tables(schema):
    """Lists table names in a MySQL schema."""
    _validate_identifier(schema, "schema")
    conn = _get_mysql_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = %s
                ORDER BY table_name
                """,
                (schema,),
            )
            rows = cursor.fetchall()
            return {"schema": schema, "tables": [row["table_name"] for row in rows]}
    finally:
        conn.close()


def describe_table(schema, table):
    """Describes column metadata for a table in a MySQL schema."""
    _validate_identifier(schema, "schema")
    _validate_identifier(table, "table")
    conn = _get_mysql_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute(
                """
                SELECT
                    column_name,
                    data_type,
                    is_nullable,
                    column_key
                FROM information_schema.columns
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position
                """,
                (schema, table),
            )
            rows = cursor.fetchall()
            return {"schema": schema, "table": table, "columns": rows}
    finally:
        conn.close()


def run_select_query(sql, params=None, max_limit=100):
    """Runs a safe parameterized SELECT query on MySQL and returns rows."""
    if max_limit < 1 or max_limit > 500:
        raise ValueError("max_limit must be between 1 and 500.")

    if params is None:
        params = {}
    if not isinstance(params, dict):
        raise ValueError("params must be a dictionary.")

    safe_sql = _validate_select_query(sql, max_limit)
    conn = _get_mysql_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute(safe_sql, params)
            rows = cursor.fetchall()
            return {
                "executed_sql": safe_sql,
                "used_params": params,
                "row_count": len(rows),
                "rows": rows,
            }
    finally:
        conn.close()


db_tools_list = [list_tables, describe_table, run_select_query]
db_tools_map = {
    "list_tables": list_tables,
    "describe_table": describe_table,
    "run_select_query": run_select_query,
}
