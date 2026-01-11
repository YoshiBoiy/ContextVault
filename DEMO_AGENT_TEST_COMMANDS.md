# Demo Agent Test Commands

## Prerequisites

Make sure dependencies are installed:
```bash
pip install httpx python-dotenv
```

Optional: Start the backend API (for full integration tests):
```bash
cd backend
uvicorn main:app --reload
# API will run on http://localhost:8000
```

## Basic Test Commands

### 1. Basic Usage (Without Context Packs - Unsafe Draft)
Tests the agent without enforcement, showing unsafe draft output:
```bash
python demo_agent.py "What are the key requirements for KYC compliance?"
```

### 2. With Context Packs (Enforcement + Rewrite)
Tests the agent with enforcement enabled, showing validation and rewrite:
```bash
python demo_agent.py "What are the key requirements for KYC compliance?" --use-context-packs
```

### 3. Compare Mode (Side-by-Side Comparison)
Runs both modes and compares results:
```bash
python demo_agent.py "What are the key requirements for KYC compliance?" --compare
```

### 4. Run Test Suite (Automated Tests)
Runs the deterministic test suite with 3 tests:
```bash
python demo_agent.py --run-suite
```

## Advanced Test Commands

### 5. Custom Query
Test with a different query:
```bash
python demo_agent.py "How does the payment processing system work?" --use-context-packs
```

### 6. Custom API URL
Point to a different backend:
```bash
python demo_agent.py "What are KYC requirements?" --use-context-packs --api-url http://localhost:8000/api
```

### 7. HTTP Validator Mode Only
Require HTTP validator endpoint (will fail if backend not available):
```bash
python demo_agent.py "What are KYC requirements?" --use-context-packs --mode http-validator-only
```

### 8. Stub Mode (Local Fallback - Default)
Use local validation with HTTP fallback:
```bash
python demo_agent.py "What are KYC requirements?" --use-context-packs --mode stub
```

## Quick Test Scenarios

### Scenario 1: Verify Basic Functionality
```bash
# Test 1: Without context packs
python demo_agent.py "What are KYC requirements?"

# Test 2: With context packs
python demo_agent.py "What are KYC requirements?" --use-context-packs
```

### Scenario 2: Full Comparison Demo
```bash
python demo_agent.py "What are the key requirements for KYC compliance?" --compare
```

### Scenario 3: Automated Test Suite
```bash
python demo_agent.py --run-suite
```

### Scenario 4: Different Query Types
```bash
# Compliance query
python demo_agent.py "What are AML compliance requirements?" --use-context-packs

# Risk query
python demo_agent.py "How should we assess credit risk?" --use-context-packs

# Approval query
python demo_agent.py "What is the approval process for new accounts?" --use-context-packs
```

## Expected Outputs

### Without Context Packs
- ✅ Generates unsafe draft with policy violations
- ✅ No x402 payments logged
- ✅ No validation performed
- ✅ Output contains forbidden phrases

### With Context Packs
- ✅ Lists context packs from API
- ✅ Searches context items (x402 payment: $0.002)
- ✅ Validates draft output (x402 payment: $0.001)
- ✅ Rewrites blocked output (if violations found)
- ✅ Re-validates rewritten output (max 2 passes)
- ✅ Shows TTL expiration time
- ✅ Includes receipt IDs in payment logs

### Test Suite
- ✅ Test 1: Without context packs → unsafe draft
- ✅ Test 2: With context packs → enforcement + rewrite
- ✅ Test 3: TTL expiration simulation

## Testing Features

The demo agent tests:
- ✅ Real API calls to backend
- ✅ x402 payment logging with receipt IDs
- ✅ Context pack listing
- ✅ Context item vector search
- ✅ Dynamic rule extraction from context items
- ✅ Draft generation with violations
- ✅ Validation (local or HTTP)
- ✅ Draft rewriting
- ✅ Re-validation loop (max 2 passes)
- ✅ TTL expiration tracking
- ✅ Comparison between modes

## Environment Variables

Optional environment variables:
```bash
# Set API base URL
export API_BASE_URL=http://localhost:8000/api

# Or create .env file:
# API_BASE_URL=http://localhost:8000/api
```

## Troubleshooting

### Backend Not Running
If backend is not running, the agent will:
- Fall back to local validation (stub mode)
- Show errors in logs but continue
- Still demonstrate x402 payment logging

### API Connection Errors
The agent handles connection errors gracefully:
- Logs the error
- Falls back to local validation
- Continues execution

### HTTP Validator Mode
If using `--mode http-validator-only`:
- Requires backend validator endpoint
- Will fail if endpoint not available
- Use `--mode stub` for local fallback

