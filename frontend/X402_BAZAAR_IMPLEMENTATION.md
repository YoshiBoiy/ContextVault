# x402 Bazaar Extension Implementation

## ✅ Implementation Complete

x402 Bazaar extension has been successfully integrated with discovery metadata for all context service endpoints.

## 📦 Packages Installed

- `@x402/next` (v2.2.0) - Next.js middleware integration
- `@x402/core` - Core x402 functionality  
- `@x402/evm` - EVM payment scheme support
- `@x402/extensions` - Bazaar discovery extension

## 🏗️ Architecture Changes

### Payment Flow (Before → After)

**Before:**
```
Frontend → Backend /api/pay → Backend creates payment → Grant created
```

**After (x402 Middleware Handles All Payments):**
```
Frontend → x402 Middleware (payment required) → Backend /api/protected/* → Grant validated
```

### Key Changes

1. **x402 Middleware handles ALL payments** - Users pay before accessing any protected API
2. **Backend no longer creates payments** - Only validates and processes requests after payment
3. **Discovery metadata** - All endpoints have Bazaar discovery metadata for service discovery
4. **Protected routes** - All module/context APIs go through `/api/protected/*`

## 📝 Discovery Metadata Configured

### 1. **GET /api/protected/modules**
- Price: $0.001
- Description: List available context modules
- Output Schema: Modules array with quality signals

### 2. **GET /api/protected/modules/:module_id**
- Price: $0.001
- Description: Get detailed module information
- Output Schema: Full module details with endpoint, pricing, metadata

### 3. **POST /api/protected/modules/search**
- Price: $0.002 (higher for vector search)
- Description: Vector search for modules by semantic similarity
- Output Schema: Search results with similarity scores

### 4. **POST /api/protected/orchestrate**
- Price: $0.05 (higher - multiple modules)
- Description: Run full orchestration chain (draft → compliance → validator → output)
- Output Schema: Orchestration result with stages, payment chain, final output

### 5. **POST /api/protected/invoke**
- Price: $0.02 (module-specific pricing)
- Description: Invoke a specific context module with input text
- Output Schema: Module output with status, execution time, event ID

### 6. **GET /api/protected/context-packs**
- Price: $0.001
- Description: List available context packs (logical bundles of knowledge)
- Output Schema: Packs array with metadata

### 7. **GET /api/protected/context-items**
- Price: $0.001
- Description: List vector-searchable context items from packs
- Output Schema: Context items array

## 🔧 Configuration

### Environment Variables (`.env` or `.env.local`)

```bash
# Backend API URL (for proxy)
NEXT_PUBLIC_API_URL=http://localhost:8000/api

# x402 Payment Configuration
NEXT_PUBLIC_X402_PAY_TO=0xYourAddress
NEXT_PUBLIC_X402_FACILITATOR_URL=https://x402.org/facilitator

# Enable x402 protected routes (default: true)
# Set to 'false' to use direct backend (legacy mode)
NEXT_PUBLIC_USE_X402_PROTECTED=true
```

### Middleware Configuration

Location: `/frontend/middleware.ts`

- Network: `eip155:84532` (Base Sepolia)
- Payment Recipient: Configured via `NEXT_PUBLIC_X402_PAY_TO`
- Facilitator: `https://x402.org/facilitator`

## 🚀 Usage

### Default Behavior (x402 Payments Enabled)

All API calls automatically go through x402 middleware:

```typescript
// This call now requires x402 payment before accessing
const modules = await api.listModules();
// → Calls /api/protected/modules
// → x402 middleware requires $0.001 payment
// → After payment, proxies to backend
```

### Legacy Mode (Direct Backend)

Set `NEXT_PUBLIC_USE_X402_PROTECTED=false`:

```typescript
// Direct backend calls (no x402 middleware)
const modules = await api.listModules();
// → Calls http://localhost:8000/api/modules directly
```

## 🔄 Backend Changes Required

Since x402 middleware handles all payments, the backend should be updated to:

1. **Remove payment creation logic** from `/api/pay` endpoint
2. **Validate x402 payment receipts** from middleware instead
3. **Create grants based on x402 payment verification**
4. **Keep grant validation** for `/api/invoke` and `/api/orchestrate`

### Current Status

- ✅ Frontend middleware configured
- ✅ Discovery metadata declared
- ✅ Protected routes working
- ⚠️ Backend still has payment creation logic (needs update)

## 📚 Discovery Metadata Format

Each endpoint includes:

```typescript
extensions: {
  ...declareDiscoveryExtension({
    output: {
      example: { /* Example response */ },
      schema: { /* JSON Schema for response */ }
    }
  })
}
```

This enables:
- **Service Discovery** - Clients can discover available endpoints and their schemas
- **Price Discovery** - Clients know prices before calling
- **Schema Validation** - Response structure is documented
- **Bazaar Integration** - Services can be listed in x402 Bazaar marketplace

## 🧪 Testing

1. Start frontend:
   ```bash
   cd frontend
   npm run dev
   ```

2. Make a request to protected endpoint:
   ```bash
   curl http://localhost:3000/api/protected/modules
   ```

3. Expected: x402 payment request from middleware

4. After payment, request is proxied to backend and response returned

## 📖 References

- x402 Bazaar Documentation: https://x402.org/bazaar
- x402 Extensions: `@x402/extensions`
- Example based on Express.js pattern adapted for Next.js App Router

## ⚠️ Notes

1. **Middleware Warning**: Next.js shows deprecation warning about middleware convention. This is expected with x402 package and can be ignored.

2. **Payment Recipient**: Must be set to a valid Ethereum address on Base Sepolia network.

3. **Network**: Currently configured for Base Sepolia testnet (`eip155:84532`). Change for production.

4. **Backward Compatibility**: Setting `NEXT_PUBLIC_USE_X402_PROTECTED=false` allows direct backend access for legacy/testing.

