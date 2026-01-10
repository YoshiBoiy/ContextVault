# ContextVault MCP Façade (Bazaar-Native)

MCP (Model Context Protocol) façade server for the ContextVault marketplace API. This server exposes MCP tools that forward requests to your existing REST API and handles x402 payment flows with **Bazaar chained micropayments** support.

## Features

- **Streamable HTTP Transport**: Single endpoint (`/mcp`) supporting both GET (SSE) and POST (JSON-RPC)
- **Six MCP Tools** (Bazaar-native):
  - `search_packs`: Semantic search for packs (RAG or service type)
  - `get_pack_metadata`: Fetch pack metadata including type and capabilities
  - `unlock_pack`: Unlock a pack with 402 paywall + **Bazaar chained micropayments**
  - `get_pack_chunks`: Get RAG pack content after unlocking
  - `call_pack_service`: Call service packs (**Pack-as-a-Service** / Guard Modules)
  - `get_chain_status`: Track chained micropayment execution
- **Pack-as-a-Service / Guard Modules**: Packs can return validators, rewrites, or structured constraints (not just RAG chunks)
- **Bazaar Chained Micropayments**: Unlock a pack triggers automatic payment chains to downstream services
- **402 Payment Required Handling**: Structured responses for payment flows
- **TypeScript**: Fully typed with the official MCP SDK

## Installation

```bash
cd mcp
npm install
```

## Configuration

Create a `.env` file (or use environment variables):

```bash
# Core REST API base URL
API_BASE=http://localhost:8080

# MCP server port
PORT=3333

# MCP server host (use localhost for security)
HOST=localhost
```

## Development

```bash
# Run in development mode with hot reload
npm run dev

# Build TypeScript
npm run build

# Run production build
npm start
```

## API Endpoints

The server exposes a single MCP endpoint at `/mcp`:

- **GET `/mcp`**: Server-Sent Events (SSE) stream for server notifications
- **POST `/mcp`**: JSON-RPC messages from MCP clients

## MCP Tools

### `search_packs`

Search marketplace packs by meaning (vector search). Returns preview + price. Supports filtering by pack type (RAG or service).

**Parameters:**
- `query` (string, required): Natural language search query
- `tags` (string[], optional): Optional tag filters
- `packType` (string, optional, default: "any"): Filter by pack type - `"rag"` (static content), `"service"` (callable), or `"any"`
- `topK` (number, optional, default: 8): Maximum number of results (1-20)

**Maps to:** `POST /search`

**Response:**
```json
{
  "packs": [
    {
      "packId": "compliance-v1",
      "title": "Compliance Pack",
      "type": "service",
      "price": 0.02,
      "preview": "...",
      "capabilities": ["validator", "rewrite"]
    }
  ]
}
```

### `get_pack_metadata`

Fetch pack metadata (public). Includes pack type and capabilities.

**Parameters:**
- `packId` (string, required): Pack identifier

**Maps to:** `GET /packs/:id`

**Response:**
```json
{
  "packId": "compliance-v1",
  "title": "Compliance Pack",
  "type": "service",
  "description": "...",
  "price": 0.02,
  "capabilities": ["validator", "rewrite"],
  "tags": ["compliance", "validation"]
}
```

### `unlock_pack`

Unlock a pack (RAG or service). Triggers x402 paywall. For service packs, may trigger **Bazaar chained micropayments** to downstream services.

**Parameters:**
- `packId` (string, required): Pack identifier to unlock
- `paymentProof` (any, optional): x402 payment proof/receipt (if already paid)
- `enableChaining` (boolean, optional, default: true): Enable Bazaar chained micropayments for service packs

**Maps to:** `POST /packs/:id/unlock`

**Response:**
- If 402: Returns `{ status: "payment_required", paymentRequired: {...} }`
- If successful: Returns `{ status: "unlocked", grantId: "...", chainId: "...", packType: "service|rag", ... }`

**Bazaar Chaining Example:**
When unlocking a service pack like "Compliance Pack", it may automatically trigger payments to:
- "Claim Validator" service ($0.005)
- "Freshness Check" service ($0.003)

Each hop is a Bazaar-listed service and gets paid automatically, returning a `chainId` to track execution.

### `get_pack_chunks`

Fetch full RAG pack content after unlock (returns payment_required if not unlocked). **Only works for RAG-type packs.**

**Parameters:**
- `packId` (string, required): Pack identifier (must be RAG type)
- `topK` (number, optional, default: 8): Maximum number of chunks (1-20)
- `grantId` (string, optional): Grant/purchase token from `unlock_pack`

**Maps to:** `POST /packs/:id/chunks`

**Response:**
- If 402: Returns `{ status: "payment_required", paymentRequired: {...} }`
- If successful: Returns `{ chunks: [{ text: "...", metadata: {...} }] }`

### `call_pack_service` ⭐ **Pack-as-a-Service / Guard Modules**

Call a service pack (Pack-as-a-Service / Guard Module). Returns validator results, rewrites, or structured constraint objects. Supports **Bazaar chained micropayments** to downstream services. Requires pack to be unlocked first.

**Parameters:**
- `packId` (string, required): Pack identifier (must be service type)
- `input` (any, required): Input to the service - text to validate/rewrite, or structured input for constraints
- `serviceType` (string, optional, default: "auto"): Service type - `"validator"` (pass/fail), `"rewrite"` (safe output), `"constraint"` (structured rules), or `"auto"` (detect from pack)
- `grantId` (string, optional): Grant/purchase token from `unlock_pack`
- `enableChaining` (boolean, optional, default: true): Enable Bazaar chained micropayments to downstream services

**Maps to:** `POST /packs/:id/call`

**Response Examples:**

**Validator:**
```json
{
  "passed": true,
  "reasons": ["No PII detected", "Compliance rules satisfied"],
  "chainId": "chain-abc123"
}
```

**Rewrite:**
```json
{
  "original": "User email: john@example.com",
  "rewritten": "User email: [REDACTED]",
  "changes": [{"type": "pii_redaction", "field": "email"}],
  "chainId": "chain-abc123"
}
```

**Constraint:**
```json
{
  "constraints": {
    "maxLength": 1000,
    "forbiddenTerms": ["password", "secret"]
  },
  "enforced": true,
  "violations": []
}
```

### `get_chain_status`

Get status of a **Bazaar chained micropayment** execution. Returns payment status for each hop in the chain.

**Parameters:**
- `chainId` (string, required): Chain execution identifier (returned from `unlock_pack` or `call_pack_service`)

**Maps to:** `GET /chains/:chainId`

**Response:**
```json
{
  "chainId": "chain-abc123",
  "status": "completed",
  "totalCost": 0.028,
  "hops": [
    {
      "serviceId": "compliance-v1",
      "status": "completed",
      "paymentStatus": "paid",
      "amount": 0.02,
      "result": {...}
    },
    {
      "serviceId": "claim-validator",
      "status": "completed",
      "paymentStatus": "paid",
      "amount": 0.005,
      "result": {...}
    },
    {
      "serviceId": "freshness-check",
      "status": "completed",
      "paymentStatus": "paid",
      "amount": 0.003,
      "result": {...}
    }
  ]
}
```

## REST API Contract

Your backend REST API should implement:

- `POST /search` - Search packs (supports `packType` filter: "rag" | "service" | "any")
- `GET /packs/:id` - Get pack metadata (includes `type` and `capabilities`)
- `POST /packs/:id/unlock` - Unlock a pack (returns 402 if payment required, supports `enableChaining`)
- `POST /packs/:id/chunks` - Get RAG pack chunks (returns 402 if not unlocked)
- `POST /packs/:id/call` - Call service pack (returns 402 if not unlocked, supports chaining)
- `GET /chains/:chainId` - Get chained micropayment execution status

### 402 Payment Required Response Format

When your API returns a 402 status, it should include a JSON body with payment details:

```json
{
  "price": 0.02,
  "currency": "USD",
  "payTo": "address...",
  "quoteId": "quote-123",
  "instructions": "Payment instructions...",
  "retryWith": {
    "headerName": "X-Payment-Proof",
    "...": "..."
  },
  "chainInfo": {
    "downstreamServices": [
      { "serviceId": "claim-validator", "price": 0.005 },
      { "serviceId": "freshness-check", "price": 0.003 }
    ],
    "totalChainCost": 0.028
  }
}
```

The MCP server will surface this as:

```json
{
  "status": "payment_required",
  "paymentRequired": { ... }
}
```

### Pack Types

**RAG Packs** (`type: "rag"`):
- Static content chunks with embeddings
- Retrieved via vector search
- Unlock once → access chunks
- Example: "Legal Documents Pack", "Code Documentation Pack"

**Service Packs** (`type: "service"`):
- Callable services (validators, rewrites, constraints)
- Runtime enforcement, not just retrieval
- Unlock → call with input → get result
- May trigger chained micropayments to downstream services
- Example: "Compliance Pack" (validator + rewrite), "Style Guide Pack" (constraints)

### Bazaar Chained Micropayments Flow

**Example: Unlock "Compliance Pack" → Automatic Chain**

1. User calls `unlock_pack` with `packId: "compliance-v1"`, `enableChaining: true`
2. API returns 402 with pricing: $0.02 for pack + chain info
3. User pays and retries with `paymentProof`
4. Pack unlocks and **automatically triggers chain**:
   - Calls "Claim Validator" service ($0.005) ✅ paid
   - Calls "Freshness Check" service ($0.003) ✅ paid
5. Returns `{ grantId, chainId, status: "unlocked" }`
6. User can call `get_chain_status` to see execution details

**Key Insight**: This is **economic composition of agent tools**, not just "pay for context". Services compose and pay each other automatically via Bazaar.

### Pack-as-a-Service / Guard Modules: Beyond RAG

This API extends beyond simple RAG (retrieval-augmented generation) by supporting **runtime enforcement** through service packs:

**Traditional RAG Flow:**
1. Upload content → chunk → embed → index
2. Query → retrieve chunks → return text

**Pack-as-a-Service Flow:**
1. Upload service logic → index metadata
2. Call with input → **execute service** → return structured result (not just text)
3. Service may trigger **chained micropayments** to downstream services

**Service Types:**

- **Validator**: Pass/fail + reasons (e.g., "Compliance Checker")
- **Rewrite**: Safe corrected output (e.g., "PII Redactor", "Tone Adjuster")
- **Constraint**: Structured rules enforced server-side (e.g., "Style Guide Enforcer")

**Example Use Case: "Compliance Pack" as Guard Module**

```javascript
// Agent wants to post a claim
const input = "We guarantee 100% accuracy on all our services."

// Call compliance validator (unlocked pack)
const result = call_pack_service({
  packId: "compliance-v1",
  input: input,
  serviceType: "validator"
})

// Result: { passed: false, reasons: ["Absolute guarantees are not allowed"] }

// Agent calls rewrite service (same pack, different capability)
const rewrite = call_pack_service({
  packId: "compliance-v1",
  input: input,
  serviceType: "rewrite"
})

// Result: { 
//   original: "We guarantee 100% accuracy...",
//   rewritten: "We strive for high accuracy in our services.",
//   changes: [{ type: "compliance_rewrite", reason: "absolute_guarantee" }]
// }
```

This makes your API **runtime enforcement**, not just retrieval. Pack metadata declares capabilities, but execution happens server-side with economic composition via Bazaar chaining.

## Testing

1. Start the MCP server:
   ```bash
   npm run dev
   ```

2. Verify the server starts:
   ```
   MCP server listening on http://localhost:3333/mcp
   API_BASE: http://localhost:8080
   ```

3. Test tool discovery:
   - Connect an MCP client to `http://localhost:3333/mcp`
   - The client should discover all 6 tools automatically

4. Test each tool:
   - Call `search_packs` with a query (try `packType: "service"` filter)
   - Call `get_pack_metadata` with a packId
   - Call `unlock_pack` with `enableChaining: true` to trigger 402 + chain flow
   - Call `get_chain_status` with the returned `chainId`
   - Call `call_pack_service` with a service pack (validator/rewrite/constraint)
   - Call `get_pack_chunks` for RAG packs (should return 402 before unlock, chunks after)

5. **Demo: Chained Micropayments Flow**
   ```javascript
   // 1. Search for service packs
   search_packs({ query: "compliance validator", packType: "service" })
   
   // 2. Unlock with chaining enabled
   unlock_pack({ 
     packId: "compliance-v1", 
     enableChaining: true 
   })
   // Returns: { grantId, chainId, packType: "service" }
   
   // 3. Track chain execution
   get_chain_status({ chainId: "chain-abc123" })
   
   // 4. Call the service
   call_pack_service({
     packId: "compliance-v1",
     input: "User email: john@example.com",
     serviceType: "rewrite",
     grantId: "grant-xyz"
   })
   // Returns: { rewritten: "User email: [REDACTED]", chainId: "..." }
   ```

## Security Considerations

- The server binds to `localhost` by default for security
- CORS is enabled for development (consider restricting in production)
- Validate `Origin` header in production to prevent DNS rebinding attacks
- Implement proper authentication for production deployments

## MCP Client Configuration

To connect an MCP client (e.g., Cursor, Claude Desktop), configure:

```json
{
  "mcpServers": {
    "contextvault": {
      "url": "http://localhost:3333/mcp"
    }
  }
}
```

## License

MIT
