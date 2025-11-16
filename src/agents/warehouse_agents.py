"""
Warehouse Management AI - Pipeline Agents
Clean, modular architecture - agents handle everything dynamically
"""

import yaml
from pathlib import Path
from crewai import Agent
from src.tools import SQLQueryTool, SchemaInspectionTool


# Tool registry
TOOL_REGISTRY = {
    'SQLQueryTool': SQLQueryTool,
    'SchemaInspectionTool': SchemaInspectionTool,
}


def load_agent_config():
    """Load agent configuration from YAML"""
    config_path = Path(__file__).parent / 'agents.yaml'

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration not found: {config_path}")

    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def create_agent_from_config(agent_name: str, config: dict) -> Agent:
    """
    Create agent from YAML configuration dynamically

    Args:
        agent_name: Agent identifier
        config: Configuration from YAML

    Returns:
        Configured Agent instance
    """
    # Resolve tools
    tools = []
    for tool_name in config.get('tools', []):
        if tool_name in TOOL_REGISTRY:
            tools.append(TOOL_REGISTRY[tool_name]())

    return Agent(
        role=config['role'],
        goal=config['goal'],
        backstory=config['backstory'],
        tools=tools,
        verbose=config.get('verbose', True),
        allow_delegation=config.get('allow_delegation', False)
    )


# =============================================================================
# PIPELINE AGENTS - Handle Everything Dynamically
# =============================================================================

def create_nlu_agent() -> Agent:
    """Stage 1: Understands ANY user question dynamically"""
    config = load_agent_config()
    return create_agent_from_config('nlu_agent', config['agents']['nlu_agent'])


def create_memory_agent() -> Agent:
    """Stage 1b: Tracks ANY conversation context dynamically"""
    config = load_agent_config()
    return create_agent_from_config('memory_agent', config['agents']['memory_agent'])


def create_schema_agent() -> Agent:
    """Stage 2: Maps ANY query to database schema dynamically"""
    config = load_agent_config()
    return create_agent_from_config('schema_agent', config['agents']['schema_agent'])


def create_sql_generation_agent() -> Agent:
    """Stage 3: Generates SQL for ANY question dynamically"""
    config = load_agent_config()
    return create_agent_from_config('sql_generation_agent', config['agents']['sql_generation_agent'])


def create_validation_agent() -> Agent:
    """Stage 4: Validates ALL queries (SECURITY - ALWAYS RUNS)"""
    config = load_agent_config()
    return create_agent_from_config('validation_agent', config['agents']['validation_agent'])


def create_execution_agent() -> Agent:
    """Stage 5: Executes validated queries safely"""
    config = load_agent_config()
    return create_agent_from_config('execution_agent', config['agents']['execution_agent'])


def create_data_transformation_agent() -> Agent:
    """Stage 6a: Analyzes ANY data dynamically"""
    config = load_agent_config()
    return create_agent_from_config('data_transformation_agent', config['agents']['data_transformation_agent'])


def create_visualization_agent() -> Agent:
    """Stage 6b: Recommends visualizations for ANY data dynamically"""
    config = load_agent_config()
    return create_agent_from_config('visualization_agent', config['agents']['visualization_agent'])


def create_response_agent() -> Agent:
    """Stage 7: Generates natural responses for ANY query dynamically"""
    config = load_agent_config()
    return create_agent_from_config('response_agent', config['agents']['response_agent'])


def create_error_agent() -> Agent:
    """Error handling: Handles ANY error gracefully and dynamically"""
    config = load_agent_config()
    return create_agent_from_config('error_agent', config['agents']['error_agent'])


def create_orchestrator_agent() -> Agent:
    """Orchestrator: Coordinates pipeline for ANY query dynamically"""
    config = load_agent_config()
    return create_agent_from_config('orchestrator', config['agents']['orchestrator'])


# =============================================================================
# FACTORY FUNCTION
# =============================================================================

def create_all_pipeline_agents():
    """
    Create all 11 pipeline agents

    Returns:
        Dictionary of agent_name -> Agent instance

    Agents handle EVERYTHING dynamically - no hardcoding!
    """
    return {
        'nlu_agent': create_nlu_agent(),
        'memory_agent': create_memory_agent(),
        'schema_agent': create_schema_agent(),
        'sql_generation_agent': create_sql_generation_agent(),
        'validation_agent': create_validation_agent(),
        'execution_agent': create_execution_agent(),
        'data_transformation_agent': create_data_transformation_agent(),
        'visualization_agent': create_visualization_agent(),
        'response_agent': create_response_agent(),
        'error_agent': create_error_agent(),
        'orchestrator': create_orchestrator_agent()
    }
