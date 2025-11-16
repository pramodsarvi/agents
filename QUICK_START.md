# Warehouse Management AI - Quick Start

**Optimized for Speed:** 2-3x faster than previous version!

## What You Get

- **AI-Powered Natural Language to SQL** - Ask questions in plain English
- **Real-Time Streaming** - See each stage as it executes
- **Smart Optional Stages** - Analysis & visualization only when needed
- **Production Ready** - Security validation, error handling, CORS support

---

## 🚀 Quick Start (3 Steps)

### 1. Start the API Server

```bash
cd scripts
./start_api_flow.sh
```

**Server runs on:** `http://localhost:8000`

### 2. Test the API

Open your browser and go to: **http://localhost:8000/docs**

Or use curl:

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees work in California?"}'
```

### 3. See Results in ~15 seconds!

```json
{
  "question": "How many employees work in California?",
  "answer": "30 employees work in California",
  "sql_query": "SELECT COUNT(*) FROM employees e JOIN sites s ON e.site_id = s.site_id WHERE s.state = 'CA'",
  "execution_time": 14.8,
  "stages_executed": ["Understanding", "Schema Mapping", "SQL Generation", "Validation", "Execution"]
}
```

---

## ⚡ Performance

| Query Type | Time | Stages |
|------------|------|--------|
| Simple count/search | **~15s** | 5 essential |
| With analysis | **~25s** | 5 + analysis |
| Full (analysis + viz) | **~32s** | 5 + analysis + viz |

**Previous version:** 40-50 seconds for all queries!

---

## 📊 How It Works

### Essential Stages (Always Run)

1. **Understanding** - Extract intent and entities from your question
2. **Schema Mapping** - Map to database tables and columns
3. **SQL Generation** - Create the SQL query
4. **Validation** - Security check (prevent SQL injection)
5. **Execution** - Run the query and get results

### Optional Stages (Only When Needed)

6. **Analysis** - Insights and patterns (auto-detected or manual)
7. **Visualization** - Chart recommendations (auto-detected or manual)

---

## 🎯 Usage Examples

### Simple Query (Fast!)

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees in California?"}'
```

**Time:** ~15 seconds
**Stages:** 5 essential only

### With Analysis (Auto-Detected)

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze overtime trends for last month"}'
```

**Time:** ~25 seconds
**Stages:** 5 essential + analysis (auto-detected via keyword "analyze")

### Force Analysis/Visualization

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How many employees per department?",
    "include_analysis": true,
    "include_visualization": true
  }'
```

**Time:** ~32 seconds
**Stages:** All 7 stages

---

## 🌊 Real-Time Streaming

See each stage as it executes using Server-Sent Events:

```bash
curl -X POST http://localhost:8000/api/query/stream \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees in California?"}'
```

**Output (live updates):**

```
data: {"stage": 1, "name": "Understanding", "status": "in_progress", "message": "Analyzing question..."}
data: {"stage": 1, "name": "Understanding", "status": "complete", "message": "Understanding complete"}
data: {"stage": 2, "name": "Schema Mapping", "status": "in_progress", "message": "Mapping to database..."}
data: {"stage": 2, "name": "Schema Mapping", "status": "complete", "message": "Schema mapped"}
...
data: {"stage": "final", "status": "complete", "answer": "30 employees"}
```

---

## 🔥 Auto-Detection Keywords

The system automatically enables optional stages when it detects these keywords:

### Analysis Auto-Enabled

- analyze, analysis, trend, pattern, insight
- compare, comparison, breakdown, statistics
- correlation, relationship, why, explain

### Visualization Auto-Enabled

- chart, graph, plot, visualize, visualization
- show me, display, diagram, dashboard

**Examples:**

- "**Analyze** employee distribution" → Analysis runs automatically
- "Show me a **chart** of departments" → Visualization runs automatically
- "How many employees?" → Neither runs (fast!)

---

## 🐍 Python Client Example

```python
import requests

# Simple query (fast)
response = requests.post(
    'http://localhost:8000/api/query',
    json={'question': 'How many employees in California?'}
)

data = response.json()
print(f"Answer: {data['answer']}")
print(f"Time: {data['execution_time']}s")
print(f"SQL: {data['sql_query']}")
```

---

## 📚 Full Documentation

- [Performance Optimization Guide](docs/PERFORMANCE_OPTIMIZATION.md)
- [CORS Troubleshooting](docs/CORS_TROUBLESHOOTING.md)
- [Real-Time SSE Streaming](docs/REAL_TIME_SSE_STREAMING.md)
- [Cost Tracking](COST_TRACKING_QUICK_START.md)

---

## 🛠️ Troubleshooting

### API won't start?

```bash
# Check if database is running
pg_isready -h localhost -p 5432

# Check if .env file exists
cat .env

# Install dependencies
pip install -r requirements.txt
```

### Slow queries?

- Make sure you're using the optimized API (port 8000)
- Check that analysis/viz aren't running unnecessarily
- Use specific questions instead of vague ones

### CORS errors?

CORS is already configured! Just make sure:
- API is running
- Using `http://` not `https://` for localhost
- Clear browser cache

---

## ✅ Summary

**Start API:**
```bash
./scripts/start_api_flow.sh
```

**Test:**
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees in California?"}'
```

**Result:** Answer in ~15 seconds! 🎉

---

**Your AI is now 2-3x faster with smart optional stages!** ⚡
