# Cost Tracking - Quick Start Guide

Track your OpenAI API costs automatically with token usage, request counts, and detailed reports.

## Enable Cost Tracking (One Line Change!)

**Before:**
```python
from src.flows import create_pipeline_flow

flow = create_pipeline_flow(agents)
```

**After:**
```python
from src.flows import create_pipeline_flow_with_tracking

flow = create_pipeline_flow_with_tracking(agents)  # ← That's it!
```

**Or even simpler:**
```python
from src.flows import create_pipeline_flow_with_tracking as create_pipeline_flow

# Rest of your code stays exactly the same!
flow = create_pipeline_flow(agents)
```

---

## View Your Costs

### Quick Summary
```bash
python scripts/view_costs.py
```

**Shows:**
- Total queries
- Total tokens used
- Total cost (USD)
- Average cost per query

### Recent Queries
```bash
python scripts/view_costs.py --recent 10
```

### Daily Breakdown
```bash
python scripts/view_costs.py --daily
```

### Export to Excel/CSV
```bash
python scripts/view_costs.py --export costs.csv
```

---

## What Gets Tracked

For every query:
- ✅ **Tokens**: prompt, completion, total
- ✅ **Cost**: estimated in USD
- ✅ **Duration**: execution time
- ✅ **Requests**: number of API calls
- ✅ **Timestamp**: when it ran
- ✅ **Question**: what was asked

---

## Example Output

When you run a query:
```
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

## Pricing (Built-in)

| Model | Prompt | Completion |
|-------|--------|------------|
| GPT-4 | $0.03/1K | $0.06/1K |
| GPT-4 Turbo | $0.01/1K | $0.03/1K |
| GPT-3.5 Turbo | $0.0005/1K | $0.0015/1K |

---

## Files

- **Cost Data**: `logs/cost_tracking.json` (auto-created)
- **View Reports**: `scripts/view_costs.py`
- **Full Guide**: `docs/COST_TRACKING_GUIDE.md`

---

## Update Existing Scripts

### Update `warehouse_crew_flow.py`

Find this line:
```python
from src.flows import create_pipeline_flow
```

Change to:
```python
from src.flows import create_pipeline_flow_with_tracking as create_pipeline_flow
```

That's it! Everything else stays the same.

### Update `src/api/app_flow.py`

Find:
```python
from src.flows import create_pipeline_flow
```

Change to:
```python
from src.flows import create_pipeline_flow_with_tracking as create_pipeline_flow
```

Done! Cost tracking now works for API calls too.

---

## Test It

```bash
# Run example
source venv/bin/activate
python examples/test_with_cost_tracking.py

# View results
python scripts/view_costs.py
```

---

## Pro Tips

### Set Budget Alerts
```python
from src.utils.cost_tracker import cost_tracker

summary = cost_tracker.get_summary()
if summary['total_cost_usd'] > 10.0:
    print("⚠️  Budget exceeded!")
```

### Check Daily Spending
```bash
python scripts/view_costs.py --daily
```

### Monthly Export
```bash
python scripts/view_costs.py --export costs_$(date +%Y-%m).csv
```

### Backup Your Data
```bash
cp logs/cost_tracking.json backups/costs_$(date +%Y%m%d).json
```

---

## Full Documentation

See `docs/COST_TRACKING_GUIDE.md` for:
- Complete API reference
- Advanced customization
- Budget management
- Cost optimization tips
- Troubleshooting

---

## Summary

**3 Steps to Track Costs:**

1. **Enable tracking** (one line change)
   ```python
   from src.flows import create_pipeline_flow_with_tracking as create_pipeline_flow
   ```

2. **Run your queries** (no code changes needed)
   ```python
   result = flow.kickoff("How many employees in CA?")
   ```

3. **View reports**
   ```bash
   python scripts/view_costs.py
   ```

**That's it!** 🎉

Your costs are now automatically tracked in `logs/cost_tracking.json` with detailed token usage, pricing, and statistics.
