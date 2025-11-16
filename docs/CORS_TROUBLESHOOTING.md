# CORS Troubleshooting Guide

Complete guide to fixing CORS (Cross-Origin Resource Sharing) errors in the Warehouse Management AI API.

## What is CORS?

CORS is a security feature that controls which websites can access your API from a browser.

**Example CORS Error:**
```
Access to fetch at 'http://localhost:8000/api/query' from origin 'http://localhost:3000'
has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header is present
on the requested resource.
```

---

## Quick Fix (Already Applied!)

Your API now has CORS properly configured in [src/api/app_flow.py](../src/api/app_flow.py):

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows ALL origins (good for development)
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "Accept",
        "Origin",
        "X-Requested-With",
        "Cache-Control",
    ],
    expose_headers=[
        "Content-Type",
        "Cache-Control",
        "X-Accel-Buffering",  # Important for SSE
    ],
)
```

**This allows:**
- ✅ All origins (`*` = any website)
- ✅ All standard HTTP methods
- ✅ Common headers
- ✅ SSE streaming

---

## Test if CORS is Working

### Method 1: Browser Console

Open your browser console (F12) and run:

```javascript
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(data => console.log('✅ CORS working:', data))
  .catch(e => console.error('❌ CORS error:', e));
```

**Expected Output:**
```javascript
✅ CORS working: {status: "healthy", agents: 11, pipeline: "8-stage dynamic flow"}
```

### Method 2: Test HTML File

I've created a test file for you. Open [test_cors.html](../test_cors.html) in your browser.

### Method 3: cURL (Check Headers)

```bash
curl -H "Origin: http://localhost:3000" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     http://localhost:8000/api/query \
     -v
```

**Look for these headers in response:**
```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type, ...
```

---

## Common CORS Errors and Fixes

### Error 1: "No 'Access-Control-Allow-Origin' header"

**Error:**
```
No 'Access-Control-Allow-Origin' header is present on the requested resource
```

**Cause:** CORS middleware not configured or API not running.

**Fix:**
```bash
# 1. Make sure API is running
cd scripts && ./start_api_flow.sh

# 2. Verify CORS is configured (check src/api/app_flow.py lines 27-45)

# 3. Restart the API after any changes
# Press Ctrl+C and restart
```

---

### Error 2: "Credentials mode is 'include'"

**Error:**
```
The value of the 'Access-Control-Allow-Origin' header must not be the wildcard '*'
when the request's credentials mode is 'include'
```

**Cause:** Using `credentials: 'include'` in fetch with `allow_origins=["*"]`

**Fix Option 1 - Remove credentials (easier):**
```javascript
// Don't use credentials: 'include'
fetch('http://localhost:8000/api/query', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    // credentials: 'include',  ← Remove this line
    body: JSON.stringify({question: "..."})
})
```

**Fix Option 2 - Specify exact origins:**
```python
# In src/api/app_flow.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",  # Vite
        "http://127.0.0.1:3000",
    ],  # Instead of ["*"]
    allow_credentials=True,
    # ...
)
```

---

### Error 3: "Method not allowed"

**Error:**
```
Method POST is not allowed by Access-Control-Allow-Methods
```

**Cause:** POST not in allowed methods.

**Fix:** Already fixed! POST is in the allowed methods list.

---

### Error 4: "Header not allowed"

**Error:**
```
Request header field X-Custom-Header is not allowed by Access-Control-Allow-Headers
```

**Fix:** Add your custom header to the list:
```python
allow_headers=[
    "Content-Type",
    "Authorization",
    "Accept",
    "X-Custom-Header",  # Add your header here
    # ...
],
```

---

### Error 5: SSE Streaming CORS Issues

**Error:**
```
EventSource connection failed (CORS)
```

**Fix:** Already applied! The SSE endpoint now includes proper headers:
```python
return EventSourceResponse(
    event_generator(),
    headers={
        "Cache-Control": "no-cache",
        "X-Accel-Buffering": "no",
    }
)
```

**Client side - Use POST for SSE:**
```javascript
// EventSource doesn't support POST by default
// Use fetch with streaming instead:

const response = await fetch('http://localhost:8000/api/query/stream', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({question: "How many employees?"})
});

const reader = response.body.getReader();
const decoder = new TextDecoder();

while (true) {
    const {done, value} = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value);
    console.log(chunk);
}
```

---

## Production CORS Configuration

### For Production (Restrict Origins)

**Update `src/api/app_flow.py`:**
```python
import os

# Get allowed origins from environment
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,https://yourdomain.com"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Specific domains only
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],  # Only needed methods
    allow_headers=["Content-Type", "Authorization"],
    expose_headers=["Content-Type"],
)
```

**In `.env`:**
```env
ALLOWED_ORIGINS=https://yourdomain.com,https://app.yourdomain.com
```

---

## Testing CORS from Different Clients

### JavaScript (Browser)

```javascript
// Regular request
fetch('http://localhost:8000/api/query', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        question: 'How many employees in California?'
    })
})
.then(r => r.json())
.then(data => console.log(data))
.catch(e => console.error('CORS Error:', e));
```

### React

```jsx
import { useState, useEffect } from 'react';

function App() {
    const [answer, setAnswer] = useState('');

    const askQuestion = async () => {
        try {
            const response = await fetch('http://localhost:8000/api/query', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    question: 'How many employees in California?'
                })
            });

            const data = await response.json();
            setAnswer(data.answer);
        } catch (error) {
            console.error('CORS Error:', error);
        }
    };

    return (
        <div>
            <button onClick={askQuestion}>Ask Question</button>
            <p>{answer}</p>
        </div>
    );
}
```

### Vue.js

```vue
<template>
  <div>
    <button @click="askQuestion">Ask Question</button>
    <p>{{ answer }}</p>
  </div>
</template>

<script>
export default {
  data() {
    return {
      answer: ''
    }
  },
  methods: {
    async askQuestion() {
      try {
        const response = await fetch('http://localhost:8000/api/query', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({
            question: 'How many employees in California?'
          })
        });

        const data = await response.json();
        this.answer = data.answer;
      } catch (error) {
        console.error('CORS Error:', error);
      }
    }
  }
}
</script>
```

### Angular

```typescript
import { HttpClient } from '@angular/common/http';

export class AppComponent {
  answer = '';

  constructor(private http: HttpClient) {}

  askQuestion() {
    this.http.post<any>('http://localhost:8000/api/query', {
      question: 'How many employees in California?'
    }).subscribe(
      data => this.answer = data.answer,
      error => console.error('CORS Error:', error)
    );
  }
}
```

---

## Advanced CORS Scenarios

### Scenario 1: Multiple Frontends

```python
# Different frontends on different ports
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev
        "http://localhost:5173",  # Vite dev
        "http://localhost:8080",  # Vue dev
        "https://yourdomain.com", # Production
    ],
    # ...
)
```

### Scenario 2: Dynamic Origins

```python
from fastapi.middleware.cors import CORSMiddleware

# Allow all localhost ports for development
import re

def is_allowed_origin(origin: str) -> bool:
    """Check if origin is allowed"""
    # Allow localhost on any port
    if re.match(r'http://localhost:\d+', origin):
        return True
    # Allow production domains
    if origin in ['https://yourdomain.com']:
        return True
    return False

# Custom CORS middleware with origin validation
# (More complex, use only if needed)
```

### Scenario 3: Preflight Caching

```python
# Cache preflight requests for 1 hour
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    max_age=3600,  # Cache preflight for 1 hour
)
```

---

## Debugging CORS Issues

### Check 1: Is the API Running?

```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy",...}`

### Check 2: Check CORS Headers

```bash
curl -I http://localhost:8000/health
```

Look for:
```
Access-Control-Allow-Origin: *
```

### Check 3: Test OPTIONS Request

```bash
curl -X OPTIONS http://localhost:8000/api/query \
  -H "Origin: http://localhost:3000" \
  -H "Access-Control-Request-Method: POST" \
  -v
```

### Check 4: Browser DevTools

1. Open DevTools (F12)
2. Go to Network tab
3. Make a request
4. Click on the request
5. Check "Response Headers" for CORS headers

---

## Restart API After Changes

**Important:** Always restart the API after making CORS changes:

```bash
# Stop the API (Ctrl+C)
# Then restart
cd scripts && ./start_api_flow.sh
```

---

## Summary

### ✅ CORS is Already Fixed!

Your API now has:
- ✅ `allow_origins=["*"]` - All origins allowed
- ✅ All standard methods (GET, POST, etc.)
- ✅ All necessary headers
- ✅ SSE-specific headers for streaming

### 🧪 Test CORS

```bash
# 1. Make sure API is running
cd scripts && ./start_api_flow.sh

# 2. Open test_cors.html in browser
# OR

# 3. Test in browser console
fetch('http://localhost:8000/health').then(r=>r.json()).then(console.log)
```

### 🔧 If Still Getting Errors

1. **Restart the API** (Ctrl+C and re-run)
2. **Check browser console** for exact error message
3. **Clear browser cache** (Ctrl+Shift+Del)
4. **Try incognito mode** (Ctrl+Shift+N)
5. **Check if using HTTPS** (should be HTTP for localhost)

### 📝 Common Mistakes

❌ Using `https://localhost:8000` (should be `http://`)
❌ API not running
❌ Wrong port number
❌ Old cached response
❌ Browser extension blocking (try incognito)

That's it! Your CORS issues should be resolved. 🎉
