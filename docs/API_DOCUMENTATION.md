# Warehouse Management Crew - API Documentation

Complete REST API and Server-Sent Events (SSE) documentation for the Warehouse Management AI Crew system.

## Table of Contents

- [Overview](#overview)
- [Getting Started](#getting-started)
- [Authentication](#authentication)
- [Base URL](#base-url)
- [Endpoints](#endpoints)
- [Server-Sent Events (SSE)](#server-sent-events-sse)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [Examples](#examples)

## Overview

The Warehouse Management Crew API provides a RESTful interface and real-time streaming capabilities for querying warehouse data using AI agents. The API supports:

- **REST API**: Traditional request/response for complete answers
- **SSE (Server-Sent Events)**: Real-time streaming for progressive responses
- **Multiple AI Agents**: Specialized agents for different query types
- **CORS Enabled**: Ready for web application integration

### Features

✅ Natural language query processing
✅ Real-time streaming responses via SSE
✅ Multiple specialized AI agents
✅ Automatic agent selection
✅ Database statistics and health checks
✅ Interactive API documentation (FastAPI/Swagger)
✅ CORS enabled for web integration

## Getting Started

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Starting the Server

```bash
# Start the FastAPI server
python api/app.py

# Or use uvicorn directly
uvicorn api.app:app --reload --host 0.0.0.0 --port 8000
```

The server will start on `http://localhost:8000`

### Quick Test

```bash
# Health check
curl http://localhost:8000/health

# Simple query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees are there?"}'
```

## Authentication

**Current Version**: No authentication required (development mode)

**Production**: Implement authentication middleware:
- API Keys
- JWT tokens
- OAuth2

## Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## Endpoints

### System Endpoints

#### GET `/`
Root endpoint with API information.

**Response**:
```json
{
  "name": "Warehouse Management Crew API",
  "version": "1.0.0",
  "description": "Multi-agent AI system for warehouse management",
  "endpoints": {
    "health": "/health",
    "agents": "/agents",
    "query": "/api/query (POST)",
    "query_sse": "/api/query/stream (GET)",
    "docs": "/docs"
  }
}
```

---

#### GET `/health`
Check system health and database connectivity.

**Response**:
```json
{
  "status": "healthy",
  "database": "connected",
  "agents_loaded": 6,
  "timestamp": "2024-01-15T10:30:00.123456"
}
```

**Status Codes**:
- `200`: System healthy
- `503`: System degraded

---

#### GET `/agents`
List all available AI agents and their capabilities.

**Response**:
```json
[
  {
    "key": "sql_expert",
    "name": "SQL Database Expert",
    "description": "Writes and executes SQL queries, optimizes database operations"
  },
  {
    "key": "employee_specialist",
    "name": "Employee Information Specialist",
    "description": "Searches employees, provides HR information, organizational details"
  }
  // ... more agents
]
```

---

### Query Endpoints

#### POST `/api/query`
Process a warehouse query and return complete answer.

**Request Body**:
```json
{
  "question": "How many employees work in Los Angeles?",
  "agent_type": "auto",  // Optional: auto, sql_expert, employee_specialist, etc.
  "stream": false
}
```

**Response**:
```json
{
  "question": "How many employees work in Los Angeles?",
  "answer": "Found 12 employees at Los Angeles warehouse...",
  "agent_used": "employee_specialist",
  "timestamp": "2024-01-15T10:30:00.123456",
  "execution_time": 2.45
}
```

**Status Codes**:
- `200`: Success
- `400`: Bad request (invalid input)
- `500`: Processing error
- `503`: Service unavailable

**cURL Example**:
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Who is currently working?",
    "agent_type": "attendance_analyst"
  }'
```

---

#### GET `/api/query/stream`
Process a query with real-time Server-Sent Events streaming.

**Query Parameters**:
- `question` (required): The question to ask
- `agent_type` (optional): Agent to use (default: "auto")

**Example**:
```
GET /api/query/stream?question=How%20many%20employees&agent_type=auto
```

**Response**: Server-Sent Events stream

**Events Emitted**:

1. **start** - Query processing started
```javascript
{
  "status": "processing",
  "question": "How many employees?",
  "agent_type": "auto",
  "timestamp": "2024-01-15T10:30:00"
}
```

2. **progress** - Progress updates
```javascript
{
  "status": "selecting_agent",
  "message": "Selecting best agent for query..."
}
```

3. **answer** - Complete answer
```javascript
{
  "status": "complete",
  "question": "How many employees?",
  "answer": "There are 173 active employees across all locations...",
  "agent_used": "employee_specialist",
  "timestamp": "2024-01-15T10:30:05"
}
```

4. **done** - Processing finished
```javascript
{
  "status": "finished"
}
```

5. **error** - Error occurred
```javascript
{
  "status": "error",
  "error": "Connection timeout",
  "timestamp": "2024-01-15T10:30:05"
}
```

---

#### GET `/api/examples`
Get example questions to ask the crew.

**Response**:
```json
{
  "employee_queries": [
    "How many employees work at the Los Angeles warehouse?",
    "Find all forklift operators"
  ],
  "attendance_queries": [
    "Who is currently working right now?",
    "Show me overtime hours this week"
  ],
  "location_queries": [
    "List all warehouse sites",
    "Tell me about the Phoenix distribution center"
  ],
  "analytics_queries": [
    "What are labor costs this week?",
    "Compare store performance"
  ]
}
```

---

### Database Endpoints

#### GET `/api/database/stats`
Get real-time database statistics.

**Response**:
```json
{
  "status": "success",
  "statistics": {
    "active_employees": 173,
    "active_sites": 15,
    "operational_stores": 36,
    "todays_punches": 145,
    "currently_working": 23
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

---

## Server-Sent Events (SSE)

### What is SSE?

Server-Sent Events allow the server to push real-time updates to the client over a single HTTP connection. Unlike WebSockets, SSE is unidirectional (server to client) and works over standard HTTP.

### Why Use SSE?

- ✅ Real-time streaming responses
- ✅ Progressive answer display
- ✅ Better user experience
- ✅ Works through firewalls (HTTP)
- ✅ Automatic reconnection
- ✅ Simple to implement

### SSE Client Examples

#### JavaScript (Browser)

```javascript
const eventSource = new EventSource(
  'http://localhost:8000/api/query/stream?question=How%20many%20employees'
);

// Listen for specific events
eventSource.addEventListener('start', (e) => {
  const data = JSON.parse(e.data);
  console.log('Started:', data);
});

eventSource.addEventListener('progress', (e) => {
  const data = JSON.parse(e.data);
  console.log('Progress:', data.message);
});

eventSource.addEventListener('answer', (e) => {
  const data = JSON.parse(e.data);
  console.log('Answer:', data.answer);
  // Display answer to user
});

eventSource.addEventListener('done', (e) => {
  console.log('Complete!');
  eventSource.close();
});

eventSource.addEventListener('error', (e) => {
  console.error('Error:', e);
  eventSource.close();
});
```

#### Python

```python
import requests
import json

url = "http://localhost:8000/api/query/stream"
params = {
    "question": "How many employees?",
    "agent_type": "auto"
}

response = requests.get(url, params=params, stream=True)

for line in response.iter_lines():
    if line:
        line = line.decode('utf-8')
        if line.startswith('data: '):
            data = json.loads(line[6:])
            print(f"Event: {data}")
```

#### cURL

```bash
curl -N http://localhost:8000/api/query/stream\?question\=How%20many%20employees
```

---

## Error Handling

### Error Response Format

```json
{
  "error": "Error Type",
  "message": "Human-readable error message",
  "details": "Additional error details"
}
```

### HTTP Status Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Invalid input parameters |
| 404 | Not Found | Endpoint doesn't exist |
| 500 | Internal Error | Server processing error |
| 503 | Service Unavailable | Crew not initialized or DB down |

### Common Errors

**503 Service Unavailable**
```json
{
  "detail": "Crew not initialized"
}
```
*Solution*: Wait for server to fully start

**500 Internal Server Error**
```json
{
  "detail": "Query processing failed: Database connection timeout"
}
```
*Solution*: Check database connectivity

---

## Rate Limiting

**Current Version**: No rate limiting (development)

**Recommended for Production**:
- 60 requests per minute per IP
- 1000 requests per hour per API key

---

## Examples

### Complete Integration Example

```html
<!DOCTYPE html>
<html>
<head>
    <title>Warehouse Chat</title>
</head>
<body>
    <div id="chat"></div>
    <input id="question" type="text" placeholder="Ask a question...">
    <button onclick="askQuestion()">Send</button>

    <script>
        function askQuestion() {
            const question = document.getElementById('question').value;
            const chatDiv = document.getElementById('chat');

            // Add user message
            chatDiv.innerHTML += `<p><strong>You:</strong> ${question}</p>`;

            // Connect to SSE endpoint
            const eventSource = new EventSource(
                `http://localhost:8000/api/query/stream?question=${encodeURIComponent(question)}`
            );

            eventSource.addEventListener('answer', (e) => {
                const data = JSON.parse(e.data);
                chatDiv.innerHTML += `<p><strong>AI:</strong> ${data.answer}</p>`;
                eventSource.close();
            });

            eventSource.addEventListener('error', () => {
                chatDiv.innerHTML += `<p><em>Error occurred</em></p>`;
                eventSource.close();
            });
        }
    </script>
</body>
</html>
```

### React Integration

```jsx
import { useState, useEffect } from 'react';

function WarehouseChat() {
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState('');

  const askQuestion = () => {
    setMessages([...messages, { type: 'user', text: question }]);

    const eventSource = new EventSource(
      `http://localhost:8000/api/query/stream?question=${encodeURIComponent(question)}`
    );

    eventSource.addEventListener('answer', (e) => {
      const data = JSON.parse(e.data);
      setMessages(prev => [...prev, { type: 'ai', text: data.answer }]);
      eventSource.close();
    });

    setQuestion('');
  };

  return (
    <div>
      {messages.map((msg, i) => (
        <div key={i}>{msg.type}: {msg.text}</div>
      ))}
      <input value={question} onChange={e => setQuestion(e.target.value)} />
      <button onClick={askQuestion}>Send</button>
    </div>
  );
}
```

### Python Client

```python
import requests
import json

class WarehouseClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def ask_question(self, question, agent_type="auto"):
        """Ask a question and get complete answer"""
        response = requests.post(
            f"{self.base_url}/api/query",
            json={
                "question": question,
                "agent_type": agent_type
            }
        )
        return response.json()

    def ask_question_stream(self, question, agent_type="auto"):
        """Ask a question with streaming response"""
        response = requests.get(
            f"{self.base_url}/api/query/stream",
            params={
                "question": question,
                "agent_type": agent_type
            },
            stream=True
        )

        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    yield data

# Usage
client = WarehouseClient()

# Regular request
result = client.ask_question("How many employees?")
print(result['answer'])

# Streaming request
for event in client.ask_question_stream("Show me overtime"):
    if 'answer' in event:
        print(event['answer'])
```

---

## Interactive Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These interfaces allow you to:
- Browse all endpoints
- See request/response schemas
- Test API calls directly
- Download OpenAPI specification

---

## Best Practices

### 1. Use SSE for User-Facing Applications
```javascript
// Better UX with progressive responses
const eventSource = new EventSource(url);
```

### 2. Handle Errors Gracefully
```javascript
eventSource.addEventListener('error', (e) => {
  // Show error message to user
  // Attempt reconnection
  // Log error for debugging
});
```

### 3. Close Connections
```javascript
// Always close when done
eventSource.addEventListener('done', () => {
  eventSource.close();
});
```

### 4. Set Appropriate Timeouts
```python
# For regular requests
requests.post(url, json=data, timeout=30)
```

### 5. Use Specific Agents When Known
```json
{
  "question": "SELECT * FROM employees",
  "agent_type": "sql_expert"  // Faster than auto-selection
}
```

---

## Deployment

### Production Checklist

- [ ] Set up authentication (API keys/JWT)
- [ ] Implement rate limiting
- [ ] Configure CORS for specific domains
- [ ] Set up HTTPS/SSL
- [ ] Add logging and monitoring
- [ ] Configure database connection pooling
- [ ] Set up error tracking (Sentry, etc.)
- [ ] Add request validation
- [ ] Implement caching where appropriate
- [ ] Set up health monitoring

### Environment Variables

```env
# Required
OPENAI_API_KEY=your_key
DB_HOST=localhost
DB_NAME=warehouse_management
DB_USER=warehouse_user
DB_PASSWORD=warehouse_pass123

# Optional
PORT=8000
HOST=0.0.0.0
LOG_LEVEL=info
CORS_ORIGINS=https://your-frontend.com
```

---

## Support

For issues, questions, or feature requests:
- Check the main README.md
- Review ARCHITECTURE.md for system details
- Open an issue on GitHub
- Consult FastAPI documentation: https://fastapi.tiangolo.com

---

## Changelog

### Version 1.0.0
- Initial release
- REST API endpoints
- SSE streaming support
- 6 specialized AI agents
- Database statistics
- Health checks
- Interactive documentation
