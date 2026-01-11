# Fetch Error Fix

## ✅ Fixed: "failed to fetch" Error

### Problem
The frontend was failing to fetch data from the API with a "failed to fetch" error, and there were hardcoded URLs throughout the codebase.

### Solution

#### 1. **Removed Hardcoded URLs**

**Frontend:**
- ✅ `lib/api.ts` - Removed hardcoded `http://localhost:8000/api` fallback
- ✅ `app/api/protected/[...path]/route.ts` - Removed hardcoded `http://localhost:8000/api` fallback
- ✅ `components/SwarmVisualizer.tsx` - Removed hardcoded `ws://localhost:8000/ws/swarm`
- ✅ `middleware.ts` - Removed hardcoded `http://localhost:8001/apply` endpoint

**Backend:**
- ✅ `main.py` - Made CORS origins configurable via `ALLOWED_ORIGINS`
- ✅ `main.py` - Made host/port configurable via `HOST` and `PORT`
- ✅ `services/compliance_context_service.py` - Removed hardcoded `BACKEND_URL`
- ✅ `services/claim_validator_service.py` - Removed hardcoded `BACKEND_URL`
- ✅ `mock_agent.py` - Removed hardcoded WebSocket URL

#### 2. **Improved Error Handling**

**Frontend `lib/api.ts`:**
- ✅ Added network error detection (CORS, connection refused, etc.)
- ✅ Improved error messages that guide users to configure missing variables
- ✅ Added try-catch around fetch with proper error propagation

**Protected Route:**
- ✅ Checks for `NEXT_PUBLIC_API_URL` before proxying
- ✅ Returns helpful error message if not configured

#### 3. **Environment Variable Configuration**

**Required:**
- `NEXT_PUBLIC_API_URL` - Backend API URL (required for direct backend access)
- `NEXT_PUBLIC_WS_URL` - WebSocket URL (optional - constructed from API_URL if not set)

**Optional:**
- `NEXT_PUBLIC_X402_PAY_TO` - x402 payment recipient
- `NEXT_PUBLIC_X402_FACILITATOR_URL` - x402 facilitator URL
- `NEXT_PUBLIC_USE_X402_PROTECTED` - Enable x402 middleware (default: false)

### Setup Instructions

1. **Create `frontend/.env.local`:**
   ```bash
   NEXT_PUBLIC_API_URL=http://localhost:8000/api
   ```

2. **For WebSocket (optional):**
   ```bash
   NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/swarm
   ```

3. **Restart Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

### Error Messages

If `NEXT_PUBLIC_API_URL` is not set:
- Console warning: `NEXT_PUBLIC_API_URL is not set. Using relative path /api. Please configure it in .env.local for production.`
- Network error: `Failed to connect to API at [url]. Please ensure the backend is running and NEXT_PUBLIC_API_URL is configured correctly.`

If protected route is called without config:
- Response: `{ error: 'Backend URL not configured. Please set NEXT_PUBLIC_API_URL in .env.local' }`

### Testing

1. **Check API connection:**
   ```bash
   curl http://localhost:8000/api/context-packs
   ```

2. **Verify frontend config:**
   - Check browser console for warnings
   - API calls should succeed or show helpful error messages

3. **Test protected route:**
   ```bash
   curl http://localhost:3000/api/protected/modules
   ```

### Notes

- All hardcoded values removed except development defaults
- Backend CORS still has default for localhost development (can be overridden with `ALLOWED_ORIGINS`)
- WebSocket URL is automatically constructed from API URL if `NEXT_PUBLIC_WS_URL` is not set
- Relative paths (`/api`) used as fallback for same-origin requests during development

