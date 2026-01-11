# Frontend x402 Error Fix

## Problem
Frontend was getting "API request failed" error because it was trying to use protected routes (`/api/protected/*`) which require x402 payment (returns 402).

## Solution
Changed the default behavior so protected routes are **opt-in** instead of default.

### Changes Made

1. **Updated `frontend/lib/api.ts`**:
   - Changed default: `USE_PROTECTED_ROUTES = process.env.NEXT_PUBLIC_USE_X402_PROTECTED === 'true'`
   - Previously: `!== 'false'` (enabled by default)
   - Now: `=== 'true'` (disabled by default, opt-in)
   
   - Added 402 error handling:
     - Detects 402 Payment Required status
     - Extracts payment details from headers
     - Provides better error messages

2. **Updated `frontend/app/page.tsx`**:
   - Added 402 error handling in `loadModules()` and `handleSearch()`
   - Shows helpful message when payment required
   - Gracefully handles empty state

## Current Behavior

### Default (No env var or `NEXT_PUBLIC_USE_X402_PROTECTED=false`):
- ✅ Uses direct backend: `http://localhost:8000/api`
- ✅ No payment required
- ✅ Works out of the box

### With x402 Enabled (`NEXT_PUBLIC_USE_X402_PROTECTED=true`):
- Uses protected routes: `/api/protected/*`
- Requires x402 payment (returns 402)
- Shows payment UI when payment required

## How to Test

### Option 1: Use Direct Backend (Default - Recommended for Development)
```bash
# No env var needed, or set:
NEXT_PUBLIC_USE_X402_PROTECTED=false
```
- Frontend calls: `http://localhost:8000/api/modules`
- Status: 200 OK
- No payment required

### Option 2: Test x402 Middleware
```bash
# In frontend/.env or .env.local:
NEXT_PUBLIC_USE_X402_PROTECTED=true
```
- Frontend calls: `/api/protected/modules`
- Status: 402 Payment Required
- Shows payment UI (when implemented)

## Restart Required

After these changes, **restart the Next.js frontend** to pick up the updates:

```bash
# Stop current frontend (Ctrl+C)
# Then restart:
cd frontend
npm run dev
```

The app should now work without errors! 🎉

