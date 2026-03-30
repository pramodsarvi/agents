"""
NL-to-SQL Flow with Cost Tracking
Extends the base flow with comprehensive cost and token tracking
"""

import time
from typing import Dict, Any
from crewai import Crew
from src.flows.nl_to_sql_flow import NLToSQLFlow, PipelineContext
from src.utils.cost_tracker import cost_tracker


class NLToSQLFlowWithTracking(NLToSQLFlow):
    """
    Flow with integrated cost tracking
    Tracks tokens, API calls, and costs for every query
    """

    def __init__(self, agents: Dict[str, Any]):
        super().__init__(agents)
        self.start_time = None

    def kickoff(self, question: str = None, session_id: str = "default_session"):
        """
        Execute flow with cost tracking

        Args:
            question: User's natural language question
            session_id: Session identifier

        Returns:
            Final response with cost tracking logged
        """
        if question:
            self.question = question
        self.session_id = session_id

        # Track start time
        self.start_time = time.time()

        # Execute the flow
        result = super().kickoff(question=question, session_id=session_id)

        # Calculate duration
        duration = time.time() - self.start_time

        # Try to get usage metrics
        try:
            # Create a temporary Crew to calculate metrics
            # We'll use the agents that were actually used
            agent_list = [
                self.agents['nlu_agent'],
                self.agents['memory_agent'],
                self.agents['schema_agent'],
                self.agents['sql_generation_agent'],
                self.agents['validation_agent'],
                self.agents['execution_agent'],
                self.agents['data_transformation_agent'],
                self.agents['visualization_agent'],
                self.agents['response_agent']
            ]

            # Create a crew (just for metrics calculation)
            temp_crew = Crew(
                agents=agent_list,
                tasks=[],  # No tasks needed, just using agents
                verbose=False
            )

            # Calculate usage metrics
            usage_metrics = temp_crew.calculate_usage_metrics()

            # Log to cost tracker
            query_cost = cost_tracker.log_from_crew_metrics(
                question=self.question,
                usage_metrics=usage_metrics,
                model="gpt-4",  # Update based on your actual model
                duration_seconds=duration
            )

            # Print cost info
            print(f"\n💰 Cost Tracking:")
            print(f"   Tokens: {query_cost.total_tokens:,} "
                  f"(prompt: {query_cost.prompt_tokens:,}, "
                  f"completion: {query_cost.completion_tokens:,})")
            print(f"   Estimated Cost: ${query_cost.estimated_cost_usd:.6f}")
            print(f"   Duration: {query_cost.duration_seconds:.2f}s")
            print(f"   API Requests: {query_cost.successful_requests}")

            # Print running total
            summary = cost_tracker.get_summary()
            print(f"\n📊 Running Total:")
            print(f"   Total Queries: {summary['total_queries']}")
            print(f"   Total Cost: ${summary['total_cost_usd']:.6f}")
            print(f"   Avg Cost/Query: ${summary['avg_cost_per_query']:.6f}")

        except Exception as e:
            print(f"\n⚠️  Warning: Could not track costs: {str(e)}")

        return result


def create_pipeline_flow_with_tracking(agents: Dict[str, Any]):
    """
    Create the 8-stage pipeline flow with cost tracking

    Args:
        agents: Dictionary of agent instances

    Returns:
        NLToSQLFlowWithTracking instance ready for execution
    """
    return NLToSQLFlowWithTracking(agents)
