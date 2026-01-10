# Browser Test URLs for x402 Payment Required

## 🔒 Protected Routes (x402 Middleware Active)

These URLs will return **402 Payment Required** in your browser:

### GET Requests (Open in Browser):

1. **Modules List:**
   ```
   http://localhost:3000/api/protected/modules
   ```
   or with query params:
   ```
   http://localhost:3000/api/protected/modules?page=1&limit=10
   ```

2. **Context Packs:**
   ```
   http://localhost:3000/api/protected/context-packs
   ```

3. **Context Items:**
   ```
   http://localhost:3000/api/protected/context-items
   ```

### POST Requests (Use curl or Postman):

4. **Module Search:**
   ```bash
   curl -X POST http://localhost:3000/api/protected/modules/search \
     -H "Content-Type: application/json" \
     -d '{"query":"fintech compliance","limit":5}'
   ```

5. **Orchestration:**
   ```bash
   curl -X POST http://localhost:3000/api/protected/orchestrate \
     -H "Content-Type: application/json" \
     -d '{"prompt":"Generate a board presentation","modules":["compliance-context-v1"]}'
   ```

6. **Module Invocation:**
   ```bash
   curl -X POST http://localhost:3000/api/protected/invoke \
     -H "Content-Type: application/json" \
     -d '{"module_id":"compliance-context-v1","input":"test","grant_id":"grant_123"}'
   ```

## 🔓 Direct Backend (No x402 - Works Without Payment)

These URLs bypass x402 middleware and work directly:

- `http://localhost:8000/api/modules`
- `http://localhost:8000/api/context-packs`
- `http://localhost:8000/api/context-items`

## 📊 What You'll See

### In Browser (GET requests):
- Status: **402 Payment Required**
- Empty response body: `{}`
- Check Network tab in DevTools to see:
  - Status Code: `402`
  - Response Headers:
    - `payment-required`: JWT token with payment details
    - Contains discovery metadata (Bazaar extension)

### Using curl:
```bash
curl -I http://localhost:3000/api/protected/modules

# Response:
# HTTP/1.1 402 Payment Required
# payment-required: eyJ4NDAyVmVyc2lvbiI6MiwiZXJyb3IiOiJQYXltZW50IHJlcXVpcmVkIiw...
```

## 🧪 Quick Test

Open in your browser:
```
http://localhost:3000/api/protected/modules
```

You should see:
- Browser shows empty response or error
- Network tab shows: **402 Payment Required**
- Response headers contain `payment-required` with payment details

## ✅ Verification

To verify x402 is working:
1. Open browser DevTools (F12)
2. Go to Network tab
3. Visit: `http://localhost:3000/api/protected/modules`
4. Check the request:
   - Status: **402 Payment Required**
   - Headers: Look for `payment-required` header
   - Response: `{}` (empty)

Compare with direct backend:
1. Visit: `http://localhost:8000/api/modules`
2. Check the request:
   - Status: **200 OK**
   - Response: JSON with modules data

