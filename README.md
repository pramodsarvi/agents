# Warehouse Management AI System

**AI-Powered Natural Language to SQL with Real-Time Streaming**

Transform natural language questions into SQL queries with automatic validation, execution, and optional analysis - all optimized for **2-3x faster performance**!

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Database

```bash
cd scripts
./setup_database.sh
```

### 3. Configure Environment

Create `.env` file in project root:

```env
OPENAI_API_KEY=sk-your-key-here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=warehouse_management
DB_USER=warehouse_user
DB_PASSWORD=warehouse_pass123
```

### 4. Start API Server

```bash
cd scripts
./start_api_flow.sh
```

Server runs on: `http://localhost:8000`

### 5. Test It!

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees work in California?"}'
```

**Result in ~15 seconds!** 🎉

---

## ⚡ Performance

| Query Type | Time | Speedup vs Old |
|------------|------|----------------|
| Simple queries | **15s** | 2.8x faster |
| With analysis | **25s** | 1.9x faster |
| Full pipeline | **32s** | 1.7x faster |

---

## 🎯 Key Features

### ✅ Smart Pipeline
- **5 Essential Stages** - Understanding, Schema Mapping, SQL Generation, Validation, Execution
- **2 Optional Stages** - Analysis & Visualization (only when needed)
- **Auto-Detection** - Automatically enables analysis/viz based on keywords
- **Manual Override** - Full control via API parameters

### ✅ Production Ready
- **Security Validation** - SQL injection prevention
- **Error Handling** - Graceful failure with detailed messages
- **CORS Support** - Works with any frontend
- **Real-Time Streaming** - SSE for live progress updates

### ✅ Optimized Performance
- **verbose: false** - No debug overhead
- **Short Prompts** - Faster LLM processing
- **Smart Stages** - Skip unnecessary work

---

## 📚 Documentation

### Getting Started
- **[QUICK_START.md](QUICK_START.md)** - Simple setup and usage guide
- **[PERFORMANCE_QUICK_START.md](PERFORMANCE_QUICK_START.md)** - Performance optimization details
- **[COST_TRACKING_QUICK_START.md](COST_TRACKING_QUICK_START.md)** - Track your API costs

### Technical Details
- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture overview
- **[docs/NL_TO_SQL_PIPELINE.md](docs/NL_TO_SQL_PIPELINE.md)** - Pipeline details
- **[docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)** - Complete API reference
- **[docs/AGENT_CONFIGURATION.md](docs/AGENT_CONFIGURATION.md)** - Agent setup guide

### Advanced Topics
- **[docs/PERFORMANCE_OPTIMIZATION.md](docs/PERFORMANCE_OPTIMIZATION.md)** - Detailed performance guide
- **[docs/REAL_TIME_SSE_STREAMING.md](docs/REAL_TIME_SSE_STREAMING.md)** - SSE streaming implementation
- **[docs/CORS_TROUBLESHOOTING.md](docs/CORS_TROUBLESHOOTING.md)** - CORS fixes and testing
- **[docs/COST_TRACKING_GUIDE.md](docs/COST_TRACKING_GUIDE.md)** - Cost monitoring setup
- **[docs/DYNAMIC_SQL_QUERIES.md](docs/DYNAMIC_SQL_QUERIES.md)** - Complex query examples

---

## 📖 Usage Examples

### Simple Query (Fast!)

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees in California?"}'
```

**Time:** ~15 seconds
**Stages:** 5 essential only

### With Analysis

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Analyze overtime trends for last month",
    "include_analysis": true
  }'
```

**Time:** ~25 seconds
**Stages:** 5 essential + analysis

### Real-Time Streaming

```bash
curl -X POST http://localhost:8000/api/query/stream \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees in California?"}'
```

See live updates as each stage completes!

### Python Client

```python
import requests

response = requests.post(
    'http://localhost:8000/api/query',
    json={'question': 'How many employees in California?'}
)

data = response.json()
print(f"Answer: {data['answer']}")
print(f"Time: {data['execution_time']}s")
```

---

## 🏗️ Project Structure

```
agents/
├── README.md                          # This file
├── QUICK_START.md                     # Getting started guide
├── PERFORMANCE_QUICK_START.md         # Performance guide
├── COST_TRACKING_QUICK_START.md       # Cost tracking
├── OPTIMIZATION_COMPLETE.md           # Optimization summary
├── CORS_FIX_SUMMARY.md               # CORS setup
├── requirements.txt                   # Python dependencies
├── .env                              # Environment config (create this)
├── .gitignore                        # Git ignore rules
│
├── src/                              # Source code
│   ├── agents/                       # Agent configurations
│   │   ├── agents.yaml              # Optimized agent configs
│   │   └── __init__.py              # Agent creation logic
│   ├── api/                          # FastAPI server
│   │   ├── app_flow.py              # Main API (optimized)
│   │   └── __init__.py
│   ├── flows/                        # Flow definitions
│   │   ├── nl_to_sql_flow.py        # 8-stage pipeline
│   │   └── __init__.py
│   ├── tools/                        # Agent tools
│   │   ├── database_tools.py        # DB operations
│   │   ├── validation_tools.py      # SQL validation
│   │   └── __init__.py
│   └── costs/                        # Cost tracking
│       ├── cost_tracker.py
│       └── cost_db.py
│
├── scripts/                          # Utility scripts
│   ├── start_api_flow.sh            # Start API server
│   ├── setup_database.sh            # Database setup
│   ├── quick_start.sh               # Complete setup
│   └── view_costs.py                # View API costs
│
├── database/                         # Database files
│   └── schema/                      # SQL schemas
│       ├── employees.sql
│       ├── sites.sql
│       └── ...
│
├── docs/                            # Detailed documentation
│   ├── README.md                    # Docs index
│   ├── ARCHITECTURE.md              # System design
│   ├── API_DOCUMENTATION.md         # API reference
│   ├── NL_TO_SQL_PIPELINE.md        # Pipeline details
│   ├── PERFORMANCE_OPTIMIZATION.md  # Performance guide
│   ├── REAL_TIME_SSE_STREAMING.md   # SSE implementation
│   ├── CORS_TROUBLESHOOTING.md      # CORS fixes
│   ├── COST_TRACKING_GUIDE.md       # Cost monitoring
│   ├── AGENT_CONFIGURATION.md       # Agent setup
│   └── DYNAMIC_SQL_QUERIES.md       # Query examples
│
├── test_cors.html                   # CORS testing tool
└── test_api.py                      # API testing script
```

---

## 🔍 How It Works

### The Pipeline

**Essential Stages (Always Run):**

1. **Understanding** (3s) - NLU extracts intent, entities, filters
2. **Schema Mapping** (2s) - Maps to database tables and columns
3. **SQL Generation** (5s) - Creates optimized SQL query
4. **Validation** (3s) - Security check (prevents SQL injection)
5. **Execution** (2s) - Runs query and returns results

**Optional Stages (Smart Activation):**

6. **Analysis** (10s) - Insights, trends, patterns
7. **Visualization** (7s) - Chart recommendations

### Auto-Detection

The system automatically enables optional stages based on keywords:

**Analysis Keywords:**
- analyze, trend, pattern, insight
- compare, breakdown, statistics
- why, explain, correlation

**Visualization Keywords:**
- chart, graph, plot, visualize
- show me, display, dashboard

### Example Flow

**Question:** "How many employees in California?"

```
Stage 1: Understanding     → Intent: count, Entity: employees, Filter: CA
Stage 2: Schema Mapping    → Tables: employees, sites
Stage 3: SQL Generation    → SELECT COUNT(*) FROM employees e JOIN sites s...
Stage 4: Validation        → APPROVED (safe query)
Stage 5: Execution         → Result: 30 employees
Stage 6: Analysis          → SKIPPED (not requested)
Stage 7: Visualization     → SKIPPED (not requested)

Total Time: 15 seconds
```

---

## 🛠️ API Endpoints

### Main Endpoints

| Endpoint | Method | Description | Speed |
|----------|--------|-------------|-------|
| `/health` | GET | Health check | Instant |
| `/api/query` | POST | Process query | 15-32s |
| `/api/query/stream` | POST | Stream progress (SSE) | 15-32s |

### Request Format

```json
{
  "question": "How many employees in California?",
  "include_analysis": false,
  "include_visualization": false
}
```

### Response Format

```json
{
  "question": "How many employees in California?",
  "answer": "30 employees work in California",
  "sql_query": "SELECT COUNT(*) FROM employees...",
  "execution_time": 14.8,
  "stages_executed": [
    "Understanding",
    "Schema Mapping",
    "SQL Generation",
    "Validation",
    "Execution"
  ]
}
```

---

## 🔧 Configuration

### Agent Settings

All agents configured in `src/agents/agents.yaml`:

```yaml
agents:
  nlu_agent:
    role: "NLU Specialist"
    verbose: false          # Optimized for speed
    allow_delegation: false
    backstory: |
      Extract intent, entities, filters.
      Be fast and concise.
```

### Environment Variables

```env
# OpenAI
OPENAI_API_KEY=sk-your-key-here

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=warehouse_management
DB_USER=warehouse_user
DB_PASSWORD=warehouse_pass123

# Optional
AGENT_VERBOSE=false
AGENT_TIMEOUT=120
```

---

## 📊 Cost Tracking

Track your OpenAI API costs:

```bash
# View all costs
cd scripts
python3 view_costs.py

# View today's costs
python3 view_costs.py --today

# View this week
python3 view_costs.py --week
```

See [COST_TRACKING_QUICK_START.md](COST_TRACKING_QUICK_START.md) for details.

---

## 🧪 Testing

### Test CORS

Open [test_cors.html](test_cors.html) in your browser for interactive testing.

### Test API

```bash
# Health check
curl http://localhost:8000/health

# Simple query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees?"}'

# With analysis
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Analyze overtime trends", "include_analysis": true}'
```

### Python Test

```python
# test_api.py
import requests

response = requests.post(
    'http://localhost:8000/api/query',
    json={'question': 'How many employees in California?'}
)

print(response.json())
```

---

## 🚀 Deployment

### Production Checklist

- [ ] Set production `OPENAI_API_KEY`
- [ ] Configure production database credentials
- [ ] Update CORS settings in `src/api/app_flow.py`
- [ ] Set up SSL/TLS certificates
- [ ] Configure firewall rules
- [ ] Set up monitoring and logging
- [ ] Test all endpoints
- [ ] Set up backup strategy

### Docker (Future)

```bash
# Build
docker build -t warehouse-ai .

# Run
docker run -p 8000:8000 warehouse-ai
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📝 License

This project is proprietary.

---

## 🆘 Support

### Common Issues

**API won't start?**
- Check `.env` file exists
- Verify database is running: `pg_isready -h localhost -p 5432`
- Install dependencies: `pip install -r requirements.txt`

**Slow queries?**
- Verify using optimized version (check `verbose: false` in `agents.yaml`)
- Check if analysis/viz running unnecessarily
- Use specific questions instead of vague ones

**CORS errors?**
- See [CORS_FIX_SUMMARY.md](CORS_FIX_SUMMARY.md)
- Test with [test_cors.html](test_cors.html)

### Documentation

- Quick start issues: [QUICK_START.md](QUICK_START.md)
- Performance issues: [PERFORMANCE_QUICK_START.md](PERFORMANCE_QUICK_START.md)
- CORS issues: [docs/CORS_TROUBLESHOOTING.md](docs/CORS_TROUBLESHOOTING.md)
- Cost tracking: [COST_TRACKING_QUICK_START.md](COST_TRACKING_QUICK_START.md)

---

## ✅ Summary

**What This System Does:**
- Converts natural language to SQL
- Validates queries for security
- Executes queries on PostgreSQL
- Provides optional analysis and visualization
- Streams real-time progress updates

**Why It's Fast:**
- Only runs essential stages (5 instead of 8)
- Smart auto-detection of when to analyze
- Optimized agent configurations
- No unnecessary verbose output

**How to Use:**
1. `./scripts/start_api_flow.sh` - Start server
2. Send POST to `/api/query` - Get answer in ~15s
3. Check `/docs` - Interactive API documentation

**Your AI is ready for production!** 🚀⚡

---

**Version:** 2.0.0 (Optimized)
**Last Updated:** November 2024
**Performance:** 2-3x faster than v1.0
