# CrewAI Architecture for Warehouse Management

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                    (warehouse_crew.py)                          │
│                                                                 │
│  Interactive CLI / Programmatic API                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    WAREHOUSE CREW                               │
│                  (Agent Orchestration)                          │
└───┬─────────────┬──────────────┬──────────────┬────────────┬───┘
    │             │              │              │            │
    ▼             ▼              ▼              ▼            ▼
┌────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│  SQL   │  │Employee  │  │Attendance│  │Location  │  │Analytics │
│ Expert │  │Specialist│  │ Analyst  │  │  Expert  │  │  Agent   │
└───┬────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘
    │            │             │             │             │
    └────────────┴─────────────┴─────────────┴─────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  COORDINATOR    │
                    │     AGENT       │
                    │  (Orchestrates) │
                    └────────┬────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      TOOLS LAYER                                │
├──────────────┬───────────────┬──────────────┬──────────────────┤
│ SQLQueryTool │EmployeeSearch │ AttendanceTool│ StoreLocationTool│
│              │     Tool      │               │                  │
└──────────────┴───────────────┴───────────────┴──────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              DATABASE CONNECTION MANAGER                        │
│                  (psycopg2 + Connection Pool)                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   POSTGRESQL DATABASE                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  sites   │  │  stores  │  │employees │  │  punch_  │       │
│  │          │  │          │  │          │  │ records  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. User Interface Layer

**File**: `warehouse_crew.py`

- Interactive CLI with rich formatting
- Programmatic API for integration
- Question routing and agent selection
- Response formatting and display

### 2. Agent Layer

**File**: `agents/warehouse_agents.py`

Each agent has:
- **Role**: Specific domain expertise
- **Goal**: What it aims to accomplish
- **Backstory**: Context and knowledge
- **Tools**: Available database tools
- **Delegation**: Whether it can delegate to other agents

#### Agent Specializations

```
┌──────────────────────────────────────────────────────────────┐
│                   AGENT SPECIALIZATIONS                      │
├────────────────┬─────────────────────────────────────────────┤
│ SQL Expert     │ • Writes optimized SQL queries              │
│                │ • Knows schema intimately                   │
│                │ • Handles complex joins                     │
├────────────────┼─────────────────────────────────────────────┤
│ Employee       │ • Employee search and lookup                │
│ Specialist     │ • Org structure knowledge                   │
│                │ • Position and department info              │
├────────────────┼─────────────────────────────────────────────┤
│ Attendance     │ • Time tracking analysis                    │
│ Analyst        │ • Overtime calculations                     │
│                │ • Current workforce status                  │
├────────────────┼─────────────────────────────────────────────┤
│ Location       │ • Store and site information                │
│ Expert         │ • Geographic queries                        │
│                │ • Facility details                          │
├────────────────┼─────────────────────────────────────────────┤
│ Analytics      │ • Report generation                         │
│ Agent          │ • KPI calculations                          │
│                │ • Performance analysis                      │
├────────────────┼─────────────────────────────────────────────┤
│ Coordinator    │ • Multi-agent orchestration                 │
│                │ • Complex query handling                    │
│                │ • Response synthesis                        │
└────────────────┴─────────────────────────────────────────────┘
```

### 3. Tools Layer

**File**: `tools/database_tools.py`

Each tool provides specific functionality:

```
┌─────────────────────────────────────────────────────────────────┐
│                        TOOLS LAYER                              │
├─────────────────────┬───────────────────────────────────────────┤
│ SQLQueryTool        │ • Execute SELECT queries                  │
│                     │ • Security: Read-only                     │
│                     │ • Returns formatted results               │
├─────────────────────┼───────────────────────────────────────────┤
│ EmployeeSearchTool  │ • Natural language employee search        │
│                     │ • Fuzzy matching                          │
│                     │ • Multiple search criteria                │
├─────────────────────┼───────────────────────────────────────────┤
│ AttendanceTool      │ • Current workforce status                │
│                     │ • Daily attendance queries                │
│                     │ • Overtime analysis                       │
├─────────────────────┼───────────────────────────────────────────┤
│ StoreLocationTool   │ • Store/site lookup                       │
│                     │ • Location-based queries                  │
│                     │ • Facility information                    │
├─────────────────────┼───────────────────────────────────────────┤
│ AnalyticsTool       │ • Labor cost calculations                 │
│                     │ • Performance metrics                     │
│                     │ • Comparative analysis                    │
└─────────────────────┴───────────────────────────────────────────┘
```

### 4. Database Layer

**Connection Management**:
- Singleton pattern for connection reuse
- Error handling and retry logic
- Transaction management
- Cursor factory for dict results

**Security Features**:
- Read-only query enforcement
- SQL injection prevention via parameterization
- No destructive operations allowed

## Data Flow

### Simple Query Flow

```
1. User Input
   "How many employees work in Los Angeles?"
          ↓
2. Agent Selection (Auto)
   → Employee Specialist selected
          ↓
3. Tool Selection
   → EmployeeSearchTool._run("Los Angeles")
          ↓
4. Database Query
   SELECT ... FROM v_active_employees WHERE ...
          ↓
5. Result Processing
   Format results, add context
          ↓
6. Response Generation
   Natural language answer with data
          ↓
7. Display to User
   "Found 12 employees at Los Angeles warehouse..."
```

### Complex Query Flow

```
1. User Input
   "Compare labor costs across all sites this month"
          ↓
2. Coordinator Agent
   Analyzes multi-faceted question
          ↓
3. Multiple Tool Calls
   ├─→ StoreLocationTool (get all sites)
   ├─→ AnalyticsTool (calculate costs)
   └─→ SQLQueryTool (detailed breakdown)
          ↓
4. Data Aggregation
   Combine results from multiple sources
          ↓
5. Analysis & Synthesis
   Compare, calculate, identify patterns
          ↓
6. Comprehensive Response
   Multi-part answer with insights
          ↓
7. Formatted Display
   Tables, summaries, recommendations
```

## Agent Interaction Patterns

### 1. Direct Tool Usage (Most Common)

```
User Question → Agent → Tool → Database → Response
```

Example: "Who is currently working?"
- Attendance Analyst uses AttendanceTool directly
- Single database query
- Fast response

### 2. Multi-Tool Usage

```
User Question → Agent → Tool 1 → Database
                      ↓
                    Tool 2 → Database
                      ↓
                   Synthesis → Response
```

Example: "Find John Smith's attendance record"
- Employee Specialist uses EmployeeSearchTool (find employee ID)
- Then uses SQLQueryTool (get attendance records)
- Combines results

### 3. Coordinator Pattern

```
User Question → Coordinator → Agent 1 → Tools → Results
                           ↓
                         Agent 2 → Tools → Results
                           ↓
                       Synthesis → Response
```

Example: "Analyze workforce efficiency across all sites"
- Coordinator delegates to Analytics Agent
- Analytics Agent uses multiple tools
- Location Expert provides context
- Results synthesized into comprehensive report

## Tool Design Patterns

### Base Tool Structure

```python
class CustomTool(BaseTool):
    name: str = "tool_name"
    description: str = "What it does"

    def _run(self, query: str) -> str:
        # 1. Parse input
        # 2. Build SQL query or logic
        # 3. Execute via db_manager
        # 4. Format results
        # 5. Return string response
```

### Database Manager

```python
db_manager = DatabaseConnectionManager()

# Read queries
results = db_manager.execute_query(sql, params)

# Write queries (if needed)
rows = db_manager.execute_write(sql, params)
```

## Configuration & Extensibility

### Adding a New Agent

1. Define agent function in `warehouse_agents.py`
2. Specify role, goal, backstory, tools
3. Add to `create_all_agents()` dictionary
4. Update `_select_agent()` logic if needed

### Adding a New Tool

1. Create tool class inheriting `BaseTool`
2. Implement `_run()` method
3. Add to relevant agents' tools list
4. Document in tool description

### Adding New Database Tables

1. Update `schema.sql`
2. Create/update tools to query new tables
3. Update agent backstories with new knowledge
4. Add example queries to documentation

## Performance Optimization

### Query Optimization
- Use database indexes (already in schema)
- Leverage views for common queries
- Limit result sets with LIMIT clause
- Use prepared statements (parameterized queries)

### Agent Optimization
- Direct agent selection when domain is known
- Use specialized tools vs. generic SQL
- Cache common query results (future enhancement)
- Batch similar queries

### Connection Management
- Connection pooling (single connection reused)
- Lazy connection initialization
- Proper error handling and reconnection

## Security Considerations

### Query Safety
- Only SELECT queries allowed
- No DDL (CREATE, DROP, ALTER)
- No DML (INSERT, UPDATE, DELETE)
- Parameterized queries prevent SQL injection

### Access Control
- Read-only database user
- Environment variable for credentials
- No hardcoded secrets

### Error Handling
- Graceful error messages
- No sensitive data in error output
- Connection errors caught and handled

## Future Enhancements

### Planned Features
1. **Multi-modal interface** (voice, web UI)
2. **Automated reporting** (scheduled tasks)
3. **Real-time alerts** (staffing issues, overtime)
4. **Visualization tools** (charts, graphs)
5. **Predictive analytics** (demand forecasting)
6. **Integration APIs** (REST, webhooks)

### Scalability
- Connection pooling implementation
- Query result caching
- Async query execution
- Load balancing for multiple DB instances

### Advanced Analytics
- Machine learning integration
- Trend analysis
- Anomaly detection
- Predictive scheduling

## Troubleshooting Guide

### Common Issues

**Agent not responding**
- Check OpenAI API key in `.env`
- Verify API quota/credits
- Check network connectivity

**Database connection failed**
- Verify PostgreSQL is running
- Check credentials in `.env`
- Test connection: `psql -U warehouse_user warehouse_management`

**Query returns no results**
- Check if database is populated
- Verify table names and schema
- Use production-scale data for testing

**Slow responses**
- Use more specific questions
- Select appropriate agent directly
- Optimize database queries
- Check database indexes

## Best Practices

### For Users
1. Be specific in questions
2. Use keywords that match agent specialties
3. Break complex questions into parts
4. Verify database has data loaded

### For Developers
1. Keep tools focused and single-purpose
2. Write clear agent backstories
3. Test with various question types
4. Document new features
5. Follow security best practices

## Resources

- **CrewAI Docs**: https://docs.crewai.com
- **PostgreSQL Docs**: https://postgresql.org/docs
- **LangChain Docs**: https://python.langchain.com
- **Project README**: See CREWAI_README.md
