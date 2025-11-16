# Cost Tracking Guide

Complete guide for tracking API costs, token usage, and expenses in your warehouse management AI system.

## Table of Contents
1. [Overview](#overview)
2. [Quick Start](#quick-start)
3. [How It Works](#how-it-works)
4. [Using Cost Tracking](#using-cost-tracking)
5. [Viewing Reports](#viewing-reports)
6. [Cost Data Structure](#cost-data-structure)
7. [API Integration](#api-integration)
8. [Customization](#customization)

---

## Overview

The cost tracking system automatically monitors:
- **Token usage** (prompt tokens, completion tokens, total)
- **API requests** (number of successful API calls)
- **Estimated costs** (in USD, based on OpenAI pricing)
- **Query duration** (execution time)
- **Historical data** (all queries saved to JSON)

### Files Created
```
src/utils/cost_tracker.py           # Core cost tracking module
src/flows/nl_to_sql_flow_with_tracking.py  # Flow with tracking enabled
scripts/view_costs.py                # CLI tool for viewing reports
logs/cost_tracking.json              # Cost data storage (auto-created)
examples/test_with_cost_tracking.py  # Example usage
```

---

## Quick Start

### 1. Use Flow with Cost Tracking

**Before (no tracking):**
```python
from src.flows import create_pipeline_flow

flow = create_pipeline_flow(agents)
result = flow.kickoff("How many employees in California?")
```

**After (with tracking):**
```python
from src.flows import create_pipeline_flow_with_tracking

flow = create_pipeline_flow_with_tracking(agents)  # ← Only change needed!
result = flow.kickoff("How many employees in California?")
```

That's it! Cost tracking happens automatically.

### 2. View Cost Reports

```bash
# View summary
python scripts/view_costs.py

# View recent queries
python scripts/view_costs.py --recent 10

# View daily breakdown
python scripts/view_costs.py --daily

# View all details
python scripts/view_costs.py --details

# Export to CSV
python scripts/view_costs.py --export costs.csv
```

---

## How It Works

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  User Query: "How many employees work in California?"       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  NLToSQLFlowWithTracking                                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  1. Start timer                                      │   │
│  │  2. Execute 8-stage pipeline                         │   │
│  │  3. Calculate usage metrics (via CrewAI)             │   │
│  │  4. Log to cost_tracker                              │   │
│  │  5. Display cost info                                │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  CostTracker                                                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  - Calculate cost (tokens × pricing)                 │   │
│  │  - Create QueryCost record                           │   │
│  │  - Update summary statistics                         │   │
│  │  - Save to logs/cost_tracking.json                   │   │
│  └─────────────────────────────────────────────────────┘   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  logs/cost_tracking.json                                     │
│  {                                                           │
│    "queries": [...],                                         │
│    "summary": {                                              │
│      "total_queries": 10,                                    │
│      "total_tokens": 45000,                                  │
│      "total_cost_usd": 0.123456                              │
│    }                                                         │
│  }                                                           │
└─────────────────────────────────────────────────────────────┘
```

### Cost Calculation

**OpenAI Pricing (built-in):**
```python
PRICING = {
    "gpt-4": {
        "prompt": $0.03 / 1000 tokens,
        "completion": $0.06 / 1000 tokens
    },
    "gpt-4-turbo": {
        "prompt": $0.01 / 1000 tokens,
        "completion": $0.03 / 1000 tokens
    },
    "gpt-3.5-turbo": {
        "prompt": $0.0005 / 1000 tokens,
        "completion": $0.0015 / 1000 tokens
    }
}
```

**Formula:**
```
Cost = (prompt_tokens × prompt_price) + (completion_tokens × completion_price)
```

**Example:**
```
Query uses:
  - 2,500 prompt tokens
  - 1,200 completion tokens
  - Model: gpt-4

Cost = (2,500 × $0.00003) + (1,200 × $0.00006)
     = $0.075 + $0.072
     = $0.147
```

---

## Using Cost Tracking

### Method 1: In Your Code

```python
from src.agents import create_all_pipeline_agents
from src.flows import create_pipeline_flow_with_tracking
from src.utils.cost_tracker import cost_tracker

# Create agents
agents = create_all_pipeline_agents()

# Create flow with tracking
flow = create_pipeline_flow_with_tracking(agents)

# Execute query (tracking happens automatically)
result = flow.kickoff("How many employees work in California?")

# Output shows:
# 💰 Cost Tracking:
#    Tokens: 15,234 (prompt: 10,500, completion: 4,734)
#    Estimated Cost: $0.123456
#    Duration: 45.23s
#    API Requests: 9
#
# 📊 Running Total:
#    Total Queries: 10
#    Total Cost: $1.234567
#    Avg Cost/Query: $0.123457

# Get summary programmatically
summary = cost_tracker.get_summary()
print(f"Total spent: ${summary['total_cost_usd']}")
```

### Method 2: Command Line Tool

```bash
# Run test with tracking
python examples/test_with_cost_tracking.py

# View reports
python scripts/view_costs.py
```

### Method 3: Update Existing Scripts

**Update `warehouse_crew_flow.py`:**

```python
# Change this line:
from src.flows import create_pipeline_flow

# To this:
from src.flows import create_pipeline_flow_with_tracking as create_pipeline_flow

# Everything else stays the same!
```

---

## Viewing Reports

### Summary Report

```bash
python scripts/view_costs.py
```

**Output:**
```
======================================================================
API COST TRACKING SUMMARY
======================================================================
Total Queries:        25
Total Tokens:         125,450
Total Cost:           $3.456789
Total API Requests:   225

Avg Tokens/Query:     5,018.00
Avg Cost/Query:       $0.138272

First Query:          2024-01-15T09:30:00
Last Query:           2024-01-15T16:45:00
======================================================================
```

### Recent Queries

```bash
python scripts/view_costs.py --recent 5
```

**Output:**
```
================================================================================
  RECENT QUERIES (Last 5)
================================================================================

1. 2024-01-15T16:45:23
   Question: How many employees work in California?...
   Tokens: 4,234 (prompt: 2,800, completion: 1,434)
   Cost: $0.123456
   Duration: 32.45s
   Requests: 9

2. 2024-01-15T16:30:12
   Question: Show me overtime trends for last month...
   Tokens: 6,789 (prompt: 4,200, completion: 2,589)
   Cost: $0.234567
   Duration: 48.12s
   Requests: 9
```

### Daily Summary

```bash
python scripts/view_costs.py --daily
```

**Output:**
```
================================================================================
  DAILY SUMMARY
================================================================================

Date            Queries    Tokens          Cost (USD)
------------------------------------------------------------
2024-01-13      5          23,456          $0.456789
2024-01-14      8          45,678          $0.987654
2024-01-15      12         56,316          $2.012346
```

### Export to CSV

```bash
python scripts/view_costs.py --export my_costs.csv
```

**CSV Output:**
```csv
timestamp,question,total_tokens,prompt_tokens,completion_tokens,successful_requests,estimated_cost_usd,model,duration_seconds
2024-01-15T09:30:00,"How many employees...",4234,2800,1434,9,0.123456,gpt-4,32.45
2024-01-15T10:15:00,"Show overtime...",6789,4200,2589,9,0.234567,gpt-4,48.12
```

### Custom Log File

```bash
# Use different log file
python scripts/view_costs.py --log-file custom_logs/costs.json
```

---

## Cost Data Structure

### JSON File Structure

**File:** `logs/cost_tracking.json`

```json
{
  "queries": [
    {
      "timestamp": "2024-01-15T16:45:23.123456",
      "question": "How many employees work in California?",
      "total_tokens": 4234,
      "prompt_tokens": 2800,
      "completion_tokens": 1434,
      "successful_requests": 9,
      "estimated_cost_usd": 0.123456,
      "model": "gpt-4",
      "duration_seconds": 32.45
    }
  ],
  "summary": {
    "total_queries": 25,
    "total_tokens": 125450,
    "total_cost_usd": 3.456789,
    "total_requests": 225,
    "first_query": "2024-01-15T09:30:00",
    "last_query": "2024-01-15T16:45:23"
  }
}
```

### QueryCost Object

```python
@dataclass
class QueryCost:
    timestamp: str              # ISO format datetime
    question: str               # User's question
    total_tokens: int           # Total tokens used
    prompt_tokens: int          # Input tokens
    completion_tokens: int      # Output tokens
    successful_requests: int    # Number of API calls
    estimated_cost_usd: float   # Cost in USD
    model: str                  # Model used (default: gpt-4)
    duration_seconds: float     # Query execution time
```

---

## API Integration

### Add Cost Tracking to API

**Update `src/api/app_flow.py`:**

```python
# Import the tracking version
from src.flows import create_pipeline_flow_with_tracking
from src.utils.cost_tracker import cost_tracker

# Create flow with tracking
flow_instance = create_pipeline_flow_with_tracking(agents)

# In your endpoint
@app.post("/api/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    # Execute (tracking happens automatically)
    answer = await asyncio.get_event_loop().run_in_executor(
        None,
        flow_instance.kickoff,
        request.question
    )

    # Optionally include cost in response
    summary = cost_tracker.get_summary()

    return QueryResponse(
        question=request.question,
        answer=str(answer),
        cost_info={
            "total_cost": summary['total_cost_usd'],
            "query_count": summary['total_queries']
        }
    )
```

### Add Cost Endpoint

```python
@app.get("/api/costs/summary")
async def get_cost_summary():
    """Get cost tracking summary"""
    from src.utils.cost_tracker import cost_tracker
    return cost_tracker.get_summary()

@app.get("/api/costs/recent")
async def get_recent_costs(limit: int = 10):
    """Get recent query costs"""
    from src.utils.cost_tracker import cost_tracker
    return cost_tracker.get_recent_queries(limit)

@app.get("/api/costs/daily")
async def get_daily_costs():
    """Get daily cost breakdown"""
    from src.utils.cost_tracker import cost_tracker
    return cost_tracker.get_daily_summary()
```

---

## Customization

### Update Pricing

**Edit `src/utils/cost_tracker.py`:**

```python
class CostTracker:
    PRICING = {
        "gpt-4": {
            "prompt": 0.03 / 1000,      # Update these values
            "completion": 0.06 / 1000,
        },
        # Add new models
        "gpt-4-turbo-preview": {
            "prompt": 0.01 / 1000,
            "completion": 0.03 / 1000,
        },
    }
```

### Change Model

```python
# Specify model when creating flow
flow = create_pipeline_flow_with_tracking(agents)

# Or manually log with specific model
cost_tracker.log_query(
    question="...",
    total_tokens=1000,
    prompt_tokens=700,
    completion_tokens=300,
    successful_requests=5,
    model="gpt-4-turbo"  # ← Specify model
)
```

### Change Log Location

```python
# Custom log file
from src.utils.cost_tracker import CostTracker

tracker = CostTracker(log_file="my_logs/custom_costs.json")
```

### Add Budget Alerts

```python
from src.utils.cost_tracker import cost_tracker

def check_budget(max_cost: float = 10.0):
    """Alert if budget exceeded"""
    summary = cost_tracker.get_summary()
    if summary['total_cost_usd'] > max_cost:
        print(f"⚠️  WARNING: Budget exceeded!")
        print(f"   Spent: ${summary['total_cost_usd']:.2f}")
        print(f"   Budget: ${max_cost:.2f}")
        return False
    return True

# Use in your code
result = flow.kickoff("...")
if not check_budget(max_cost=5.0):
    print("Consider optimizing queries or increasing budget")
```

### Daily Cost Limits

```python
from datetime import date
from src.utils.cost_tracker import cost_tracker

def check_daily_limit(max_daily: float = 1.0):
    """Check if today's costs exceed limit"""
    daily = cost_tracker.get_daily_summary()
    today = str(date.today())

    if today in daily:
        today_cost = daily[today]['total_cost_usd']
        if today_cost > max_daily:
            print(f"⚠️  Daily limit exceeded: ${today_cost:.2f} / ${max_daily:.2f}")
            return False
    return True
```

---

## Best Practices

### 1. Monitor Regularly

```bash
# Check costs daily
python scripts/view_costs.py --daily

# Export monthly
python scripts/view_costs.py --export costs_$(date +%Y-%m).csv
```

### 2. Set Budgets

```python
# At start of your script
from src.utils.cost_tracker import cost_tracker

MAX_BUDGET = 10.0  # $10 USD

def run_queries():
    for question in questions:
        # Check budget before each query
        summary = cost_tracker.get_summary()
        if summary['total_cost_usd'] >= MAX_BUDGET:
            print("Budget limit reached!")
            break

        result = flow.kickoff(question)
```

### 3. Analyze Patterns

```bash
# Which days are most expensive?
python scripts/view_costs.py --daily

# Which queries cost the most?
python scripts/view_costs.py --details | grep "Cost:" | sort -n
```

### 4. Optimize Costs

- **Use cheaper models** for simple queries (gpt-3.5-turbo)
- **Reduce token usage** with shorter prompts
- **Cache results** for repeated questions
- **Batch queries** when possible

### 5. Backup Cost Data

```bash
# Regular backups
cp logs/cost_tracking.json backups/cost_tracking_$(date +%Y%m%d).json

# Export to CSV regularly
python scripts/view_costs.py --export backups/costs_$(date +%Y%m%d).csv
```

---

## Example Output

### Running a Query with Tracking

```python
flow = create_pipeline_flow_with_tracking(agents)
result = flow.kickoff("How many employees work in California?")
```

**Console Output:**
```
================================================================================
STAGE 1: UNDERSTANDING
================================================================================
📋 NLU Agent analyzing question...
💭 Memory Agent checking context...
✅ Understanding complete

================================================================================
STAGE 2: SCHEMA MAPPING
================================================================================
🗺️  Schema Agent mapping to database...
✅ Schema mapping complete

... [stages 3-8] ...

================================================================================
PIPELINE COMPLETE
================================================================================

💰 Cost Tracking:
   Tokens: 4,234 (prompt: 2,800, completion: 1,434)
   Estimated Cost: $0.123456
   Duration: 32.45s
   API Requests: 9

📊 Running Total:
   Total Queries: 10
   Total Cost: $1.234567
   Avg Cost/Query: $0.123457
```

---

## Troubleshooting

### Issue: No cost data recorded

**Solution:**
- Make sure you're using `create_pipeline_flow_with_tracking()`
- Check that `logs/` directory is writable
- Verify agents are executing tasks

### Issue: Costs seem wrong

**Solution:**
- Check pricing in `src/utils/cost_tracker.py`
- Verify correct model is specified
- Update pricing if OpenAI changed rates

### Issue: Can't find log file

**Solution:**
```bash
# Check default location
ls -la logs/cost_tracking.json

# Create if missing
mkdir -p logs
```

---

## Summary

**Key Features:**
✅ Automatic token counting
✅ Real-time cost calculation
✅ Historical data storage
✅ Multiple report formats
✅ CSV export
✅ Daily summaries
✅ Easy integration

**To Enable:**
```python
# Just change one line!
from src.flows import create_pipeline_flow_with_tracking as create_pipeline_flow
```

**To View:**
```bash
python scripts/view_costs.py
```

That's it! You now have comprehensive cost tracking for your AI system.
