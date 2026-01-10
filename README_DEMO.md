# ContextVault AI Demo Agent & Purchase Logs

This document explains how to use the AI-powered demo agent and view purchase logs.

## 🤖 AI Demo Agent

The AI demo agent (`demo_agent.py`) is an intelligent agent powered by OpenAI that:
1. **Reasons about tasks** - Uses AI to understand what needs to be accomplished
2. **Intelligently searches** - Generates search queries based on task requirements
3. **Selects optimal modules** - Uses AI to choose the best module for the task based on capabilities and cost
4. **Generates smart inputs** - Creates contextually appropriate input text for modules
5. **Purchases/unlocks access** - Creates a demo payment and grant
6. **Invokes modules** - Uses the module with AI-generated input
7. **Displays comprehensive summary** - Shows all decisions and results

### AI Capabilities

- **Task Understanding**: Analyzes your task description and determines what kind of context is needed
- **Module Selection**: Evaluates available modules and selects the best match based on:
  - Task requirements
  - Module descriptions and capabilities
  - Price vs. quality signals
  - Category matching
- **Input Generation**: Creates intelligent, specific input text tailored to the selected module's purpose
- **Fallback Mode**: If `OPENAI_API_KEY` is not set, uses heuristic-based decision making

### Running the AI Demo Agent

**Prerequisites:**
- Backend services must be running (ports 8000, 8001, 8002)
- MongoDB connection must be active
- At least one module must be available in the database
- (Optional) `OPENAI_API_KEY` in `.env` file for AI reasoning

**Basic usage (with default task):**
```bash
python3 demo_agent.py
```

**With a specific task:**
```bash
python3 demo_agent.py "I need to create a compliance report for a fintech board meeting about stablecoin adoption"
```

**More examples:**
```bash
# Financial compliance task
python3 demo_agent.py "Validate financial claims for a marketing presentation"

# General validation task
python3 demo_agent.py "Check if this text meets regulatory compliance standards"

# Custom task
python3 demo_agent.py "Your custom task description here"
```

**Note:** If `OPENAI_API_KEY` is not set, the agent will still work but use simple heuristics instead of AI reasoning.

**Example output (with AI enabled):**
```
[2024-01-15 10:30:00] [INFO] 🤖 Starting AI Demo Agent: ai_demo_agent_001
[2024-01-15 10:30:00] [INFO] 🧠 AI Reasoning: ENABLED
[2024-01-15 10:30:00] [INFO] 📋 Task: I need to create a compliance report for a fintech board meeting
[2024-01-15 10:30:01] [INFO] 🧠 Using AI to reason about task...
[2024-01-15 10:30:02] [INFO] 💭 AI Reasoning: The task requires compliance context, so searching for compliance-related modules...
[2024-01-15 10:30:02] [INFO] 🔍 AI suggests searching for: 'fintech compliance board reporting'
[2024-01-15 10:30:03] [INFO] 🔍 Searching for modules: 'fintech compliance board reporting'
[2024-01-15 10:30:03] [INFO] ✅ Found 2 modules matching 'fintech compliance board reporting'
[2024-01-15 10:30:04] [INFO] 🤖 Using AI to select the best module for the task...
[2024-01-15 10:30:05] [INFO] 🤖 AI selected: Fintech Compliance Context Service (index 0)
[2024-01-15 10:30:05] [INFO]    Reasoning: Best match for fintech compliance reporting needs
[2024-01-15 10:30:06] [INFO] 💰 Getting quote for compliance-context-v1 (1 invocation(s))...
[2024-01-15 10:30:07] [INFO] 💳 Purchasing access to compliance-context-v1...
[2024-01-15 10:30:08] [INFO] 📝 Using AI to generate input text for the module...
[2024-01-15 10:30:09] [INFO] 📝 AI-generated input: Generate a compliance report framework for stablecoin adoption discussion...
[2024-01-15 10:30:10] [INFO] ⚡ Invoking compliance-context-v1...
[2024-01-15 10:30:10] [INFO] ✅ Invocation successful!
```

### What the AI Demo Agent Does

1. **AI Task Analysis**: Uses OpenAI to understand the task and determine requirements
2. **AI Search Query Generation**: Generates optimal search queries based on task analysis
3. **Search/List Modules**: Uses the `/api/modules/search` or `/api/modules` endpoint
4. **AI Module Selection**: Evaluates all available modules and selects the best match
5. **Get Quote**: Calls `/api/quote` to get pricing information
6. **Purchase**: Uses the demo endpoint `/api/demo/pay` which creates a mock x402 payment receipt
7. **AI Input Generation**: Creates contextually appropriate input text for the selected module
8. **Invoke**: Calls `/api/invoke` with the grant to actually use the module
9. **Comprehensive Summary**: Shows all AI decisions, transaction details, and results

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
