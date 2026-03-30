"""
Database tools for PostgreSQL-backed NL-to-SQL workflows.
"""

import os
import re
import time
import threading
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any, Optional, Set, Tuple
from dotenv import load_dotenv
from src.utils import trace_logger

try:
    from crewai.tools import BaseTool
except ImportError:
    from crewai_tools import BaseTool

# Load environment variables
load_dotenv()


DISALLOWED_KEYWORDS = (
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
    "MERGE",
    "COPY",
    "CALL",
    "EXECUTE",
    "DO",
)

DISALLOWED_FUNCTIONS = (
    "PG_READ_FILE",
    "PG_READ_BINARY_FILE",
    "PG_WRITE_FILE",
    "PG_EXECUTE_SERVER_PROGRAM",
    "DBLINK",
)

DEFAULT_ROW_LIMIT = 200

# Schema cache (TTL: 5 minutes by default, configurable via SCHEMA_CACHE_TTL env var)
_schema_cache: Optional[str] = None
_schema_cache_time: float = 0.0
_allowed_relations_cache: Optional[Set[str]] = None
_allowed_relations_cache_time: float = 0.0
_SCHEMA_CACHE_TTL: float = float(os.getenv("SCHEMA_CACHE_TTL", "300"))
_cache_lock = threading.Lock()


def _normalize_sql(query: str) -> str:
    return query.strip().strip(";").strip()


def _extract_table_references(normalized_query: str) -> Set[str]:
    refs: Set[str] = set()
    patterns = (
        r"\bFROM\s+([a-zA-Z_][\w\.]*)",
        r"\bJOIN\s+([a-zA-Z_][\w\.]*)",
    )
    for pattern in patterns:
        for match in re.findall(pattern, normalized_query, flags=re.IGNORECASE):
            qualified_name = match.strip('"')
            unqualified_name = qualified_name.split(".")[-1].strip('"')
            refs.add(qualified_name)
            refs.add(unqualified_name)
    return refs


def _get_allowed_relations() -> Set[str]:
    """
    Build an allowlist from the current non-system PostgreSQL schemas.
    Cached with a TTL to avoid hitting the DB on every query.
    """
    global _allowed_relations_cache, _allowed_relations_cache_time
    now = time.time()
    with _cache_lock:
        if _allowed_relations_cache is not None and (now - _allowed_relations_cache_time) < _SCHEMA_CACHE_TTL:
            return _allowed_relations_cache

    relation_query = """
    SELECT table_schema, table_name
    FROM information_schema.tables
    WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
      AND table_schema NOT LIKE 'pg_toast%'
      AND table_schema NOT LIKE 'pg_temp_%'
      AND table_type IN ('BASE TABLE', 'VIEW');
    """

    try:
        results = db_manager.execute_query(relation_query)
        allowed_relations: Set[str] = set()
        for row in results:
            allowed_relations.add(row["table_name"])
            allowed_relations.add(f"{row['table_schema']}.{row['table_name']}")
        with _cache_lock:
            _allowed_relations_cache = allowed_relations
            _allowed_relations_cache_time = time.time()
        return allowed_relations
    except Exception:
        return set()


def validate_sql_query(query: str) -> Tuple[bool, str]:
    """Deterministically validate a query before execution."""
    normalized = _normalize_sql(query)
    if not normalized:
        return False, "Query is empty"

    upper = normalized.upper()

    if "--" in normalized or "/*" in normalized or "*/" in normalized:
        return False, "SQL comments are not allowed"

    if ";" in normalized:
        return False, "Only a single SQL statement is allowed"

    if not upper.startswith("SELECT") and not upper.startswith("WITH"):
        return False, "Only SELECT queries are allowed"

    for keyword in DISALLOWED_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper):
            return False, f"Disallowed keyword detected: {keyword}"

    for function_name in DISALLOWED_FUNCTIONS:
        if re.search(rf"\b{function_name}\s*\(", upper):
            return False, f"Disallowed function detected: {function_name}"

    table_refs = _extract_table_references(normalized)
    allowed_relations = _get_allowed_relations()
    if allowed_relations:
        disallowed_tables = sorted(table for table in table_refs if table not in allowed_relations)
        if disallowed_tables:
            return False, f"Query references tables outside the current schema allowlist: {', '.join(disallowed_tables)}"

    return True, "Query passed deterministic safety validation"


def enforce_row_limit(query: str, default_limit: int = DEFAULT_ROW_LIMIT) -> str:
    """
    Add a LIMIT to broad result-set queries to reduce operational risk.
    Aggregate queries are left untouched.
    """
    normalized = _normalize_sql(query)
    upper = normalized.upper()

    if re.search(r"\bLIMIT\s+\d+\b", upper):
        return normalized

    aggregate_markers = (" COUNT(", " SUM(", " AVG(", " MIN(", " MAX(", " GROUP BY ", " DISTINCT ")
    if any(marker in f" {upper} " for marker in aggregate_markers):
        return normalized

    return f"{normalized} LIMIT {default_limit}"


class DatabaseManager:
    """Manages PostgreSQL connections and operations."""

    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.database = os.getenv('DB_NAME', 'postgres')
        self.user = os.getenv('DB_USER', 'postgres')
        self.password = os.getenv('DB_PASSWORD', 'postgres')
        self.port = int(os.getenv('DB_PORT', 5432))
        
        self.pool = None

    def _ensure_pool(self):
        """Initialize the connection pool lazily."""
        if self.pool:
            return

        try:
            from psycopg2 import pool
            self.pool = pool.SimpleConnectionPool(
                1, 20,
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.port
            )
            print(f"✅ Database connection pool created for {self.host}:{self.port}")
        except Exception as e:
            print(f"❌ Failed to create connection pool: {e}")
            self.pool = None

    def get_connection(self):
        """Get a connection from the pool"""
        self._ensure_pool()
        if self.pool:
            return self.pool.getconn()
        
        # Fallback if pool creation failed
        return psycopg2.connect(
            host=self.host,
            database=self.database,
            user=self.user,
            password=self.password,
            port=self.port
        )

    def execute_query(self, query: str, trace_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results as list of dictionaries
        Uses connection pooling for performance
        """
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute("SET statement_timeout = 15000")
            started_at = time.perf_counter()
            cursor.execute(query)

            # Check if query returns results (SELECT) or just executes (INSERT, etc.)
            if cursor.description:
                results = cursor.fetchall()
                trace_logger.log_event(
                    "database.query",
                    trace_id=trace_id,
                    row_count=len(results),
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                    query_preview=query[:300],
                )
                # Convert to list of dicts
                return [dict(row) for row in results]
            else:
                conn.commit()
                trace_logger.log_event(
                    "database.query",
                    trace_id=trace_id,
                    row_count=cursor.rowcount,
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                    query_preview=query[:300],
                )
                return [{"status": "success", "rowcount": cursor.rowcount}]

        except Exception as e:
            trace_logger.log_event(
                "database.query_error",
                trace_id=trace_id,
                error=str(e),
                query_preview=query[:300],
            )
            if conn:
                conn.rollback()
            raise Exception(f"Database error: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                if self.pool:
                    self.pool.putconn(conn)
                else:
                    conn.close()

    def get_schema_info(self) -> str:
        """
        Get database schema information. Cached with a TTL to avoid
        hitting information_schema on every agent call.

        Returns:
            Formatted schema information string
        """
        global _schema_cache, _schema_cache_time
        now = time.time()
        with _cache_lock:
            if _schema_cache is not None and (now - _schema_cache_time) < _SCHEMA_CACHE_TTL:
                return _schema_cache

        schema_query = """
        SELECT
            table_schema,
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
          AND table_schema NOT LIKE 'pg_toast%'
          AND table_schema NOT LIKE 'pg_temp_%'
        ORDER BY table_schema, table_name, ordinal_position;
        """

        try:
            results = self.execute_query(schema_query)

            schema_info = []
            current_relation = None

            for row in results:
                relation_name = f"{row['table_schema']}.{row['table_name']}"
                if relation_name != current_relation:
                    current_relation = relation_name
                    schema_info.append(f"\nTable: {relation_name}")

                nullable = "NULL" if row['is_nullable'] == 'YES' else "NOT NULL"
                schema_info.append(
                    f"  - {row['column_name']}: {row['data_type']} ({nullable})"
                )

            result = "\n".join(schema_info)
            with _cache_lock:
                _schema_cache = result
                _schema_cache_time = time.time()
            return result

        except Exception as e:
            return f"Error retrieving schema: {str(e)}"


# Global database manager instance
db_manager = DatabaseManager()


class SQLQueryTool(BaseTool):
    """Tool for executing SQL queries."""

    name: str = "sql_query_tool"
    description: str = """
    Execute SQL queries against the configured PostgreSQL database.

    Input: SQL query string (SELECT statements only for safety)
    Output: Query results as JSON

    Example:
    SELECT * FROM some_table LIMIT 10;
    """

    def _run(self, query: str) -> str:
        """Execute SQL query and return results"""
        try:
            trace_id = None
            match = re.match(r"^\s*/\*\s*trace_id:([a-fA-F0-9]+)\s*\*/\s*", query)
            if match:
                trace_id = match.group(1)
                query = query[match.end():]

            is_valid, reason = validate_sql_query(query)
            if not is_valid:
                return f"Error: {reason}"

            safe_query = enforce_row_limit(query)

            results = db_manager.execute_query(safe_query, trace_id=trace_id)

            if not results:
                return "Query executed successfully but returned no results"

            # Format results nicely
            if len(results) == 1:
                return f"Result: {results[0]}"

            return f"Found {len(results)} results:\n" + "\n".join(
                f"Row {i+1}: {row}" for i, row in enumerate(results[:10])
            ) + (f"\n... and {len(results) - 10} more rows" if len(results) > 10 else "")

        except Exception as e:
            return f"Query execution error: {str(e)}"


class SchemaInspectionTool(BaseTool):
    """Tool for inspecting the PostgreSQL schema."""

    name: str = "schema_inspection_tool"
    description: str = """
    Get information about database schema including tables, columns, and data types.

    Input: Optional table name to get specific table info, or empty for all tables
    Output: Schema information

    Example:
    employees  # Get schema for employees table
    (empty)    # Get schema for all tables
    """

    def _run(self, table_name: str = "") -> str:
        """Get schema information"""
        try:
            schema_info = db_manager.get_schema_info()

            if table_name:
                # Filter for specific table
                requested = table_name.strip().strip('"')
                lines = schema_info.split('\n')
                filtered = []
                include = False

                for line in lines:
                    if line.startswith("Table: "):
                        relation = line.replace("Table: ", "", 1).strip()
                        include = relation == requested or relation.split(".")[-1] == requested
                    if include:
                        filtered.append(line)

                return "\n".join(filtered) if filtered else f"Table '{table_name}' not found in non-system schemas"

            return schema_info

        except Exception as e:
            return f"Schema inspection error: {str(e)}"
