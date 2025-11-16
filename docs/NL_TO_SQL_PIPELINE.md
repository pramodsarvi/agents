# Intelligent NL-to-SQL Pipeline Architecture

## Overview

The warehouse management system now includes an **intelligent NL-to-SQL pipeline** composed of 11 specialized agents that work together to convert natural language questions into SQL queries, execute them, and deliver insightful, conversational responses.

This pipeline represents a sophisticated approach to natural language database querying, with each agent handling a specific stage of the process.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER QUESTION                                │
│              "Who has the most overtime this month?"                 │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR AGENT                                │
│          (Coordinates the entire pipeline)                           │
└────────────────────────────┬────────────────────────────────────────┘
                             │
        ┌────────────────────┴────────────────────┐
        │                                         │
        ▼                                         ▼
┌──────────────────┐                    ┌──────────────────┐
│  MEMORY AGENT    │                    │    NLU AGENT     │
│ (Context check)  │                    │ (Parse intent)   │
└────────┬─────────┘                    └────────┬─────────┘
         │                                       │
         └────────────────┬──────────────────────┘
                          ▼
                 ┌──────────────────┐
                 │  SCHEMA AGENT    │
                 │ (Map to tables)  │
                 └────────┬─────────┘
                          ▼
              ┌──────────────────────┐
              │ SQL GENERATION AGENT │
              │  (Generate query)    │
              └────────┬─────────────┘
                       ▼
        ┌──────────────────────────────┐
        │     VALIDATION AGENT         │
        │ (Safety & performance check) │
        └────────┬─────────────────────┘
                 ▼
        ┌──────────────────┐
        │ EXECUTION AGENT  │
        │  (Run query)     │
        └────────┬─────────┘
                 │
    ┌────────────┴────────────┐
    │                         │
    ▼                         ▼
┌───────────────────┐  ┌──────────────────────┐
│ DATA TRANSFORM    │  │ VISUALIZATION AGENT  │
│    AGENT          │  │  (Chart suggestions) │
│ (Analyze results) │  │                      │
└────────┬──────────┘  └──────────┬───────────┘
         │                        │
         └────────────┬───────────┘
                      ▼
              ┌──────────────────┐
              │  RESPONSE AGENT  │
              │ (Final answer)   │
              └────────┬─────────┘
                       ▼
              ┌──────────────────┐
              │  MEMORY AGENT    │
              │ (Update context) │
              └────────┬─────────┘
                       ▼
         ┌─────────────────────────────┐
         │    CONVERSATIONAL ANSWER     │
         │  (With insights & viz recs)  │
         └──────────────────────────────┘

              ERROR AGENT monitors all stages →
```

## Pipeline Agents

### 1. **Orchestrator Agent**
**Role:** Master coordinator of the entire pipeline

**Responsibilities:**
- Receives user questions
- Determines optimal pipeline path (simple vs. complex)
- Delegates to appropriate agents in sequence
- Manages parallel processing where possible
- Coordinates error recovery
- Returns final response to user

**Key Features:**
- Can short-circuit the pipeline for simple questions
- Runs independent stages in parallel (NLU + Memory, Analysis + Visualization)
- Only agent with `allow_delegation: true`
- Has direct access to SQLQueryTool and SchemaInspectionTool for simple queries

### 2. **NLU Agent** (Natural Language Understanding)
**Role:** Parse and understand user questions

**Responsibilities:**
- Identify user intent (retrieve, aggregate, compare, analyze)
- Extract entities (names, departments, dates, locations)
- Determine filters, conditions, and time ranges
- Identify output format requirements
- Recognize ambiguities

**Example Parsing:**
- "Who's working right now?" → Intent: retrieve, Time: NOW(), Entity: employees
- "Show me top performers last month" → Intent: rank, Time: last month, Metric: performance
- "Compare overtime between warehouses" → Intent: compare, Metric: overtime, Group: warehouse type

**Tools:** SchemaInspectionTool

### 3. **Schema Agent**
**Role:** Map natural language to database schema

**Responsibilities:**
- Map entities to tables and columns
- Identify required JOINs
- Determine column selections
- Map time expressions to SQL date functions
- Translate business terms to database terms

**Example Mappings:**
- "California stores" → `stores WHERE state='CA'`
- "overtime" → `SUM(overtime_hours) FROM punch_records`
- "current workers" → `punch_records WHERE punch_out_time IS NULL`
- "last month" → `DATE_TRUNC('month', CURRENT_DATE - INTERVAL '1 month')`

**Tools:** SchemaInspectionTool

### 4. **SQL Generation Agent**
**Role:** Generate optimized SQL queries

**Responsibilities:**
- Write efficient SELECT queries
- Create complex JOINs (INNER, LEFT, multiple tables)
- Build advanced WHERE clauses
- Add GROUP BY with HAVING for aggregations
- Use window functions (ROW_NUMBER, RANK)
- Optimize query performance

**Best Practices:**
- Use table aliases
- Qualify all column names in JOINs
- Add ORDER BY for consistency
- Use LIMIT when appropriate
- Format queries for readability
- NEVER generate DML/DDL (only SELECT)

**Tools:** SchemaInspectionTool

### 5. **Validation Agent**
**Role:** Validate queries for safety and performance

**Responsibilities:**
- **Security:** Block dangerous keywords (DROP, DELETE, etc.)
- **Performance:** Check for missing LIMIT, inefficient operations
- **Correctness:** Verify tables/columns exist, JOINs are complete
- Provide approval status: APPROVED, APPROVED_WITH_WARNINGS, REJECTED

**Validation Checklist:**
- ✓ Only SELECT statements
- ✓ No SQL injection patterns
- ✓ Reasonable result limits
- ✓ All referenced tables/columns exist
- ✓ JOIN conditions complete
- ✓ GROUP BY includes all non-aggregated columns

**Tools:** SchemaInspectionTool

### 6. **Execution Agent**
**Role:** Execute validated SQL queries

**Responsibilities:**
- Verify query validation status
- Execute queries using SQLQueryTool
- Monitor execution time
- Capture results or errors
- Format results for readability
- Provide execution metadata

**Error Handling:**
- Syntax errors → Report specific issue
- Timeout → Suggest optimization
- No results → Clear message
- Too many results → Suggest filters

**Tools:** SQLQueryTool

### 7. **Data Transformation Agent**
**Role:** Analyze and transform raw query results

**Responsibilities:**
- Calculate statistics (averages, percentiles)
- Identify patterns and trends
- Detect outliers and anomalies
- Add business context to numbers
- Calculate derived metrics (percentages, ratios)
- Segment data meaningfully

**Example Transformation:**
```
Raw result: 156 employees

Transformed insight:
"The warehouse employs 156 staff members across 12 departments,
with Shipping (42 employees, 27%) and Receiving (38 employees, 24%)
being the largest departments."
```

**Tools:** None (works with execution results)

### 8. **Visualization Agent**
**Role:** Recommend appropriate data visualizations

**Responsibilities:**
- Recommend chart types based on data
- Suggest axes and labels
- Provide color scheme recommendations
- Highlight key data points
- Offer alternative visualization options

**Chart Recommendations:**
- Time series → Line charts or area charts
- Comparisons → Bar charts or column charts
- Proportions → Pie charts (max 6 slices)
- Rankings → Horizontal bar charts
- Geographic → Maps or regional charts

**Tools:** None (works with result metadata)

### 9. **Response Agent**
**Role:** Generate conversational responses

**Responsibilities:**
- Create clear, natural language answers
- Combine data, insights, and visualizations
- Structure responses logically
- Maintain professional yet conversational tone
- Suggest follow-up questions

**Response Structure:**
1. Direct answer first (key numbers and facts)
2. Supporting details (breakdown, context)
3. Insights and analysis (trends, patterns)
4. Visualization recommendation
5. Follow-up suggestions (optional)

**Tools:** None (synthesizes information)

### 10. **Memory Agent**
**Role:** Manage conversation context and history

**Responsibilities:**
- Track conversation history
- Maintain context state
- Resolve references ("them", "that store", "last month")
- Carry over filters from previous queries
- Enable natural follow-up questions

**Example Context Resolution:**
```
Q1: "How many employees in Chicago?"
A1: "42 employees in Chicago"

Q2: "What about their overtime?"
→ Resolve: "their" = Chicago employees, maintain location filter
```

**Tools:** SchemaInspectionTool

### 11. **Error Agent**
**Role:** Error detection and recovery throughout pipeline

**Responsibilities:**
- Monitor all pipeline stages for errors
- Diagnose issues with helpful explanations
- Provide recovery strategies
- Auto-correct common mistakes
- Learn from errors to prevent recurrence

**Error Detection Coverage:**
- NLU errors (ambiguous questions)
- Schema mapping errors (unknown entities)
- SQL generation errors (syntax issues)
- Validation errors (security violations)
- Execution errors (timeouts, no results)

**Tools:** SchemaInspectionTool

## Pipeline Execution Flow

### Simple Question Example

**Question:** "How many employees in California?"

```
1. ORCHESTRATOR receives question
2. NLU extracts: Intent=count, Entity=employees, Filter=California
3. SCHEMA maps: employees table, WHERE state='CA'
4. SQL GENERATION creates: SELECT COUNT(*) FROM employees WHERE state='CA'
5. VALIDATION approves query
6. EXECUTION runs query → Result: 47
7. DATA TRANSFORM adds context: "47 employees across 8 locations"
8. RESPONSE generates: "There are 47 employees in California, distributed across 8 locations..."
9. MEMORY updates context with California as current focus
```

### Complex Question Example

**Question:** "Compare overtime between warehouse types last quarter"

```
1. ORCHESTRATOR receives complex question
2. MEMORY checks context (no prior context)
3. NLU extracts:
   - Intent: compare
   - Metric: overtime
   - Group: warehouse type
   - Time: last quarter (Q4 2024)
4. SCHEMA maps:
   - Tables: stores, punch_records
   - JOIN: stores.store_id = punch_records.store_id
   - Aggregate: SUM(overtime_hours)
   - Group: store_type
   - Filter: punch_date >= '2024-10-01' AND < '2025-01-01'
5. SQL GENERATION creates complex query with JOIN and GROUP BY
6. VALIDATION approves with performance note
7. EXECUTION runs query
8. DATA TRANSFORM analyzes:
   - Warehouses: 1,245 hours (avg 34%)
   - Distribution Centers: 892 hours (avg 28%)
   - Fulfillment Centers: 567 hours (avg 18%)
9. VISUALIZATION recommends:
   - Primary: Grouped bar chart
   - Alternative: Stacked column chart
10. RESPONSE generates comprehensive answer with insights
11. MEMORY stores: warehouse types, last quarter, overtime focus
```

### Follow-up Question Example

**Question 1:** "Show top 5 employees by hours worked"
**Question 2:** "What about their overtime?"

```
QUESTION 1 FLOW:
1. Standard pipeline execution
2. MEMORY stores: top 5 employees (IDs: 12, 45, 78, 91, 103)

QUESTION 2 FLOW:
1. ORCHESTRATOR invokes MEMORY first
2. MEMORY resolves:
   - "their" = employees 12, 45, 78, 91, 103 from previous query
   - Carry over: employee filter
3. NLU extracts: Metric=overtime
4. SCHEMA maps: SUM(overtime_hours) from punch_records
5. SQL GENERATION adds: WHERE employee_id IN (12, 45, 78, 91, 103)
6. Rest of pipeline continues normally
```

## Error Handling Examples

### Unknown Entity Error

```
Question: "How many workers in Texas?"
ERROR: Table 'workers' doesn't exist

ERROR AGENT Response:
"I couldn't find a table named 'workers' in the database.

Did you mean:
- 'employees' (staff member records)
- 'punch_records' (time tracking data)

Would you like me to rephrase your question using 'employees'?"
```

### Ambiguous Question Error

```
Question: "Show me the managers"

NLU AGENT Response:
"I need clarification on your question about managers.

Would you like to:
1. List all employees with 'Manager' in their position title
2. Show store managers from the stores table
3. See who manages specific departments

Please specify which managers you're interested in."
```

### Query Timeout Error

```
Question: "Show all punch records"

EXECUTION AGENT Error: Query timeout (>10 seconds)

ERROR AGENT Response:
"This query is taking too long because the punch_records table has 10,000+ rows.

Suggestions:
1. Add a date range filter (e.g., 'last month', 'this week')
2. Filter by specific store or employee
3. Add a LIMIT to restrict results (e.g., 'top 100')

Would you like me to add a date filter for the last 30 days?"
```

## Usage Guide

### Using the Orchestrator (Recommended)

The orchestrator handles the entire pipeline automatically:

```python
from src.agents.warehouse_agents import create_orchestrator_agent
from crewai import Crew, Task

# Create orchestrator
orchestrator = create_orchestrator_agent()

# Create task
task = Task(
    description="How many employees work in California?",
    agent=orchestrator,
    expected_output="A detailed answer with employee count and insights"
)

# Create crew
crew = Crew(
    agents=[orchestrator],
    tasks=[task],
    verbose=True
)

# Execute
result = crew.kickoff()
print(result)
```

### Using Individual Pipeline Agents

For custom pipeline implementations:

```python
from src.agents.warehouse_agents import (
    create_nlu_agent,
    create_schema_agent,
    create_sql_generation_agent,
    create_validation_agent,
    create_execution_agent,
    create_response_agent
)

# Create agents
nlu = create_nlu_agent()
schema = create_schema_agent()
sql_gen = create_sql_generation_agent()
validator = create_validation_agent()
executor = create_execution_agent()
responder = create_response_agent()

# Create sequential tasks
task1 = Task(description="Parse: How many employees in CA?", agent=nlu)
task2 = Task(description="Map entities to schema", agent=schema)
task3 = Task(description="Generate SQL query", agent=sql_gen)
task4 = Task(description="Validate query", agent=validator)
task5 = Task(description="Execute query", agent=executor)
task6 = Task(description="Generate response", agent=responder)

# Create crew with pipeline
crew = Crew(
    agents=[nlu, schema, sql_gen, validator, executor, responder],
    tasks=[task1, task2, task3, task4, task5, task6],
    verbose=True
)

result = crew.kickoff()
```

### Using All Agents Combined

For maximum flexibility:

```python
from src.agents.warehouse_agents import create_all_agents_combined

# Get all 17 agents (6 legacy + 11 pipeline)
all_agents = create_all_agents_combined()

# Access specific agents
orchestrator = all_agents['orchestrator']
sql_expert = all_agents['sql_expert']  # Legacy agent
nlu = all_agents['nlu_agent']  # Pipeline agent
```

## Configuration

All 11 pipeline agents are configured in [src/agents/agents.yaml](../src/agents/agents.yaml).

### Modifying Agent Behavior

Edit the YAML file to customize agents:

```yaml
# Make orchestrator less verbose
orchestrator:
  verbose: false  # Changed from true

# Adjust NLU agent backstory
nlu_agent:
  backstory: |
    You are an expert in understanding business questions...
    [Your custom instructions]
```

Changes take effect on next agent initialization.

## Performance Characteristics

### Simple Questions
- **Pipeline stages:** 5-7 (skips unnecessary stages)
- **Execution time:** 2-5 seconds
- **Agents invoked:** ~4-6 agents

### Complex Questions
- **Pipeline stages:** 10-11 (full pipeline)
- **Execution time:** 5-10 seconds
- **Agents invoked:** All 11 agents

### Follow-up Questions
- **Pipeline stages:** 6-8 (memory-enhanced)
- **Execution time:** 3-6 seconds
- **Agents invoked:** ~5-7 agents (memory shortcut)

## Benefits of Pipeline Architecture

### 1. **Separation of Concerns**
Each agent has a single, well-defined responsibility, making the system easier to understand, test, and maintain.

### 2. **Modularity**
Agents can be improved, replaced, or extended independently without affecting the rest of the pipeline.

### 3. **Error Isolation**
Errors are contained and handled at specific pipeline stages, making debugging easier.

### 4. **Parallel Processing**
Independent stages (NLU + Memory, Analysis + Visualization) can run simultaneously for better performance.

### 5. **Context Awareness**
Memory agent enables natural follow-up questions and conversational interactions.

### 6. **Comprehensive Error Handling**
Error agent monitors all stages and provides helpful recovery strategies.

### 7. **Rich Insights**
Data transformation and visualization agents add business context and actionable recommendations.

### 8. **Flexibility**
Orchestrator can adapt the pipeline path based on question complexity.

## Comparison: Legacy vs Pipeline

| Feature | Legacy Agents | Pipeline Agents |
|---------|---------------|-----------------|
| **Architecture** | 6 specialist agents | 11 pipeline agents |
| **Coordination** | Simple delegation | Sophisticated orchestration |
| **Context** | None | Memory agent tracks history |
| **Error Handling** | Basic try/catch | Dedicated error agent |
| **Insights** | Query results only | Analysis + visualization recs |
| **Follow-ups** | Each question independent | Context-aware follow-ups |
| **Responses** | Technical | Conversational |
| **Use Case** | Direct SQL queries | Natural language conversations |

## Best Practices

### 1. Use Orchestrator for User-Facing Applications
Let the orchestrator manage the pipeline - it knows when to use shortcuts and when to run the full pipeline.

### 2. Monitor Error Agent Output
The error agent provides valuable insights into common issues and user confusion points.

### 3. Tune Verbosity Based on Environment
- **Development:** `verbose: true` (see agent thinking)
- **Production:** `verbose: false` (cleaner output)

### 4. Leverage Memory for Multi-Turn Conversations
Design your application to maintain conversation state across multiple questions.

### 5. Use Validation Agent Warnings
Performance warnings from the validation agent help identify slow queries early.

## Future Enhancements

Potential improvements to the pipeline:

1. **Query Caching Agent** - Cache common queries for faster responses
2. **Learning Agent** - Learn from user feedback to improve over time
3. **Explanation Agent** - Explain how SQL queries work in plain language
4. **Suggestion Agent** - Proactively suggest related questions
5. **Optimization Agent** - Analyze and optimize slow queries
6. **Export Agent** - Export results to CSV, Excel, PDF formats

## Summary

The NL-to-SQL pipeline architecture provides a sophisticated, production-ready system for converting natural language questions into SQL queries and delivering insightful, conversational responses.

**Key Components:**
- 11 specialized agents, each with a focused responsibility
- Intelligent orchestrator that adapts pipeline execution
- Context-aware memory for follow-up questions
- Comprehensive error handling and recovery
- Rich insights with visualization recommendations

**Configuration:**
- All agents defined in YAML: [src/agents/agents.yaml](../src/agents/agents.yaml)
- Easy to modify without code changes
- Factory functions in [warehouse_agents.py](../src/agents/warehouse_agents.py)

**Next Steps:**
1. Review agent configurations in agents.yaml
2. Test the orchestrator with sample questions
3. Customize agent backstories for your domain
4. Monitor error agent output for improvement opportunities
