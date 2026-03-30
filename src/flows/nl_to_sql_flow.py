"""
NL-to-SQL Flow - 8-Stage Pipeline
Agents handle everything dynamically - no hardcoding
"""

import asyncio
from dataclasses import dataclass
from typing import Dict, Any
from crewai import Flow, Task
from crewai.flow.flow import listen, start


@dataclass
class PipelineContext:
    """Context passed through pipeline stages"""
    question: str
    session_id: str = "default_session"
    understanding: str = ""
    memory_context: str = ""
    schema_mapping: str = ""
    sql_query: str = ""
    validation_result: str = ""
    execution_result: str = ""
    data_analysis: str = ""
    visualization_rec: str = ""
    final_response: str = ""
    error: str = ""


class NLToSQLFlow(Flow):
    """
    8-Stage dynamic pipeline for NL-to-SQL conversion
    Agents handle everything - no manual work needed
    """

    def __init__(self, agents: Dict[str, Any]):
        super().__init__()
        self.agents = agents
        self.question = ""
        self.session_id = "default_session"

    def kickoff(self, question: str = None, session_id: str = "default_session"):
        """
        Start the flow with a question
        
        Args:
            question: The user's natural language question
            session_id: Session identifier for context
        """
        if question:
            self.question = question
        self.session_id = session_id

        # Check if we're in an async context
        try:
            loop = asyncio.get_running_loop()
            # We're in an async context, return the coroutine
            return super().kickoff()
        except RuntimeError:
            # No running event loop, run synchronously
            return asyncio.run(super().kickoff())

    @start()
    def stage_1_understanding(self) -> PipelineContext:
        """
        STAGE 1: Understanding (NLU + Memory in parallel)
        Dynamically understand ANY question
        """
        from src.memory.manager import SessionManager
        
        print("\n" + "="*80)
        print("STAGE 1: UNDERSTANDING")
        print("="*80)

        question = self.question
        context = PipelineContext(question=question, session_id=self.session_id)

        try:
            # Memory - check conversation context FIRST
            print("💭 Memory Agent checking context...")
            history_context = SessionManager.format_history_for_prompt(self.session_id)
            
            memory_task = Task(
                description=f"""
                Analyze the following conversation history for context relevant to: {question}
                
                History:
                {history_context}

                If this is a follow-up question (like "What about their departments?"
                or "Show me more details"), provide the context from previous queries.

                If this is a new question, explicitly state that no relevant prior context exists.
                """,
                expected_output="Conversation context or note that this is a new query",
                agent=self.agents['memory_agent']
            )
            memory_result = self.agents['memory_agent'].execute_task(memory_task)
            context.memory_context = str(memory_result)

            # NLU - understand the question (with memory context)
            print("\n📋 NLU Agent analyzing question...")
            nlu_task = Task(
                description=f"""
                Analyze this question and extract:
                - Intent (count, search, analyze, compare, aggregate)
                - Entities (employees, stores, sites, dates)
                - Filters needed
                - Aggregations required
                - Time periods
                - Sorting/grouping needs
                
                Question: {question}
                Context: {context.memory_context}

                Be specific and structured. Extract everything dynamically.
                """,
                expected_output="Structured understanding of query requirements",
                agent=self.agents['nlu_agent']
            )
            nlu_result = self.agents['nlu_agent'].execute_task(nlu_task)
            context.understanding = str(nlu_result)

            print("✅ Understanding complete")

        except Exception as e:
            context.error = f"Stage 1 error: {str(e)}"
            return self.stage_error_handling(context)

        return context
    
    # ... (other stages remain mostly same until update)



    @listen(stage_1_understanding)
    def stage_2_schema_mapping(self, context: PipelineContext) -> PipelineContext:
        """
        STAGE 2: Schema Mapping
        Dynamically map question to database schema
        """
        if context.error:
            return context

        print("\n" + "="*80)
        print("STAGE 2: SCHEMA MAPPING")
        print("="*80)

        try:
            print("🗺️  Schema Agent mapping to database...")
            schema_task = Task(
                description=f"""
                Map this query to database schema dynamically:

                Understanding: {context.understanding}
                Memory Context: {context.memory_context}

                Use SchemaInspectionTool to check current schema.
                Identify:
                - Which tables are needed
                - Which columns to select
                - Which JOINs are required
                - Foreign key relationships

                Be specific about table and column names.
                """,
                expected_output="Mapping of query to tables, columns, and JOIN requirements",
                agent=self.agents['schema_agent']
            )
            schema_result = self.agents['schema_agent'].execute_task(schema_task)
            context.schema_mapping = str(schema_result)

            print("✅ Schema mapping complete")

        except Exception as e:
            context.error = f"Stage 2 error: {str(e)}"
            return self.stage_error_handling(context)

        return context

    @listen(stage_2_schema_mapping)
    def stage_3_sql_generation(self, context: PipelineContext) -> PipelineContext:
        """
        STAGE 3: SQL Generation
        Dynamically generate SQL for ANY question
        """
        if context.error:
            return context

        print("\n" + "="*80)
        print("STAGE 3: SQL GENERATION")
        print("="*80)

        try:
            print("⚙️  SQL Generation Agent creating query...")
            sql_task = Task(
                description=f"""
                Generate optimized PostgreSQL query dynamically:

                Understanding: {context.understanding}
                Schema Mapping: {context.schema_mapping}

                Create SQL with:
                - SELECT with needed columns
                - JOINs if accessing multiple tables
                - WHERE for filters
                - GROUP BY if aggregating
                - ORDER BY if sorting needed
                - LIMIT if top-N requested

                Output ONLY the SQL query, nothing else.
                """,
                expected_output="PostgreSQL SQL query",
                agent=self.agents['sql_generation_agent']
            )
            sql_result = self.agents['sql_generation_agent'].execute_task(sql_task)
            context.sql_query = str(sql_result).strip()

            print(f"\n📝 Generated SQL:\n{context.sql_query}")
            print("✅ SQL generation complete")

        except Exception as e:
            context.error = f"Stage 3 error: {str(e)}"
            return self.stage_error_handling(context)

        return context

    @listen(stage_3_sql_generation)
    def stage_4_validation(self, context: PipelineContext) -> PipelineContext:
        """
        STAGE 4: Validation (SECURITY CHECKPOINT)
        ALWAYS validates - guarantees security
        """
        if context.error:
            return context

        print("\n" + "="*80)
        print("STAGE 4: VALIDATION (SECURITY CHECKPOINT)")
        print("="*80)

        try:
            print("🛡️  Validation Agent checking query safety...")
            validation_task = Task(
                description=f"""
                Validate this SQL query for security:

                SQL Query:
                {context.sql_query}

                Check:
                1. Is it SELECT only? (no DROP, DELETE, INSERT, UPDATE, ALTER)
                2. No SQL injection patterns?
                3. Accessing allowed tables only?
                4. No dangerous functions?

                Respond with EXACTLY:
                - "APPROVED: [reason]" if safe
                - "REJECTED: [reason]" if dangerous

                This is CRITICAL - be thorough!
                """,
                expected_output="APPROVED or REJECTED with reason",
                agent=self.agents['validation_agent']
            )
            validation_result = self.agents['validation_agent'].execute_task(validation_task)
            context.validation_result = str(validation_result)

            # Check validation result
            if "REJECTED" in context.validation_result.upper():
                print(f"❌ Query REJECTED: {context.validation_result}")
                context.error = f"Security validation failed: {context.validation_result}"
                return self.stage_error_handling(context)

            print(f"✅ Query APPROVED: {context.validation_result}")

        except Exception as e:
            context.error = f"Stage 4 error: {str(e)}"
            return self.stage_error_handling(context)

        return context

    @listen(stage_4_validation)
    def stage_5_execution(self, context: PipelineContext) -> PipelineContext:
        """
        STAGE 5: Execution
        Execute validated query safely
        """
        if context.error:
            return context

        print("\n" + "="*80)
        print("STAGE 5: EXECUTION")
        print("="*80)

        try:
            print("🚀 Execution Agent running query...")
            execution_task = Task(
                description=f"""
                Execute this validated SQL query:

                {context.sql_query}

                Use SQLQueryTool to execute.
                Return the results clearly formatted.
                """,
                expected_output="Query results",
                agent=self.agents['execution_agent']
            )
            execution_result = self.agents['execution_agent'].execute_task(execution_task)
            context.execution_result = str(execution_result)

            print("✅ Execution complete")

        except Exception as e:
            context.error = f"Stage 5 error: {str(e)}"
            return self.stage_error_handling(context)

        return context

    @listen(stage_5_execution)
    def stage_6_analysis(self, context: PipelineContext) -> PipelineContext:
        """
        STAGE 6: Analysis (Data Transformation + Visualization in parallel)
        Dynamically analyze ANY results
        """
        if context.error:
            return context

        print("\n" + "="*80)
        print("STAGE 6: ANALYSIS")
        print("="*80)

        try:
            # Data transformation - analyze results
            print("📊 Data Transformation Agent analyzing...")
            analysis_task = Task(
                description=f"""
                Analyze these query results dynamically:

                Question: {context.question}
                Results: {context.execution_result}

                Provide:
                - Statistical summary
                - Trends or patterns
                - Comparisons
                - Key insights
                - Business context

                Adapt analysis to the data dynamically.
                """,
                expected_output="Data analysis and insights",
                agent=self.agents['data_transformation_agent']
            )
            analysis_result = self.agents['data_transformation_agent'].execute_task(analysis_task)
            context.data_analysis = str(analysis_result)

            # Visualization - recommend charts
            print("📈 Visualization Agent recommending...")
            viz_task = Task(
                description=f"""
                Recommend visualization for this data dynamically:

                Question: {context.question}
                Results: {context.execution_result}

                Suggest:
                - Chart type (bar, line, pie, scatter, etc.)
                - Axis labels
                - Title
                - Why this visualization fits

                Adapt recommendation to data characteristics.
                """,
                expected_output="Visualization recommendation",
                agent=self.agents['visualization_agent']
            )
            viz_result = self.agents['visualization_agent'].execute_task(viz_task)
            context.visualization_rec = str(viz_result)

            print("✅ Analysis complete")

        except Exception as e:
            context.error = f"Stage 6 error: {str(e)}"
            return self.stage_error_handling(context)

        return context

    @listen(stage_6_analysis)
    def stage_7_response(self, context: PipelineContext) -> PipelineContext:
        """
        STAGE 7: Response Generation
        Generate natural response for ANY query
        """
        if context.error:
            return context

        print("\n" + "="*80)
        print("STAGE 7: RESPONSE GENERATION")
        print("="*80)

        try:
            print("💬 Response Agent generating answer...")
            response_task = Task(
                description=f"""
                Generate a natural, conversational response:

                Question: {context.question}
                Results: {context.execution_result}
                Analysis: {context.data_analysis}
                Visualization: {context.visualization_rec}

                Create a response that:
                - Answers the question directly
                - Includes key insights
                - Mentions visualization suggestions
                - Uses simple, friendly language
                - Is comprehensive but concise

                Adapt tone and detail to the question dynamically.
                """,
                expected_output="Natural language response",
                agent=self.agents['response_agent']
            )
            response_result = self.agents['response_agent'].execute_task(response_task)
            context.final_response = str(response_result)

            print("✅ Response generated")

        except Exception as e:
            context.error = f"Stage 7 error: {str(e)}"
            return self.stage_error_handling(context)

        return context

    @listen(stage_7_response)
    def stage_8_context_update(self, context: PipelineContext) -> str:
        """
        STAGE 8: Context Update
        Store context for follow-up questions
        """
        from src.memory.manager import SessionManager
        
        if context.error:
            return context.final_response or context.error

        print("\n" + "="*80)
        print("STAGE 8: CONTEXT UPDATE")
        print("="*80)

        try:
            print("🧠 Updating conversation context...")
            # Store context for next question using persistent storage
            SessionManager.add_turn(
                context.session_id, 
                context.question, 
                context.final_response
            )

            print("✅ Context updated")
            print("\n" + "="*80)
            print("PIPELINE COMPLETE")
            print("="*80)

            return context.final_response

        except Exception as e:
            return context.final_response or f"Error in final stage: {str(e)}"

    def stage_error_handling(self, context: PipelineContext) -> PipelineContext:
        """
        Error handling - graceful recovery for ANY error
        """
        print("\n" + "="*80)
        print("ERROR HANDLING")
        print("="*80)

        try:
            print("🔧 Error Agent handling issue...")
            error_task = Task(
                description=f"""
                An error occurred. Help the user understand and recover:

                Question: {context.question}
                Error: {context.error}

                Provide:
                1. What went wrong (simple terms)
                2. How to fix it
                3. Example questions that would work

                Be helpful and constructive. Adapt to the error dynamically.
                """,
                expected_output="User-friendly error explanation and suggestions",
                agent=self.agents['error_agent']
            )
            error_response = self.agents['error_agent'].execute_task(error_task)
            context.final_response = str(error_response)

        except Exception as e:
            context.final_response = f"System error: {context.error}\nAdditional error: {str(e)}"

        return context


def create_pipeline_flow(agents: Dict[str, Any]):
    """
    Create the 8-stage pipeline flow

    Args:
        agents: Dictionary of agent instances

    Returns:
        NLToSQLFlow instance ready for execution
    """
    return NLToSQLFlow(agents)
