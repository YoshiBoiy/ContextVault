# Environment Variables Setup Guide

## ✅ All Hardcoded Values Removed

All hardcoded URLs, ports, and configuration values have been replaced with environment variables.

## 📋 Required Environment Variables

### Frontend (`.env.local` or `.env`)

```bash
# Backend API URL (required)
NEXT_PUBLIC_API_URL=http://localhost:8000/api

# WebSocket URL (optional - will be constructed from API_URL if not set)
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/swarm

# x402 Payment Configuration (optional)
NEXT_PUBLIC_X402_PAY_TO=0xYourAddress
NEXT_PUBLIC_X402_FACILITATOR_URL=https://x402.org/facilitator
NEXT_PUBLIC_USE_X402_PROTECTED=false

# Compliance Service URL (optional - for middleware examples)
NEXT_PUBLIC_COMPLIANCE_SERVICE_URL=/api/compliance/apply
```

### Backend (`.env`)

```bash
# MongoDB Connection (required)
MONGODB_URL=mongodb+srv://user:password@cluster.mongodb.net/?appName=App

# Voyage AI API Key (required for embeddings)
VOYAGE_API_KEY=your-voyage-api-key

# Server Configuration (optional)
HOST=0.0.0.0
PORT=8000
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Backend Services (optional)
BACKEND_URL=http://localhost:8000
WS_HOST=localhost
WS_PORT=8000

# x402 Configuration (optional)
X402_API_KEY=your-x402-api-key
X402_API_URL=https://api.x402.com/v1
X402_FACILITATOR_URL=https://x402.org/facilitator
JWT_SECRET=your-jwt-secret
```

## 🔧 Configuration Details

### Frontend API Configuration

**File:** `frontend/lib/api.ts`

- **API_BASE_URL**: Uses `NEXT_PUBLIC_API_URL` or defaults to `/api` (relative path)
- **USE_PROTECTED_ROUTES**: Uses `NEXT_PUBLIC_USE_X402_PROTECTED` environment variable
- **Error Handling**: Improved network error messages that indicate missing configuration

### Protected Route Proxy

**File:** `frontend/app/api/protected/[...path]/route.ts`

- **BACKEND_URL**: Uses `NEXT_PUBLIC_API_URL` (required, no fallback)
- Returns 500 error with helpful message if not configured

### WebSocket Connection

**File:** `frontend/components/SwarmVisualizer.tsx`

- **WS_URL**: Uses `NEXT_PUBLIC_WS_URL` or constructs from `NEXT_PUBLIC_API_URL`
- Automatically converts HTTP/HTTPS URLs to WS/WSS for WebSocket connections

### Backend CORS

**File:** `backend/main.py`

- **ALLOWED_ORIGINS**: Uses `ALLOWED_ORIGINS` environment variable (comma-separated)
- Defaults to `http://localhost:3000,http://127.0.0.1:3000` for development

### Backend Server

**File:** `backend/main.py`

- **HOST**: Uses `HOST` environment variable (default: `0.0.0.0`)
- **PORT**: Uses `PORT` environment variable (default: `8000`)

### Backend Services

**Files:** 
- `backend/services/compliance_context_service.py`
- `backend/services/claim_validator_service.py`

- **BACKEND_URL**: Uses `BACKEND_URL` environment variable (required)
- Shows warning if not configured

### Mock Agent

**File:** `backend/mock_agent.py`

- **WS_HOST**: Uses `WS_HOST` environment variable (default: `localhost`)
- **WS_PORT**: Uses `WS_PORT` environment variable (default: `8000`)

## 🚨 Error Messages

### Frontend

If `NEXT_PUBLIC_API_URL` is not set:
- Console error: `NEXT_PUBLIC_API_URL is not set. Please configure it in .env.local`
- Network error: `Failed to connect to API at [url]. Please ensure the backend is running and NEXT_PUBLIC_API_URL is configured correctly.`

### Backend

If `BACKEND_URL` is not set in services:
- Warning: `WARNING: BACKEND_URL is not set. Please configure it in .env`

If `NEXT_PUBLIC_API_URL` is not set in protected route:
- Response: `{ error: 'Backend URL not configured. Please set NEXT_PUBLIC_API_URL in .env.local' }`

## ✅ Verification

1. Check all environment variables are set:
   ```bash
   # Frontend
   cd frontend
   cat .env.local
   
   # Backend
   cat .env
   ```

2. Test API connection:
   ```bash
   curl http://localhost:8000/api/context-packs
   ```

3. Check frontend can connect:
   - Open browser console
   - Should not see configuration errors
   - API calls should succeed or show helpful error messages

## 📝 Notes

- All hardcoded `localhost:8000` references removed
- All hardcoded `localhost:3000` references removed
- All hardcoded WebSocket URLs removed
- All configuration now uses environment variables
- Error messages guide users to configure missing variables

