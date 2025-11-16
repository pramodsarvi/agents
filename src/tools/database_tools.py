"""
Database Tools for Warehouse Management AI
Provides SQL execution and schema inspection capabilities
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
from crewai_tools import BaseTool

# Load environment variables
load_dotenv()


class DatabaseManager:
    """Manages database connections and operations"""

    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.database = os.getenv('DB_NAME', 'warehouse_management')
        self.user = os.getenv('DB_USER', 'warehouse_user')
        self.password = os.getenv('DB_PASSWORD', 'warehouse_pass123')
        self.port = int(os.getenv('DB_PORT', 5432))

    def get_connection(self):
        """Create and return a database connection"""
        return psycopg2.connect(
            host=self.host,
            database=self.database,
            user=self.user,
            password=self.password,
            port=self.port
        )

    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results as list of dictionaries

        Args:
            query: SQL query string

        Returns:
            List of result rows as dictionaries
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            cursor.execute(query)

            # Check if query returns results (SELECT) or just executes (INSERT, etc.)
            if cursor.description:
                results = cursor.fetchall()
                # Convert to list of dicts
                return [dict(row) for row in results]
            else:
                conn.commit()
                return [{"status": "success", "rowcount": cursor.rowcount}]

        except Exception as e:
            if conn:
                conn.rollback()
            raise Exception(f"Database error: {str(e)}")
        finally:
            if conn:
                cursor.close()
                conn.close()

    def get_schema_info(self) -> str:
        """
        Get database schema information

        Returns:
            Formatted schema information string
        """
        schema_query = """
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position;
        """

        try:
            results = self.execute_query(schema_query)

            # Format schema information
            schema_info = []
            current_table = None

            for row in results:
                if row['table_name'] != current_table:
                    current_table = row['table_name']
                    schema_info.append(f"\nTable: {current_table}")

                nullable = "NULL" if row['is_nullable'] == 'YES' else "NOT NULL"
                schema_info.append(
                    f"  - {row['column_name']}: {row['data_type']} ({nullable})"
                )

            return "\n".join(schema_info)

        except Exception as e:
            return f"Error retrieving schema: {str(e)}"


# Global database manager instance
db_manager = DatabaseManager()


class SQLQueryTool(BaseTool):
    """Tool for executing SQL queries"""

    name: str = "sql_query_tool"
    description: str = """
    Execute SQL queries against the warehouse database.

    Input: SQL query string (SELECT statements only for safety)
    Output: Query results as JSON

    Example:
    SELECT * FROM employees WHERE department = 'Shipping' LIMIT 10;
    """

    def _run(self, query: str) -> str:
        """Execute SQL query and return results"""
        try:
            # Basic safety check (validation agent will do thorough check)
            query_upper = query.strip().upper()
            if not query_upper.startswith('SELECT'):
                return "Error: Only SELECT queries are allowed for safety"

            results = db_manager.execute_query(query)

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
    """Tool for inspecting database schema"""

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
                lines = schema_info.split('\n')
                filtered = []
                include = False

                for line in lines:
                    if line.startswith(f"Table: {table_name}"):
                        include = True
                    elif line.startswith("Table: ") and include:
                        break

                    if include:
                        filtered.append(line)

                return "\n".join(filtered) if filtered else f"Table '{table_name}' not found"

            return schema_info

        except Exception as e:
            return f"Schema inspection error: {str(e)}"
