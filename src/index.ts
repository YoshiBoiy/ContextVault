import express, { Request, Response } from "express";
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

const API_BASE = process.env.API_BASE ?? "http://localhost:8080"; // your core REST API
const MCP_PATH = "/mcp";

const app = express();
app.use(express.json({ limit: "2mb" }));

// Create MCP server
const server = new Server(
  {
    name: "contextvault-mcp",
    version: "0.1.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

/** Small helper to call your REST API */
async function apiFetch(path: string, init?: RequestInit) {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "content-type": "application/json",
      ...(init?.headers ?? {}),
    },
  });

  const text = await res.text();
  let json: any = null;
  try {
    json = text ? JSON.parse(text) : null;
  } catch {}

  return { res, json, text };
}

// Store handler references for manual routing
let listToolsHandler: any;
let callToolHandler: any;

// Register tool handlers
listToolsHandler = async () => ({
  tools: [
    {
      name: "search_packs",
      description:
        "Search marketplace packs by meaning (vector search). Returns preview + price. Packs can be RAG artifacts or callable services.",
      inputSchema: {
        type: "object",
        properties: {
          query: {
            type: "string",
            description: "Natural language search query",
          },
          tags: {
            type: "array",
            items: { type: "string" },
            description: "Optional tag filters",
          },
          packType: {
            type: "string",
            enum: ["rag", "service", "any"],
            default: "any",
            description: "Filter by pack type: 'rag' (static content), 'service' (callable), or 'any'",
          },
          topK: {
            type: "number",
            minimum: 1,
            maximum: 20,
            default: 8,
            description: "Maximum number of results to return",
          },
        },
        required: ["query"],
      },
    },
    {
      name: "get_pack_metadata",
      description: "Fetch pack metadata (public). Includes pack type (rag/service) and capabilities.",
      inputSchema: {
        type: "object",
        properties: {
          packId: {
            type: "string",
            description: "Pack identifier",
          },
        },
        required: ["packId"],
      },
    },
    {
      name: "unlock_pack",
      description:
        "Unlock a pack (RAG or service). Triggers x402 paywall. For service packs, may trigger Bazaar chained micropayments to downstream services. Returns payment instructions, unlock receipt, or chained payment execution details.",
      inputSchema: {
        type: "object",
        properties: {
          packId: {
            type: "string",
            description: "Pack identifier to unlock",
          },
          paymentProof: {
            description: "x402 payment proof/receipt (if already paid)",
          },
          enableChaining: {
            type: "boolean",
            default: true,
            description: "Enable Bazaar chained micropayments for service packs (if supported)",
          },
        },
        required: ["packId"],
      },
    },
    {
      name: "get_pack_chunks",
      description:
        "Fetch full RAG pack content after unlock (returns payment_required if not unlocked). Only works for RAG-type packs.",
      inputSchema: {
        type: "object",
        properties: {
          packId: {
            type: "string",
            description: "Pack identifier (must be RAG type)",
          },
          topK: {
            type: "number",
            minimum: 1,
            maximum: 20,
            default: 8,
            description: "Maximum number of chunks to return",
          },
          grantId: {
            type: "string",
            description: "Optional grant/purchase token if your API uses it",
          },
        },
        required: ["packId"],
      },
    },
    {
      name: "call_pack_service",
      description:
        "Call a service pack (Pack-as-a-Service / Guard Module). Returns validator results, rewrites, or structured constraint objects. Supports Bazaar chained micropayments to downstream services. Requires pack to be unlocked first.",
      inputSchema: {
        type: "object",
        properties: {
          packId: {
            type: "string",
            description: "Pack identifier (must be service type)",
          },
          input: {
            description: "Input to the service (text to validate/rewrite, or structured input for constraints)",
          },
          serviceType: {
            type: "string",
            enum: ["validator", "rewrite", "constraint", "auto"],
            default: "auto",
            description: "Service type: 'validator' (pass/fail), 'rewrite' (safe output), 'constraint' (structured rules), or 'auto' (detect from pack)",
          },
          grantId: {
            type: "string",
            description: "Grant/purchase token from unlock_pack",
          },
          enableChaining: {
            type: "boolean",
            default: true,
            description: "Enable Bazaar chained micropayments to downstream services",
          },
        },
        required: ["packId", "input"],
      },
    },
    {
      name: "get_chain_status",
      description:
        "Get status of a Bazaar chained micropayment execution. Returns payment status for each hop in the chain.",
      inputSchema: {
        type: "object",
        properties: {
          chainId: {
            type: "string",
            description: "Chain execution identifier (returned from unlock_pack or call_pack_service)",
          },
        },
        required: ["chainId"],
      },
    },
  ],
});

server.setRequestHandler(ListToolsRequestSchema, listToolsHandler);

callToolHandler = async (request: any) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "search_packs": {
        const { query, tags, packType = "any", topK = 8 } = (args || {}) as {
          query: string;
          tags?: string[];
          packType?: "rag" | "service" | "any";
          topK?: number;
        };

        const { res, json, text } = await apiFetch("/search", {
          method: "POST",
          body: JSON.stringify({ query, tags, packType, topK }),
        });

        if (!res.ok) {
          return {
            content: [
              {
                type: "text",
                text: `search_packs failed: ${res.status} ${text}`,
              },
            ],
            isError: true,
          };
        }

        return {
          content: [{ type: "text", text: JSON.stringify(json, null, 2) }],
        };
      }

      case "get_pack_metadata": {
        const { packId } = (args || {}) as { packId: string };

        const { res, json, text } = await apiFetch(
          `/packs/${encodeURIComponent(packId)}`,
          {
            method: "GET",
          }
        );

        if (!res.ok) {
          return {
            content: [
              {
                type: "text",
                text: `get_pack_metadata failed: ${res.status} ${text}`,
              },
            ],
            isError: true,
          };
        }

        return {
          content: [{ type: "text", text: JSON.stringify(json, null, 2) }],
        };
      }

      case "unlock_pack": {
        const { packId, paymentProof, enableChaining = true } = (args ||
          {}) as {
          packId: string;
          paymentProof?: any;
          enableChaining?: boolean;
        };

        const { res, json, text } = await apiFetch(
          `/packs/${encodeURIComponent(packId)}/unlock`,
          {
            method: "POST",
            body: JSON.stringify({ paymentProof, enableChaining }),
          }
        );

        // If your API uses HTTP 402, surface it as a structured MCP result.
        if (res.status === 402) {
          // Your API should return something like:
          // { price, currency, payTo, quoteId, instructions, retryWith: { headerName, ... } }
          // For service packs, may include chainInfo: { downstreamServices: [...] }
          const paymentRequired = json ?? {
            message: text ?? "Payment required",
          };
          return {
            content: [
              {
                type: "text",
                text: JSON.stringify(
                  {
                    status: "payment_required",
                    paymentRequired,
                  },
                  null,
                  2
                ),
              },
            ],
          };
        }

        if (!res.ok) {
          return {
            content: [
              {
                type: "text",
                text: `unlock_pack failed: ${res.status} ${text}`,
              },
            ],
            isError: true,
          };
        }

        // For service packs, unlock may trigger chained micropayments
        // Response may include: { grantId, chainId, chainStatus, packType, ... }
        return {
          content: [
            {
              type: "text",
              text: JSON.stringify({ status: "unlocked", ...json }, null, 2),
            },
          ],
        };
      }

      case "get_pack_chunks": {
        const { packId, topK = 8, grantId } = (args || {}) as {
          packId: string;
          topK?: number;
          grantId?: string;
        };

        const { res, json, text } = await apiFetch(
          `/packs/${encodeURIComponent(packId)}/chunks`,
          {
            method: "POST",
            body: JSON.stringify({ topK, grantId }),
          }
        );

        if (res.status === 402) {
          return {
            content: [
              {
                type: "text",
                text: JSON.stringify(
                  {
                    status: "payment_required",
                    paymentRequired:
                      json ?? { message: text ?? "Payment required" },
                  },
                  null,
                  2
                ),
              },
            ],
          };
        }

        if (!res.ok) {
          return {
            content: [
              {
                type: "text",
                text: `get_pack_chunks failed: ${res.status} ${text}`,
              },
            ],
            isError: true,
          };
        }

        return {
          content: [{ type: "text", text: JSON.stringify(json, null, 2) }],
        };
      }

      case "call_pack_service": {
        const {
          packId,
          input,
          serviceType = "auto",
          grantId,
          enableChaining = true,
        } = (args || {}) as {
          packId: string;
          input: any;
          serviceType?: "validator" | "rewrite" | "constraint" | "auto";
          grantId?: string;
          enableChaining?: boolean;
        };

        const { res, json, text } = await apiFetch(
          `/packs/${encodeURIComponent(packId)}/call`,
          {
            method: "POST",
            body: JSON.stringify({
              input,
              serviceType,
              grantId,
              enableChaining,
            }),
          }
        );

        if (res.status === 402) {
          return {
            content: [
              {
                type: "text",
                text: JSON.stringify(
                  {
                    status: "payment_required",
                    paymentRequired:
                      json ?? { message: text ?? "Payment required" },
                  },
                  null,
                  2
                ),
              },
            ],
          };
        }

        if (!res.ok) {
          return {
            content: [
              {
                type: "text",
                text: `call_pack_service failed: ${res.status} ${text}`,
              },
            ],
            isError: true,
          };
        }

        // Response format depends on serviceType:
        // - validator: { passed: boolean, reasons: string[], ... }
        // - rewrite: { original: string, rewritten: string, changes: [...] }
        // - constraint: { constraints: object, enforced: boolean, ... }
        // May include chainId if chaining was triggered
        return {
          content: [{ type: "text", text: JSON.stringify(json, null, 2) }],
        };
      }

      case "get_chain_status": {
        const { chainId } = (args || {}) as { chainId: string };

        const { res, json, text } = await apiFetch(
          `/chains/${encodeURIComponent(chainId)}`,
          {
            method: "GET",
          }
        );

        if (!res.ok) {
          return {
            content: [
              {
                type: "text",
                text: `get_chain_status failed: ${res.status} ${text}`,
              },
            ],
            isError: true,
          };
        }

        // Returns chain execution status:
        // { chainId, status: "pending"|"executing"|"completed"|"failed",
        //   hops: [{ serviceId, status, paymentStatus, result, ... }], ... }
        return {
          content: [{ type: "text", text: JSON.stringify(json, null, 2) }],
        };
      }

      default:
        throw new Error(`Unknown tool: ${name}`);
    }
  } catch (error: any) {
    return {
      content: [
        {
          type: "text",
          text: `Error calling ${name}: ${error.message}`,
        },
      ],
      isError: true,
    };
  }
};

server.setRequestHandler(CallToolRequestSchema, callToolHandler);

// Streamable HTTP transport handler
// MCP Streamable HTTP uses a single endpoint with GET (SSE) and POST (JSON-RPC)

// GET: optional SSE stream for server-to-client messages/notifications
app.get(MCP_PATH, (req: Request, res: Response) => {
  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");

  // Send initial connection message
  res.write(": connected\n\n");
  res.flushHeaders();

  // Keep connection alive with periodic heartbeat
  const keepAlive = setInterval(() => {
    res.write(": keepalive\n\n");
  }, 30000);

  req.on("close", () => {
    clearInterval(keepAlive);
    res.end();
  });
});

// POST: client-to-server JSON-RPC messages
app.post(MCP_PATH, async (req: Request, res: Response) => {
  try {
    const message = req.body;

    if (!message || typeof message !== "object" || message.jsonrpc !== "2.0") {
      return res.status(400).json({
        jsonrpc: "2.0",
        id: message?.id ?? null,
        error: {
          code: -32700,
          message: "Parse error: Invalid JSON-RPC message",
        },
      });
    }

    res.setHeader("Content-Type", "application/json");
    res.setHeader("Access-Control-Allow-Origin", "*");

    const method = message.method;
    const params = message.params ?? {};
    const id = message.id;

    try {
      let result: any;

      if (method === "tools/list") {
        // Call the ListToolsRequestSchema handler directly
        result = await listToolsHandler();
      } else if (method === "tools/call") {
        // Call the CallToolRequestSchema handler
        result = await callToolHandler({
          params: {
            name: params.name,
            arguments: params.arguments ?? {},
          },
        });
      } else if (method === "initialize") {
        // Handle initialize request
        result = {
          protocolVersion: "2024-11-05",
          capabilities: {
            tools: {},
          },
          serverInfo: {
            name: "contextvault-mcp",
            version: "0.1.0",
          },
        };
      } else {
        throw new Error(`Unknown method: ${method}`);
      }

      res.json({
        jsonrpc: "2.0",
        id,
        result,
      });
    } catch (handlerError: any) {
      res.json({
        jsonrpc: "2.0",
        id,
        error: {
          code: -32601,
          message: handlerError.message || "Method not found",
        },
      });
    }
  } catch (error: any) {
    res.status(500).json({
      jsonrpc: "2.0",
      id: req.body?.id ?? null,
      error: {
        code: -32603,
        message: error.message || "Internal error",
      },
    });
  }
});

// CORS preflight handler
app.options(MCP_PATH, (req: Request, res: Response) => {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "POST, GET, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  res.status(200).end();
});

const port = Number(process.env.PORT ?? 3333);
const host = process.env.HOST ?? "localhost";

app.listen(port, host, () => {
  console.log(`MCP server listening on http://${host}:${port}${MCP_PATH}`);
  console.log(`API_BASE: ${API_BASE}`);
  console.log("\nExposed tools (Bazaar-native):");
  console.log("  - search_packs: Search packs (RAG or service) by meaning");
  console.log("  - get_pack_metadata: Fetch pack metadata + type");
  console.log("  - unlock_pack: Unlock pack (handles 402 + chained micropayments)");
  console.log("  - get_pack_chunks: Get RAG pack content (requires unlock)");
  console.log("  - call_pack_service: Call service packs (validators, rewrites, constraints)");
  console.log("  - get_chain_status: Track Bazaar chained micropayment execution");
});
