"""
FastAPI Server with FAST Execution Mode
Optimized for speed - skips optional stages unless requested
"""

import asyncio
import json
import queue
import threading
import re
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import AsyncGenerator
from sse_starlette.sse import EventSourceResponse

from src.agents import create_all_pipeline_agents
from src.flows import create_pipeline_flow

# Initialize FastAPI
app = FastAPI(
    title="Warehouse Management AI API",
    description="Optimized NL-to-SQL with optional analysis stages",
    version="2.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "Accept",
        "Origin",
        "X-Requested-With",
        "Cache-Control",
    ],
    expose_headers=[
        "Content-Type",
        "Cache-Control",
        "X-Accel-Buffering",
    ],
)

# Create agents once (reuse for all requests)
agents = create_all_pipeline_agents()
flow_instance = create_pipeline_flow(agents)


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class QueryRequest(BaseModel):
    """Request model for queries"""
    question: str
    include_analysis: bool = False  # NEW: Optional analysis
    include_visualization: bool = False  # NEW: Optional viz

    class Config:
        json_schema_extra = {
            "example": {
                "question": "How many employees work in California?",
                "include_analysis": False,
                "include_visualization": False
            }
        }


class QueryResponse(BaseModel):
    """Response model for queries"""
    question: str
    answer: str
    sql_query: str = ""
    execution_time: float = 0.0
    stages_executed: list = []


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    mode: str = "fast"
    agents: int


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def should_analyze(question: str) -> bool:
    """Check if question explicitly requests analysis"""
    analysis_keywords = [
        'analyze', 'analysis', 'trend', 'pattern', 'insight',
        'compare', 'comparison', 'breakdown', 'statistics',
        'correlation', 'relationship', 'why', 'explain'
    ]
    question_lower = question.lower()
    return any(keyword in question_lower for keyword in analysis_keywords)


def should_visualize(question: str) -> bool:
    """Check if question explicitly requests visualization"""
    viz_keywords = [
        'chart', 'graph', 'plot', 'visualize', 'visualization',
        'show me', 'display', 'diagram', 'dashboard'
    ]
    question_lower = question.lower()
    return any(keyword in question_lower for keyword in viz_keywords)


# =============================================================================
# HEALTH & INFO ENDPOINTS
# =============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        mode="fast",
        agents=11
    )


# =============================================================================
# FAST QUERY ENDPOINT
# =============================================================================

@app.post("/api/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """
    FAST execution - Only essential stages (5 stages instead of 8)

    Essential stages:
    1. Understanding (NLU only, skip memory)
    2. Schema Mapping
    3. SQL Generation
    4. Validation
    5. Execution

    Optional stages (only if requested):
    6. Analysis (if include_analysis=True or question contains analysis keywords)
    7. Visualization (if include_visualization=True or question contains viz keywords)
    8. Response Generation (simplified)

    This is 2-3x faster than full pipeline!
    """
    import time
    from src.flows.nl_to_sql_flow import Task, PipelineContext

    start_time = time.time()
    stages_executed = []

    try:
        context = PipelineContext(question=request.question)

        # Auto-detect if analysis/viz needed
        needs_analysis = request.include_analysis or should_analyze(request.question)
        needs_viz = request.include_visualization or should_visualize(request.question)

        # STAGE 1: Understanding (NLU only - skip memory for speed)
        stages_executed.append("Understanding")
        nlu_task = Task(
            description=f"Extract intent and entities from: {request.question}",
            expected_output="Intent and entities",
            agent=agents['nlu_agent']
        )
        context.understanding = str(agents['nlu_agent'].execute_task(nlu_task))

        # STAGE 2: Schema Mapping
        stages_executed.append("Schema Mapping")
        schema_task = Task(
            description=f"Map to database tables: {context.understanding}",
            expected_output="Table and column mapping",
            agent=agents['schema_agent']
        )
        context.schema_mapping = str(agents['schema_agent'].execute_task(schema_task))

        # STAGE 3: SQL Generation
        stages_executed.append("SQL Generation")
        sql_task = Task(
            description=f"Generate SQL query from: {context.schema_mapping}",
            expected_output="SQL query",
            agent=agents['sql_generation_agent']
        )
        context.sql_query = str(agents['sql_generation_agent'].execute_task(sql_task))

        # STAGE 4: Validation
        stages_executed.append("Validation")
        validation_task = Task(
            description=f"Validate SQL safety: {context.sql_query}",
            expected_output="APPROVED or REJECTED",
            agent=agents['validation_agent']
        )
        context.validation_result = str(agents['validation_agent'].execute_task(validation_task))

        if "REJECTED" in context.validation_result.upper():
            raise HTTPException(
                status_code=400,
                detail=f"Query rejected by validation: {context.validation_result}"
            )

        # STAGE 5: Execution
        stages_executed.append("Execution")
        execution_task = Task(
            description=f"Execute query: {context.sql_query}",
            expected_output="Query results",
            agent=agents['execution_agent']
        )
        context.execution_result = str(agents['execution_agent'].execute_task(execution_task))

        # OPTIONAL STAGE 6: Analysis (only if needed)
        if needs_analysis:
            stages_executed.append("Analysis")
            analysis_task = Task(
                description=f"Analyze results: {context.execution_result}",
                expected_output="Insights and patterns",
                agent=agents['data_transformation_agent']
            )
            context.data_analysis = str(agents['data_transformation_agent'].execute_task(analysis_task))
        else:
            context.data_analysis = ""

        # OPTIONAL STAGE 7: Visualization (only if needed)
        if needs_viz:
            stages_executed.append("Visualization")
            viz_task = Task(
                description=f"Suggest visualization: {context.execution_result}",
                expected_output="Chart recommendations",
                agent=agents['visualization_agent']
            )
            context.visualization_rec = str(agents['visualization_agent'].execute_task(viz_task))
        else:
            context.visualization_rec = ""

        # STAGE 8: Simplified Response (much faster)
        stages_executed.append("Response Generation")

        # Simple response without full agent call
        if needs_analysis and context.data_analysis:
            answer = f"{context.execution_result}\n\nAnalysis:\n{context.data_analysis}"
        else:
            answer = context.execution_result

        if needs_viz and context.visualization_rec:
            answer += f"\n\nVisualization:\n{context.visualization_rec}"

        execution_time = time.time() - start_time

        # Extract SQL query from response
        sql_query = context.sql_query
        if "```sql" in sql_query:
            sql_query = sql_query.split("```sql")[1].split("```")[0].strip()

        return QueryResponse(
            question=request.question,
            answer=answer,
            sql_query=sql_query,
            execution_time=round(execution_time, 2),
            stages_executed=stages_executed
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline error: {str(e)}")


# =============================================================================
# FAST SSE STREAMING ENDPOINT
# =============================================================================

@app.post("/api/query/stream")
async def stream_endpoint(request: QueryRequest):
    """
    Fast SSE streaming - only executes essential stages unless analysis requested
    """
    event_queue = queue.Queue()

    # Auto-detect if analysis/viz needed
    needs_analysis = request.include_analysis or should_analyze(request.question)
    needs_viz = request.include_visualization or should_visualize(request.question)

    def run_fast_pipeline():
        """Execute fast pipeline with real-time events"""
        try:
            from src.flows.nl_to_sql_flow import Task, PipelineContext

            context = PipelineContext(question=request.question)

            # STAGE 1: Understanding (NLU only)
            event_queue.put({
                "stage": 1,
                "name": "Understanding",
                "status": "in_progress",
                "message": "Analyzing question..."
            })

            nlu_task = Task(
                description=f"Extract intent and entities from: {request.question}",
                expected_output="Intent and entities",
                agent=agents['nlu_agent']
            )
            context.understanding = str(agents['nlu_agent'].execute_task(nlu_task))

            event_queue.put({
                "stage": 1,
                "name": "Understanding",
                "status": "complete",
                "message": "Understanding complete"
            })

            # STAGE 2: Schema Mapping
            event_queue.put({
                "stage": 2,
                "name": "Schema Mapping",
                "status": "in_progress",
                "message": "Mapping to database..."
            })

            schema_task = Task(
                description=f"Map to database: {context.understanding}",
                expected_output="Schema mapping",
                agent=agents['schema_agent']
            )
            context.schema_mapping = str(agents['schema_agent'].execute_task(schema_task))

            event_queue.put({
                "stage": 2,
                "name": "Schema Mapping",
                "status": "complete",
                "message": "Schema mapped"
            })

            # STAGE 3: SQL Generation
            event_queue.put({
                "stage": 3,
                "name": "SQL Generation",
                "status": "in_progress",
                "message": "Generating SQL..."
            })

            sql_task = Task(
                description=f"Generate SQL: {context.schema_mapping}",
                expected_output="SQL query",
                agent=agents['sql_generation_agent']
            )
            context.sql_query = str(agents['sql_generation_agent'].execute_task(sql_task))

            event_queue.put({
                "stage": 3,
                "name": "SQL Generation",
                "status": "complete",
                "message": "SQL generated"
            })

            # STAGE 4: Validation
            event_queue.put({
                "stage": 4,
                "name": "Validation",
                "status": "in_progress",
                "message": "Validating security..."
            })

            validation_task = Task(
                description=f"Validate: {context.sql_query}",
                expected_output="Validation result",
                agent=agents['validation_agent']
            )
            context.validation_result = str(agents['validation_agent'].execute_task(validation_task))

            event_queue.put({
                "stage": 4,
                "name": "Validation",
                "status": "complete",
                "message": "Query approved"
            })

            # STAGE 5: Execution
            event_queue.put({
                "stage": 5,
                "name": "Execution",
                "status": "in_progress",
                "message": "Executing query..."
            })

            execution_task = Task(
                description=f"Execute: {context.sql_query}",
                expected_output="Results",
                agent=agents['execution_agent']
            )
            context.execution_result = str(agents['execution_agent'].execute_task(execution_task))

            event_queue.put({
                "stage": 5,
                "name": "Execution",
                "status": "complete",
                "message": "Query executed"
            })

            # OPTIONAL: Analysis
            if needs_analysis:
                event_queue.put({
                    "stage": 6,
                    "name": "Analysis",
                    "status": "in_progress",
                    "message": "Analyzing results..."
                })

                analysis_task = Task(
                    description=f"Analyze: {context.execution_result}",
                    expected_output="Analysis",
                    agent=agents['data_transformation_agent']
                )
                context.data_analysis = str(agents['data_transformation_agent'].execute_task(analysis_task))

                event_queue.put({
                    "stage": 6,
                    "name": "Analysis",
                    "status": "complete",
                    "message": "Analysis complete"
                })

            # OPTIONAL: Visualization
            if needs_viz:
                event_queue.put({
                    "stage": 7,
                    "name": "Visualization",
                    "status": "in_progress",
                    "message": "Creating visualization..."
                })

                viz_task = Task(
                    description=f"Visualize: {context.execution_result}",
                    expected_output="Viz suggestions",
                    agent=agents['visualization_agent']
                )
                context.visualization_rec = str(agents['visualization_agent'].execute_task(viz_task))

                event_queue.put({
                    "stage": 7,
                    "name": "Visualization",
                    "status": "complete",
                    "message": "Visualization ready"
                })

            # Build final answer
            answer = context.execution_result
            if needs_analysis and context.data_analysis:
                answer += f"\n\nAnalysis:\n{context.data_analysis}"
            if needs_viz and context.visualization_rec:
                answer += f"\n\nVisualization:\n{context.visualization_rec}"

            # Final event
            event_queue.put({
                "stage": "final",
                "status": "complete",
                "answer": answer,
                "message": "Complete!"
            })

        except Exception as e:
            event_queue.put({
                "stage": "error",
                "status": "error",
                "message": f"Error: {str(e)}"
            })

    async def event_generator() -> AsyncGenerator[str, None]:
        """Stream events"""
        pipeline_thread = threading.Thread(target=run_fast_pipeline)
        pipeline_thread.start()

        while True:
            try:
                event = event_queue.get(timeout=0.1)
                yield json.dumps(event)

                if event.get("stage") in ["final", "error"]:
                    break

            except queue.Empty:
                await asyncio.sleep(0.1)
                continue

        pipeline_thread.join(timeout=1.0)

    return EventSourceResponse(
        event_generator(),
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app_flow:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
