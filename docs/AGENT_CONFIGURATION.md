# Agent Configuration Guide

## Overview

The warehouse management system uses **YAML-based configuration** for defining AI agents. This makes it easy to read, modify, and maintain agent definitions without touching Python code.

## Configuration File

**Location:** `src/agents/agents.yaml`

All agent definitions are stored in this single YAML file, making it easy to:
- View all agents at a glance
- Modify agent behavior without code changes
- Share configurations across teams
- Version control agent definitions

## YAML Structure

```yaml
agents:
  agent_name:
    role: "Agent's Role Title"
    goal: "What the agent aims to achieve"
    backstory: |
      Multi-line description of the agent's
      capabilities, knowledge, and approach
    tools:
      - ToolName1
      - ToolName2
    verbose: true/false
    allow_delegation: true/false
```

## Available Tools

Tools that can be assigned to agents:

| Tool Name | Purpose |
|-----------|---------|
| `SQLQueryTool` | Execute dynamic SQL queries |
| `SchemaInspectionTool` | Inspect database schema |

## Agent Definitions

### 1. SQL Expert (`sql_expert`)

**Purpose:** Database query specialist

```yaml
sql_expert:
  role: "SQL Database Expert"
  goal: "Generate optimized SQL queries dynamically"
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  verbose: true
  allow_delegation: false
```

**Best for:**
- Direct SQL queries
- Complex JOINs and aggregations
- Database schema questions

### 2. Employee Specialist (`employee_specialist`)

**Purpose:** HR and employee information expert

```yaml
employee_specialist:
  role: "Employee Information Specialist"
  goal: "Answer employee-related questions"
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  verbose: true
  allow_delegation: false
```

**Best for:**
- Employee searches
- HR queries
- Staff statistics

### 3. Attendance Analyst (`attendance_analyst`)

**Purpose:** Time tracking and attendance expert

```yaml
attendance_analyst:
  role: "Attendance and Time Tracking Analyst"
  goal: "Answer attendance and work hours questions"
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  verbose: true
  allow_delegation: false
```

**Best for:**
- Attendance records
- Overtime tracking
- Work hour analysis

### 4. Location Expert (`location_expert`)

**Purpose:** Warehouse and facility information expert

```yaml
location_expert:
  role: "Warehouse Location and Operations Expert"
  goal: "Answer questions about sites and stores"
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  verbose: true
  allow_delegation: false
```

**Best for:**
- Store locations
- Facility details
- Geographic queries

### 5. Analytics Agent (`analytics_agent`)

**Purpose:** Business intelligence and reporting specialist

```yaml
analytics_agent:
  role: "Warehouse Analytics and Reporting Specialist"
  goal: "Generate analytical insights and reports"
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  verbose: true
  allow_delegation: false
```

**Best for:**
- Labor cost analysis
- Performance metrics
- Comparative reports

### 6. Coordinator (`coordinator`)

**Purpose:** Main orchestrator that delegates to specialists

```yaml
coordinator:
  role: "Warehouse Information Coordinator"
  goal: "Coordinate specialists or answer directly"
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  verbose: true
  allow_delegation: true  # KEY: Can delegate to other agents
```

**Best for:**
- Complex multi-faceted questions
- Questions requiring multiple agents
- General inquiries

## Configuration Parameters

### `role` (required)
- **Type:** String
- **Purpose:** The agent's job title/role
- **Example:** `"SQL Database Expert"`

### `goal` (required)
- **Type:** String
- **Purpose:** What the agent aims to accomplish
- **Example:** `"Answer questions by generating dynamic SQL queries"`

### `backstory` (required)
- **Type:** Multi-line string
- **Purpose:** Detailed description of agent's capabilities, knowledge, and approach
- **Format:** Use `|` for multi-line text in YAML
- **Example:**
  ```yaml
  backstory: |
    You are an expert in warehouse operations.
    You can answer questions about:
    - Employee information
    - Store locations
    - Performance metrics
  ```

### `tools` (required)
- **Type:** List of strings
- **Purpose:** Tools the agent has access to
- **Available:** `SQLQueryTool`, `SchemaInspectionTool`
- **Example:**
  ```yaml
  tools:
    - SQLQueryTool
    - SchemaInspectionTool
  ```

### `verbose` (optional, default: true)
- **Type:** Boolean
- **Purpose:** Whether to show agent's thinking process
- **Values:** `true` or `false`
- **Recommendation:** Keep `true` for debugging, `false` for production

### `allow_delegation` (optional, default: false)
- **Type:** Boolean
- **Purpose:** Whether agent can delegate tasks to other agents
- **Values:** `true` or `false`
- **Note:** Only `coordinator` should have this set to `true`

## Modifying Agent Configuration

### Example: Change Agent Behavior

**Before:**
```yaml
sql_expert:
  verbose: true
```

**After:**
```yaml
sql_expert:
  verbose: false  # Hide thinking process
```

### Example: Update Backstory

```yaml
employee_specialist:
  backstory: |
    You are an HR specialist with 10+ years of experience.

    Your expertise includes:
    - Talent acquisition and retention
    - Performance management
    - Employee relations

    Always provide empathetic, accurate responses.
```

### Example: Add New Capabilities

```yaml
analytics_agent:
  backstory: |
    You are a business analyst specializing in warehouse operations.

    NEW: You also have expertise in:
    - Predictive analytics
    - Machine learning for forecasting
    - Data visualization recommendations
```

## How It Works

### 1. Configuration Loading

```python
# config/agents.yaml is loaded
config = load_agent_config()
```

### 2. Agent Creation

```python
# Agent created from YAML config
agent = create_agent_from_config('sql_expert', config['agents']['sql_expert'])
```

### 3. Tool Mapping

```python
# Tool names from YAML mapped to actual tool instances
TOOL_REGISTRY = {
    'SQLQueryTool': SQLQueryTool,
    'SchemaInspectionTool': SchemaInspectionTool,
}
```

## Benefits of YAML Configuration

### 1. **Readability**
- Clean, human-readable format
- No Python syntax knowledge needed
- Easy to scan and understand

### 2. **Maintainability**
- All agents in one place
- Quick updates without code changes
- Version control friendly

### 3. **Flexibility**
- Change agent behavior without restarting
- A/B test different configurations
- Easy to experiment

### 4. **Collaboration**
- Non-developers can modify agents
- Product managers can adjust behavior
- Business users can tune responses

### 5. **Portability**
- Export/import configurations
- Share between environments
- Backup agent definitions

## Best Practices

### 1. Keep Backstories Focused
```yaml
# Good - Specific and actionable
backstory: |
  You analyze user questions and generate SQL queries.
  You NEVER use hardcoded queries.

# Bad - Too vague
backstory: "You help with stuff"
```

### 2. Provide Clear Examples
```yaml
backstory: |
  You can answer questions like:
  - "How many employees in Chicago?"
  - "Show overtime for last week"
  - "Compare store performance"
```

### 3. Document Tool Usage
```yaml
backstory: |
  You use sql_query_tool to write custom SQL.
  Use schema_inspection_tool when unsure about columns.
```

### 4. Set Appropriate Verbosity
```yaml
# Development
verbose: true   # See thinking process

# Production
verbose: false  # Cleaner output
```

### 5. Limit Delegation
```yaml
# Only coordinator should delegate
coordinator:
  allow_delegation: true

# Specialists should not delegate
sql_expert:
  allow_delegation: false
```

## Troubleshooting

### Agent Not Found
```
Error: Agent 'my_agent' not found in configuration
```
**Solution:** Check agent name matches key in `agents.yaml`

### Tool Not Found
```
Warning: Unknown tool 'InvalidTool' for agent 'sql_expert'
```
**Solution:** Use only tools from `TOOL_REGISTRY`: `SQLQueryTool`, `SchemaInspectionTool`

### YAML Syntax Error
```
yaml.scanner.ScannerError: mapping values are not allowed here
```
**Solution:** Check YAML indentation (use spaces, not tabs)

### Config File Not Found
```
FileNotFoundError: Agent configuration file not found
```
**Solution:** Ensure `src/agents/agents.yaml` exists

## Advanced Usage

### Custom Tool Registration

To add new tools to the registry:

```python
# src/agents/warehouse_agents.py
TOOL_REGISTRY = {
    'SQLQueryTool': SQLQueryTool,
    'SchemaInspectionTool': SchemaInspectionTool,
    'MyCustomTool': MyCustomTool,  # Add here
}
```

Then use in YAML:
```yaml
my_agent:
  tools:
    - MyCustomTool
```

### Environment-Specific Configs

```bash
# Development
src/agents/agents.dev.yaml

# Production
src/agents/agents.prod.yaml

# Testing
src/agents/agents.test.yaml
```

Load based on environment:
```python
env = os.getenv('ENV', 'dev')
config_path = Path(__file__).parent / f'agents.{env}.yaml'
```

### Config Validation

Add validation to ensure required fields:

```python
required_fields = ['role', 'goal', 'backstory', 'tools']
for field in required_fields:
    if field not in config:
        raise ValueError(f"Missing required field: {field}")
```

## Example Modifications

### Make Agent Less Verbose

```yaml
sql_expert:
  verbose: false  # Changed from true
```

### Adjust Agent Tone

```yaml
employee_specialist:
  backstory: |
    You are a friendly, empathetic HR specialist.
    Always be courteous and professional.
    Explain technical terms in simple language.
```

### Add Domain Knowledge

```yaml
analytics_agent:
  backstory: |
    You are a business analyst with expertise in:
    - Warehouse operations metrics
    - Supply chain KPIs
    - Labor efficiency analysis
    - Industry benchmarking standards
```

## Summary

✅ **YAML configuration provides:**
- Clean, readable agent definitions
- Easy modifications without code changes
- Better collaboration across teams
- Version control for agent behavior

✅ **File location:** `src/agents/agents.yaml`

✅ **Edit agents** by modifying YAML, no Python needed

✅ **Changes take effect** on next agent initialization
