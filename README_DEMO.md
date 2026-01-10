# ContextVault Demo Agent & Purchase Logs

This document explains how to use the demo agent and view purchase logs.

## 🚀 Demo Agent

The demo agent (`demo_agent.py`) simulates an agent that:
1. Searches or lists available context modules
2. Gets a price quote for a module
3. Purchases/unlocks access to the module (creates a demo payment)
4. Invokes the module with the grant
5. Displays a summary of the transaction

### Running the Demo Agent

**Prerequisites:**
- Backend services must be running (ports 8000, 8001, 8002)
- MongoDB connection must be active
- At least one module must be available in the database

**Basic usage:**
```bash
python3 demo_agent.py
```

**With search query:**
```bash
python3 demo_agent.py "compliance rules"
```

**Example output:**
```
[2024-01-15 10:30:00] [INFO] 🤖 Starting Demo Agent: demo_agent_001
[2024-01-15 10:30:01] [INFO] 🔍 Searching for modules: 'compliance rules'
[2024-01-15 10:30:01] [INFO] ✅ Found 2 modules matching 'compliance rules'
[2024-01-15 10:30:02] [INFO] 💰 Getting quote for compliance-context-v1 (1 invocation(s))...
[2024-01-15 10:30:02] [INFO] ✅ Quote: $0.02 USD (Quote ID: quote_abc123...)
[2024-01-15 10:30:03] [INFO] 💳 Purchasing access to compliance-context-v1...
[2024-01-15 10:30:03] [INFO] ✅ Purchase successful!
[2024-01-15 10:30:03] [INFO]    Payment ID: demo_abc123...
[2024-01-15 10:30:03] [INFO]    Grant ID: grant_def456...
[2024-01-15 10:30:04] [INFO] ⚡ Invoking compliance-context-v1...
[2024-01-15 10:30:04] [INFO] ✅ Invocation successful!
```

### What the Demo Agent Does

1. **Search/List Modules**: Uses the `/api/modules/search` or `/api/modules` endpoint
2. **Get Quote**: Calls `/api/quote` to get pricing information
3. **Purchase**: Uses the demo endpoint `/api/demo/pay` which creates a mock x402 payment receipt
4. **Invoke**: Calls `/api/invoke` with the grant to actually use the module
5. **Summary**: Shows all transaction details

The demo agent uses the `/api/demo/pay` endpoint which bypasses the real x402 middleware and creates mock payments for testing purposes.

## 📊 Purchase Logs Page

The purchase logs page (`/logs`) displays all payment transactions and their associated access grants.

### Features

- **View All Payments**: See all payment transactions in chronological order
- **Filter by Payer**: Filter payments by payer ID (e.g., `demo_agent_001`)
- **Payment Details**: View payment ID, amount, payer, payee, transaction hash, and timestamp
- **Access Grants**: See all grants created from each payment, including:
  - Grant ID
  - Module ID (with link to module page)
  - Expiration time
  - Status (active/expired)
- **Statistics**: Display total transactions, total value, and active grants
- **Auto-refresh**: Updates every 10 seconds automatically

### Accessing the Logs Page

1. Start the frontend: `cd frontend && npm run dev`
2. Navigate to: http://localhost:3000/logs
3. Or click "Purchase Logs" button on the main page

### API Endpoint

The logs page uses the `/api/payments` endpoint:

```
GET /api/payments?limit=50&payer=demo_agent_001&module_id=compliance-context-v1
```

**Response:**
```json
{
  "payments": [
    {
      "_id": "...",
      "payment_id": "demo_abc123...",
      "payer": "demo_agent_001",
      "payee": "module:compliance-context-v1",
      "amount": 0.02,
      "currency": "USD",
      "status": "completed",
      "receipt": {
        "x402_tx_hash": "demo_abc123...",
        "timestamp": "2024-01-15T10:30:03",
        "payer_address": "x402:demo_agent_001",
        "payee_address": "x402:module:compliance-context-v1",
        "amount": "0.02",
        "currency": "USD",
        "network": "demo",
        "mock": true
      },
      "created_at": "2024-01-15T10:30:03",
      "grants": [
        {
          "grant_id": "grant_def456...",
          "module_id": "compliance-context-v1",
          "granted_to": "demo_agent_001",
          "expires_at": "2024-01-15T10:32:03",
          "status": "active"
        }
      ]
    }
  ],
  "total": 1
}
```

## 🔧 Configuration

### Demo Endpoint

The `/api/demo/pay` endpoint creates mock payments for testing. It:
- Creates a mock x402 receipt with `mock: true`
- Stores the payment in the `payments` collection
- Creates an access grant with TTL (default: 2 minutes)
- Returns payment and grant details

**Note:** In production, this endpoint should be disabled or protected. Real payments should go through the x402 middleware.

### Backend Configuration

Make sure your `.env` file has:
```bash
MONGODB_URL=mongodb+srv://...
VOYAGE_API_KEY=...
BACKEND_URL=http://localhost:8000
GRANT_TTL_MINUTES=2
```

### Frontend Configuration

The frontend defaults to direct backend connection (not using x402 middleware). To enable x402 middleware protection, set:

```bash
NEXT_PUBLIC_USE_X402_PROTECTED=true
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## 🧪 Testing the Full Flow

1. **Start all services:**
   ```bash
   ./start_all.sh
   cd frontend && npm run dev
   ```

2. **Run the demo agent:**
   ```bash
   python3 demo_agent.py "compliance"
   ```

3. **View the purchase:**
   - Open http://localhost:3000/logs
   - You should see the payment created by the demo agent
   - Click on module IDs to view module details

4. **Run multiple demos:**
   ```bash
   python3 demo_agent.py "compliance"
   python3 demo_agent.py "validation"
   python3 demo_agent.py
   ```

5. **Filter by payer:**
   - On the logs page, enter `demo_agent_001` in the filter
   - See only payments from that agent

## 📝 Notes

- Demo payments are marked with `mock: true` and a yellow "Demo" badge
- Grants expire after the TTL (default: 2 minutes)
- The logs page auto-refreshes every 10 seconds
- All timestamps are in UTC
- Payment IDs and transaction hashes are prefixed with `demo_` for demo payments
