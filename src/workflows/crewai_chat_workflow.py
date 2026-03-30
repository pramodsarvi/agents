"""
CrewAI chat workflow for NL-to-SQL queries.
"""

from __future__ import annotations

import ast
import asyncio
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from crewai import Task

from src.memory.manager import SessionManager
from src.tools import enforce_row_limit, validate_sql_query
from src.utils import trace_logger

MAX_SQL_RETRIES = 2


@dataclass
class ChatWorkflowResult:
    question: str
    answer: str
    sql_query: str
    trace_id: str
    stages_executed: List[str] = field(default_factory=list)
    data_analysis: str = ""
    visualization_rec: str = ""
    chart_json: str = ""


class CrewAIChatWorkflow:
    """End-to-end chat workflow using CrewAI Tasks and Agents."""

    def __init__(self, agents: Dict[str, Any]):
        self.agents = agents

    @staticmethod
    def _extract_sql_query(text: str) -> str:
        sql_block = re.search(r"```sql\s*(.*?)```", text, flags=re.IGNORECASE | re.DOTALL)
        if sql_block:
            return sql_block.group(1).strip()
        return text.strip()

    @staticmethod
    def _is_rejected(validation_result: str) -> bool:
        return "REJECTED" in validation_result.upper()

    @staticmethod
    def _parse_result_rows(text: str) -> List[Dict[str, Any]]:
        """Parse execution result string into a list of row dicts."""
        import decimal

        def _sanitize(raw: str) -> str:
            # Replace Decimal('...') with the plain number so ast.literal_eval works
            return re.sub(r"Decimal\('([^']+)'\)", r"\1", raw)

        def _parse_one(raw: str) -> Optional[Dict[str, Any]]:
            try:
                parsed = ast.literal_eval(_sanitize(raw))
                if isinstance(parsed, dict):
                    return {k: float(v) if isinstance(v, decimal.Decimal) else v for k, v in parsed.items()}
            except Exception:
                pass
            return None

        rows: List[Dict[str, Any]] = []

        single_match = re.search(r"^Result:\s*(\{.*\})$", text.strip(), flags=re.DOTALL)
        if single_match:
            row = _parse_one(single_match.group(1))
            return [row] if row else []

        for match in re.finditer(r"Row\s+\d+:\s*(\{.*?\})(?=\nRow\s+\d+:|\n\.\.\.|$)", text, flags=re.DOTALL):
            row = _parse_one(match.group(1))
            if row:
                rows.append(row)

        return rows

    @staticmethod
    def _build_chart_json(execution_result: str, visualization_rec: str) -> str:
        """
        Generate a Plotly chart JSON string from execution results and the
        visualization agent's JSON recommendation. Returns empty string on any failure.
        """
        try:
            import json as _json
            import pandas as pd
            import plotly.express as px

            rows = CrewAIChatWorkflow._parse_result_rows(execution_result)
            if not rows:
                return ""

            df = pd.DataFrame(rows)
            if df.empty or len(df.columns) < 1:
                return ""

            # Try to parse structured JSON from visualization_rec
            chart_type = "bar"
            x_col: Optional[str] = None
            y_col: Optional[str] = None
            title: Optional[str] = None
            color_col: Optional[str] = None

            json_match = re.search(r"```json\s*(\{.*?\})\s*```", visualization_rec, flags=re.DOTALL)
            if json_match:
                try:
                    cfg = _json.loads(json_match.group(1))
                    chart_type = cfg.get("chart_type", "bar").lower()
                    x_col = cfg.get("x_column") or None
                    y_col = cfg.get("y_column") or None
                    title = cfg.get("title") or None
                    color_col = cfg.get("color_column") or None
                except Exception:
                    pass

            # Fall back to keyword detection if JSON parse failed
            if not x_col or not y_col:
                rec_lower = visualization_rec.lower()
                if "pie" in rec_lower:
                    chart_type = "pie"
                elif "line" in rec_lower:
                    chart_type = "line"
                elif "scatter" in rec_lower:
                    chart_type = "scatter"
                elif "histogram" in rec_lower:
                    chart_type = "histogram"
                else:
                    chart_type = "bar"

            # Infer columns: first categorical as x, first numeric as y
            numeric_cols = df.select_dtypes(include="number").columns.tolist()
            str_cols = df.select_dtypes(exclude="number").columns.tolist()

            if not x_col or x_col not in df.columns:
                x_col = str_cols[0] if str_cols else df.columns[0]
            if not y_col or y_col not in df.columns:
                y_col = numeric_cols[0] if numeric_cols else (df.columns[1] if len(df.columns) > 1 else df.columns[0])
            if color_col and color_col not in df.columns:
                color_col = None

            chart_title = title or f"{y_col} by {x_col}"

            if chart_type == "pie":
                fig = px.pie(df, names=x_col, values=y_col, title=chart_title,
                             color_discrete_sequence=px.colors.qualitative.Set3)
            elif chart_type == "line":
                fig = px.line(df, x=x_col, y=y_col, title=chart_title, markers=True,
                              color=color_col)
            elif chart_type == "scatter":
                fig = px.scatter(df, x=x_col, y=y_col, title=chart_title,
                                 color=color_col)
            elif chart_type == "histogram":
                fig = px.histogram(df, x=y_col if numeric_cols else x_col, title=chart_title)
            else:
                fig = px.bar(df, x=x_col, y=y_col, title=chart_title,
                             color=color_col,
                             color_discrete_sequence=px.colors.qualitative.Set2)

            fig.update_layout(
                height=420,
                margin=dict(t=50, b=40, l=40, r=20),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            return fig.to_json()

        except ImportError:
            return ""
        except Exception:
            return ""

    async def run(
        self,
        question: str,
        session_id: str,
        include_analysis: bool,
        include_visualization: bool,
        on_event: Optional[Callable[[Dict[str, Any]], None]] = None,
        trace_id: Optional[str] = None,
    ) -> ChatWorkflowResult:
        trace_id = trace_id or trace_logger.create_trace_id()
        stages_executed: List[str] = []
        history_context = SessionManager.format_history_for_prompt(session_id)
        state: Dict[str, str] = {
            "understanding": "",
            "schema_mapping": "",
            "sql_query_raw": "",
            "validation_result": "",
            "execution_result": "",
            "data_analysis": "",
            "visualization_rec": "",
        }

        def emit(payload: Dict[str, Any]) -> None:
            if on_event:
                on_event({**payload, "trace_id": trace_id})

        def run_agent_task(agent_name: str, description: str, expected_output: str, stage_name: str) -> str:
            started_at = time.perf_counter()
            task = Task(
                description=description,
                expected_output=expected_output,
                agent=self.agents[agent_name],
            )
            try:
                result = str(self.agents[agent_name].execute_task(task))
                trace_logger.log_event(
                    "workflow.stage",
                    trace_id=trace_id,
                    stage=stage_name,
                    agent=agent_name,
                    status="complete",
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                )
                return result
            except Exception as exc:
                trace_logger.log_event(
                    "workflow.stage",
                    trace_id=trace_id,
                    stage=stage_name,
                    agent=agent_name,
                    status="error",
                    duration_ms=round((time.perf_counter() - started_at) * 1000, 2),
                    error=str(exc),
                )
                raise

        # ── Stage 1: Understanding ────────────────────────────────────────────
        emit({"stage": 1, "name": "Understanding", "status": "in_progress", "message": "Analyzing question..."})
        stages_executed.append("Understanding")
        state["understanding"] = run_agent_task(
            "nlu_agent",
            f"""
            Analyze this question and resolve references using session context.

            Session Context:
            {history_context}

            Question:
            {question}

            Return intent, entities, filters, and any resolved references.
            """,
            "Intent, entities, filters, and context resolution",
            "Understanding",
        )
        emit({"stage": 1, "name": "Understanding", "status": "complete", "message": "Understanding complete"})

        # ── Stage 2: Schema Mapping ───────────────────────────────────────────
        emit({"stage": 2, "name": "Schema Mapping", "status": "in_progress", "message": "Mapping schema..."})
        stages_executed.append("Schema Mapping")
        state["schema_mapping"] = run_agent_task(
            "schema_agent",
            f"Map this request to schema tables/columns: {state['understanding']}",
            "Schema mapping with tables, columns, and joins",
            "Schema Mapping",
        )
        emit({"stage": 2, "name": "Schema Mapping", "status": "complete", "message": "Schema mapped"})

        # ── Stages 3–5: SQL Generation → Validation → Execution (with retry) ─
        last_error: Optional[str] = None
        extracted_sql: str = ""

        for attempt in range(MAX_SQL_RETRIES + 1):
            retry_hint = (
                f"\n\nThe previous attempt failed with this error: {last_error}. "
                "Revise the SQL to correct the issue."
            ) if last_error else ""

            # Stage 3: SQL Generation
            emit({
                "stage": 3,
                "name": "SQL Generation",
                "status": "in_progress",
                "message": "Generating SQL..." if attempt == 0 else f"Retrying SQL generation (attempt {attempt + 1})...",
            })
            if attempt == 0:
                stages_executed.append("SQL Generation")
            state["sql_query_raw"] = run_agent_task(
                "sql_generation_agent",
                f"Generate a safe PostgreSQL SELECT query from this mapping: {state['schema_mapping']}{retry_hint}",
                "SQL query only",
                "SQL Generation",
            )
            emit({"stage": 3, "name": "SQL Generation", "status": "complete", "message": "SQL generated"})

            # Stage 4: Validation
            emit({"stage": 4, "name": "Validation", "status": "in_progress", "message": "Validating SQL..."})
            if attempt == 0:
                stages_executed.append("Validation")
            extracted_sql = self._extract_sql_query(state["sql_query_raw"])
            is_valid, validation_reason = validate_sql_query(extracted_sql)
            if not is_valid:
                last_error = f"Static validation failed: {validation_reason}"
                if attempt < MAX_SQL_RETRIES:
                    emit({"stage": 4, "name": "Validation", "status": "in_progress",
                          "message": f"Validation issue detected, retrying: {validation_reason}"})
                    continue
                emit({"stage": "error", "status": "error", "message": f"REJECTED: {validation_reason}"})
                raise ValueError(f"REJECTED: {validation_reason}")

            state["validation_result"] = run_agent_task(
                "validation_agent",
                f"""
                Validate this SQL:
                {extracted_sql}

                Respond exactly as APPROVED: <reason> or REJECTED: <reason>.
                """,
                "APPROVED or REJECTED",
                "Validation",
            )
            if self._is_rejected(state["validation_result"]):
                last_error = f"Agent validation rejected query: {state['validation_result']}"
                if attempt < MAX_SQL_RETRIES:
                    emit({"stage": 4, "name": "Validation", "status": "in_progress",
                          "message": "Query rejected, retrying with corrections..."})
                    continue
                emit({"stage": "error", "status": "error", "message": state["validation_result"]})
                raise ValueError(state["validation_result"])
            emit({"stage": 4, "name": "Validation", "status": "complete", "message": "Validation complete"})

            # Stage 5: Execution
            emit({"stage": 5, "name": "Execution", "status": "in_progress", "message": "Executing query..."})
            if attempt == 0:
                stages_executed.append("Execution")
            safe_sql = enforce_row_limit(extracted_sql)
            try:
                state["execution_result"] = run_agent_task(
                    "execution_agent",
                    f"Execute this SQL using SQLQueryTool and return the EXACT tool output with no rewording or summarising:\n/* trace_id:{trace_id} */ {safe_sql}",
                    "Raw tool output in the format: Found N results:\\nRow 1: {{dict}}\\nRow 2: {{dict}}...",
                    "Execution",
                )
                emit({"stage": 5, "name": "Execution", "status": "complete", "message": "Execution complete"})
                break  # ✓ success — exit retry loop
            except Exception as exc:
                last_error = f"Execution failed: {str(exc)}"
                if attempt < MAX_SQL_RETRIES:
                    emit({"stage": 5, "name": "Execution", "status": "in_progress",
                          "message": f"Execution error, retrying: {last_error}"})
                    continue
                raise

        # ── Optional parallel: Analysis + Visualization ───────────────────────
        futures = []
        if include_analysis:
            stages_executed.append("Analysis")
            emit({"stage": 6, "name": "Analysis", "status": "in_progress", "message": "Generating insights..."})
            futures.append(
                asyncio.to_thread(
                    run_agent_task,
                    "data_transformation_agent",
                    f"Analyze these results for the question '{question}': {state['execution_result']}",
                    "Punchy, specific insights with comparisons and callouts",
                    "Analysis",
                )
            )
        if include_visualization:
            stages_executed.append("Visualization")
            emit({"stage": 7, "name": "Visualization", "status": "in_progress", "message": "Preparing chart recommendation..."})
            futures.append(
                asyncio.to_thread(
                    run_agent_task,
                    "visualization_agent",
                    f"Recommend a chart for this data. Question: '{question}'. Results: {state['execution_result']}",
                    "Chart recommendation as JSON block",
                    "Visualization",
                )
            )

        if futures:
            optional_results = await asyncio.gather(*futures)
            idx = 0
            if include_analysis:
                state["data_analysis"] = optional_results[idx]
                idx += 1
                emit({"stage": 6, "name": "Analysis", "status": "complete", "message": "Analysis complete"})
            if include_visualization:
                state["visualization_rec"] = optional_results[idx]
                emit({"stage": 7, "name": "Visualization", "status": "complete", "message": "Visualization complete"})

        # ── Stage 8: Response Generation ──────────────────────────────────────
        emit({"stage": 8, "name": "Response", "status": "in_progress", "message": "Crafting response..."})
        stages_executed.append("Response")
        analysis_section = f"\n\nAnalysis context:\n{state['data_analysis']}" if state["data_analysis"] else ""
        try:
            final_answer = run_agent_task(
                "response_agent",
                f"""
                Craft an engaging, human-friendly response to the user's question.

                Question: {question}
                Query Results: {state["execution_result"]}{analysis_section}

                Guidelines:
                - Open with the most useful or striking finding directly
                - Use specific numbers from the data
                - Write in a warm, confident, conversational tone
                - Do NOT include raw Python dictionaries or "Row N:" lines
                - Keep it under 200 words unless the analysis warrants more
                - If the result is empty, say so clearly and suggest why
                """,
                "Engaging natural language response that directly answers the question",
                "Response",
            )
        except Exception:
            # Fallback to raw execution result if response agent fails
            final_answer = state["execution_result"]
        emit({"stage": 8, "name": "Response", "status": "complete", "message": "Response ready"})

        # ── Build chart (if visualization was requested) ───────────────────────
        chart_json = ""
        if include_visualization and state["visualization_rec"] and state["execution_result"]:
            chart_json = self._build_chart_json(state["execution_result"], state["visualization_rec"])

        SessionManager.add_turn(session_id, question, final_answer)

        emit({
            "stage": "final",
            "status": "complete",
            "answer": final_answer,
            "sql_query": extracted_sql,
            "chart_json": chart_json,
        })

        return ChatWorkflowResult(
            question=question,
            answer=final_answer,
            sql_query=extracted_sql,
            trace_id=trace_id,
            stages_executed=stages_executed,
            data_analysis=state["data_analysis"],
            visualization_rec=state["visualization_rec"],
            chart_json=chart_json,
        )
