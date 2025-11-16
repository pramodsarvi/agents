# Dynamic SQL Query Generation - How It Works

## Overview

The warehouse management system now uses **dynamic SQL query generation** instead of hardcoded queries. This means the AI agents analyze your questions and generate custom SQL queries on-the-fly to get exactly the data you need.

## Key Changes

### Before (Hardcoded Queries)
```python
# Old approach - limited to predefined queries
def search_employees(self, query):
    sql = "SELECT * FROM v_active_employees WHERE position LIKE '%manager%'"
    # Fixed query, can't adapt to different questions
```

### After (Dynamic Queries)
```python
# New approach - generates queries based on the question
def search_employees(self, query):
    # Analyzes the question
    # Generates appropriate SQL dynamically
    # Can handle any employee-related question
```

## How It Works

### 1. SQLQueryTool - The Core Tool

The `SQLQueryTool` is the main tool that allows agents to write custom SQL queries:

```python
# Agent analyzes user's question
User asks: "How many employees work at the Los Angeles warehouse?"

# Agent generates appropriate SQL
SELECT COUNT(*) as employee_count
FROM employees e
JOIN stores s ON e.store_id = s.store_id
JOIN sites st ON s.site_id = st.site_id
WHERE st.city = 'Los Angeles' AND e.employment_status = 'active';

# Executes and returns results
```

**Key Features:**
- Accepts any valid SELECT query
- Has detailed schema information in its description
- Provides example query patterns
- Security: Only allows SELECT queries (no INSERT, UPDATE, DELETE)

### 2. SchemaInspectionTool - Understanding the Database

This new tool lets agents inspect the database schema:

```python
# Agent can ask: "What columns are in the employees table?"
# Tool returns: employee_id, first_name, last_name, position, department, etc.

# This helps agents write accurate queries
```

### 3. Specialized Query Tools

These tools provide natural language interfaces but can also generate SQL:

#### EmployeeQueryTool
- Understands natural language like "Find all forklift operators"
- Internally generates appropriate SQL based on the request
- Falls back to complex SQL when needed

#### AttendanceQueryTool
- Handles questions like "Who worked overtime this week?"
- Dynamically adjusts time periods (today, this week, this month)
- Generates custom SQL for complex attendance queries

#### LocationQueryTool
- Answers questions like "What stores are in California?"
- Searches across multiple criteria dynamically
- Can handle specific or general location queries

#### AnalyticsQueryTool
- Generates analytical queries for business questions
- Dynamically calculates KPIs and metrics
- Adapts time periods and groupings based on the question

## Agent Improvements

All agents now have enhanced capabilities:

### SQL Expert Agent
```python
role: "SQL Database Expert"
goal: "Analyze user questions and dynamically generate optimized SQL queries"

# What it does:
1. Understands your question
2. Determines which tables/columns to use
3. Writes appropriate SELECT query with JOINs, WHERE, aggregations
4. Executes and explains results

# Tools: SQLQueryTool, SchemaInspectionTool
```

### Employee Specialist
```python
role: "Employee Information Specialist"
goal: "Answer any question about employees by generating appropriate queries dynamically"

# Can answer:
- "Find employees by name, position, department, or any criteria"
- "How many employees in each department?"
- "Show me employees hired in 2023"

# Tools: EmployeeQueryTool, SQLQueryTool, SchemaInspectionTool
```

### Attendance Analyst
```python
role: "Attendance and Time Tracking Analyst"
goal: "Answer any question about attendance by generating appropriate queries dynamically"

# Can answer:
- "Who worked overtime last month?"
- "Show me attendance patterns for store 5"
- "Calculate total hours worked by department"

# Tools: AttendanceQueryTool, SQLQueryTool, SchemaInspectionTool
```

### Location Expert
```python
role: "Warehouse Location and Operations Expert"
goal: "Answer any question about sites and stores by generating appropriate queries dynamically"

# Can answer:
- "Which warehouses have capacity over 100,000 sq ft?"
- "Find all distribution centers in Texas"
- "Show me stores with more than 20 employees"

# Tools: LocationQueryTool, SQLQueryTool, SchemaInspectionTool
```

### Analytics Agent
```python
role: "Warehouse Analytics and Reporting Specialist"
goal: "Answer any analytical question by generating appropriate queries and reports dynamically"

# Can answer:
- "Compare labor costs between regions"
- "What's the average overtime by store type?"
- "Show me productivity trends for Q1"

# Tools: AnalyticsQueryTool, SQLQueryTool, SchemaInspectionTool
```

### Coordinator
```python
role: "Warehouse Information Coordinator"
goal: "Answer any question by generating queries or delegating to specialists"

# Strategy:
1. Simple questions → Answers directly with generated queries
2. Complex questions → Delegates to specialist agents
3. Multi-faceted questions → Coordinates multiple specialists

# Tools: All query tools + ability to delegate
```

## Examples of Dynamic Query Generation

### Example 1: Employee Count by Department

**Question:** "How many employees are in each department?"

**What the agent does:**
```python
# Agent analyzes question:
- Need: COUNT of employees
- Grouping: By department
- Source: employees table

# Generates query:
SELECT department, COUNT(*) as employee_count
FROM employees
WHERE employment_status = 'active'
GROUP BY department
ORDER BY employee_count DESC;
```

### Example 2: Top Overtime Employees

**Question:** "Who are the top 5 employees with most overtime hours this month?"

**What the agent does:**
```python
# Agent analyzes question:
- Need: Employee names + overtime hours
- Time period: This month (INTERVAL '30 days')
- Ordering: DESC by overtime
- Limit: 5

# Generates query:
SELECT
    e.first_name || ' ' || e.last_name as employee_name,
    e.position,
    s.store_name,
    SUM(pr.overtime_hours) as total_overtime
FROM punch_records pr
JOIN employees e ON pr.employee_id = e.employee_id
JOIN stores s ON pr.store_id = s.store_id
WHERE pr.punch_date >= CURRENT_DATE - INTERVAL '30 days'
    AND pr.overtime_hours > 0
GROUP BY e.employee_id, e.first_name, e.last_name, e.position, s.store_name
ORDER BY total_overtime DESC
LIMIT 5;
```

### Example 3: Store Performance Comparison

**Question:** "Compare average shift hours between warehouse types"

**What the agent does:**
```python
# Agent analyzes question:
- Need: Average shift hours
- Grouping: By store_type
- Comparison: Statistical aggregation

# Generates query:
SELECT
    s.store_type,
    COUNT(DISTINCT s.store_id) as store_count,
    COUNT(pr.punch_id) as total_shifts,
    ROUND(AVG(pr.total_hours), 2) as avg_shift_hours,
    ROUND(MIN(pr.total_hours), 2) as min_shift_hours,
    ROUND(MAX(pr.total_hours), 2) as max_shift_hours
FROM stores s
LEFT JOIN employees e ON s.store_id = e.store_id
LEFT JOIN punch_records pr ON e.employee_id = pr.employee_id
    AND pr.punch_date >= CURRENT_DATE - INTERVAL '30 days'
    AND pr.punch_out_time IS NOT NULL
GROUP BY s.store_type
ORDER BY avg_shift_hours DESC;
```

## Security Features

The system maintains security while being flexible:

1. **Read-Only Queries**: Only SELECT queries allowed
   ```python
   # Blocked:
   DELETE FROM employees WHERE ...
   UPDATE employees SET ...
   DROP TABLE employees;

   # Allowed:
   SELECT * FROM employees WHERE ...
   ```

2. **Keyword Filtering**: Dangerous SQL keywords are blocked
   ```python
   dangerous_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER',
                         'CREATE', 'TRUNCATE', 'EXEC', 'EXECUTE']
   ```

3. **Parameterized Queries**: Uses proper SQL parameterization for user inputs

## Benefits

### 1. Unlimited Flexibility
- Can answer ANY question about your data
- Not limited to predefined queries
- Adapts to new use cases automatically

### 2. Natural Language Understanding
- Ask questions in plain English
- Agent translates to appropriate SQL
- No need to know SQL syntax

### 3. Complex Queries Support
- Multi-table JOINs
- Aggregations and grouping
- Time-based filtering
- Statistical calculations

### 4. Intelligent Routing
- Specialized agents use appropriate tools
- Coordinator delegates when needed
- Optimal query generation for each question type

## Testing Dynamic Queries

### Simple Test
```python
from warehouse_crew import WarehouseCrew

crew = WarehouseCrew()

# The agent will dynamically generate appropriate SQL
answer = crew.process_question("How many employees work at store 5?")
```

### Complex Test
```python
# Multi-criteria question requiring custom SQL
answer = crew.process_question(
    "Show me employees in the shipping department who worked more than "
    "40 hours last week, sorted by total hours"
)
# Agent analyzes and generates:
# - Time filter for "last week"
# - Department filter for "shipping"
# - Hours filter for "> 40"
# - Sorting by total hours
```

### Analytics Test
```python
# Complex analytical question
answer = crew.process_question(
    "Compare labor costs between distribution centers and warehouses "
    "for the last month, include overtime breakdown"
)
# Agent generates analytical query with:
# - Store type grouping
# - Time period filtering
# - Cost calculations
# - Overtime vs regular breakdown
```

## Verbose Mode

When running queries, you can see the agent's thinking process:

```
User Question: "How many employees in operations?"

Agent Thinking:
- Analyzing question type: Employee count query
- Required data: COUNT of employees
- Filter: department = 'operations'
- Generating SQL...

Generated Query:
SELECT COUNT(*) as employee_count
FROM employees
WHERE department = 'Operations'
AND employment_status = 'active';

Executing query...

Result: 45 employees
```

## Best Practices

### For Users

1. **Be Specific**: More details = better queries
   - Bad: "Show employees"
   - Good: "Show employees in Chicago hired after 2023"

2. **Use Natural Language**: No need to think in SQL
   - "How many employees worked overtime yesterday?"
   - "Find all managers in California"

3. **Ask Complex Questions**: The system can handle them
   - "Compare average work hours across all store types for Q1"

### For Developers

1. **Schema Awareness**: Keep schema descriptions updated
2. **Tool Descriptions**: Provide clear examples in tool descriptions
3. **Error Handling**: Queries may fail, handle gracefully
4. **Testing**: Test with diverse question types

## Comparison: Before vs After

| Aspect | Before (Hardcoded) | After (Dynamic) |
|--------|-------------------|-----------------|
| Flexibility | Limited to predefined queries | Handles any question |
| Adaptability | Need code changes for new queries | Adapts automatically |
| Complexity | Simple queries only | Complex multi-table queries |
| User Experience | Must match query patterns | Natural language |
| Maintenance | High - update queries often | Low - schema driven |
| Coverage | ~10-20 query patterns | Unlimited |

## Troubleshooting

### Query Fails
```python
# Agent will:
1. Check schema with SchemaInspectionTool
2. Adjust query based on actual columns
3. Retry with corrected query
```

### Unexpected Results
```python
# Verbose mode shows:
- Generated SQL
- Execution details
- Result interpretation
# Help you understand and refine questions
```

### Performance Issues
```python
# Agent considers:
- Using views for common patterns
- Adding LIMIT clauses
- Optimizing JOINs
- Using indexes
```

## Future Enhancements

Possible improvements to the dynamic query system:

1. **Query Caching**: Cache frequently used query patterns
2. **Query Optimization**: Suggest index improvements
3. **Query Explanation**: Explain generated queries to users
4. **Historical Learning**: Learn from past successful queries
5. **Performance Monitoring**: Track and optimize slow queries

## Conclusion

The dynamic SQL query generation system provides:
- **Unlimited flexibility** to answer any data question
- **Natural language** interface for ease of use
- **Security** through read-only enforcement
- **Intelligence** through AI-powered query generation
- **Scalability** to handle complex business questions

Your warehouse management system can now answer questions you haven't even thought to ask yet!
