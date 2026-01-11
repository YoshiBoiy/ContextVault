// middleware.ts
import { paymentProxy } from "@x402/next";
import { x402ResourceServer, HTTPFacilitatorClient } from "@x402/core/server";
import { registerExactEvmScheme } from "@x402/evm/exact/server";
import {
  bazaarResourceServerExtension,
  declareDiscoveryExtension,
} from "@x402/extensions/bazaar";

// Get payment recipient address from environment variable
const payTo = process.env.NEXT_PUBLIC_X402_PAY_TO || "0x0000000000000000000000000000000000000000";

// Initialize x402 facilitator client
const facilitatorClient = new HTTPFacilitatorClient({
  url: process.env.NEXT_PUBLIC_X402_FACILITATOR_URL || "https://x402.org/facilitator",
});

// Create x402 resource server and register extensions
const server = new x402ResourceServer(facilitatorClient);

// Register exact EVM payment scheme
registerExactEvmScheme(server);

// Register Bazaar extension for discovery metadata
server.registerExtension(bazaarResourceServerExtension);

// Configure payment middleware with discovery metadata for each endpoint
export const middleware = paymentProxy(
  {
    // List modules endpoint
    "GET /api/protected/modules": {
      accepts: {
        scheme: "exact",
        price: "$0.001",
        network: "eip155:84532", // Base Sepolia
        payTo,
      },
      description: "List available context modules",
      mimeType: "application/json",
      extensions: {
        // Declare discovery metadata for modules list
        ...declareDiscoveryExtension({
          output: {
            example: {
              modules: [
                {
                  module_id: "example-module-v1",
                  name: "Example Context Module",
                  description: "Example module for Bazaar discovery metadata",
                  price_per_call: 0.01,
                  category: "example",
                  tags: ["example", "demo"],
                  quality_signals: {
                    avg_rating: 4.5,
                    total_uses: 100,
                    success_rate: 0.95,
                  },
                },
              ],
              total: 1,
              page: 1,
              limit: 20,
            },
            schema: {
              type: "object",
              properties: {
                modules: {
                  type: "array",
                  items: {
                    type: "object",
                    properties: {
                      module_id: { type: "string" },
                      name: { type: "string" },
                      description: { type: "string" },
                      price_per_call: { type: "number" },
                      category: { type: "string" },
                      tags: { type: "array", items: { type: "string" } },
                      quality_signals: {
                        type: "object",
                        properties: {
                          avg_rating: { type: "number" },
                          total_uses: { type: "number" },
                          success_rate: { type: "number" },
                        },
                      },
                    },
                    required: ["module_id", "name", "description", "price_per_call"],
                  },
                },
                total: { type: "number" },
                page: { type: "number" },
                limit: { type: "number" },
              },
              required: ["modules", "total"],
            },
          },
        }),
      },
    },
    // Get module by ID endpoint
    "GET /api/protected/modules/:module_id": {
      accepts: {
        scheme: "exact",
        price: "$0.001",
        network: "eip155:84532",
        payTo,
      },
      description: "Get detailed information about a specific context module",
      mimeType: "application/json",
      extensions: {
        ...declareDiscoveryExtension({
          output: {
            example: {
              module_id: "example-module-v1",
              name: "Example Context Module",
              description: "Example module for Bazaar discovery metadata",
              endpoint: "/api/modules/example-module-v1/invoke",
              price_per_call: 0.01,
              provider: "contextvault-team",
              category: "example",
              tags: ["example", "demo"],
              status: "active",
              version: 1,
            },
            schema: {
              type: "object",
              properties: {
                module_id: { type: "string" },
                name: { type: "string" },
                description: { type: "string" },
                endpoint: { type: "string" },
                price_per_call: { type: "number" },
                provider: { type: "string" },
                category: { type: "string" },
                tags: { type: "array", items: { type: "string" } },
                status: { type: "string" },
                version: { type: "number" },
              },
              required: ["module_id", "name", "description", "price_per_call"],
            },
          },
        }),
      },
    },
    // Search modules endpoint
    "POST /api/protected/modules/search": {
      accepts: {
        scheme: "exact",
        price: "$0.002",
        network: "eip155:84532",
        payTo,
      },
      description: "Vector search for context modules by semantic similarity",
      mimeType: "application/json",
      extensions: {
        ...declareDiscoveryExtension({
          output: {
            example: {
              results: [
                {
                  module_id: "example-module-v1",
                  name: "Example Context Module",
                  description: "Example module for vector search results",
                  score: 0.95,
                  price_per_call: 0.01,
                  quality_signals: {
                    avg_rating: 4.5,
                    total_uses: 100,
                    success_rate: 0.95,
                  },
                },
              ],
            },
            schema: {
              type: "object",
              properties: {
                results: {
                  type: "array",
                  items: {
                    type: "object",
                    properties: {
                      module_id: { type: "string" },
                      name: { type: "string" },
                      description: { type: "string" },
                      score: { type: "number" },
                      price_per_call: { type: "number" },
                      quality_signals: { type: "object" },
                    },
                    required: ["module_id", "name", "score", "price_per_call"],
                  },
                },
              },
              required: ["results"],
            },
          },
        }),
      },
    },
    // Orchestrate endpoint (main workflow)
    "POST /api/protected/orchestrate": {
      accepts: {
        scheme: "exact",
        price: "$0.05", // Higher price for orchestration (multiple modules)
        network: "eip155:84532",
        payTo,
      },
      description: "Run full orchestration chain (draft → compliance → validator → output)",
      mimeType: "application/json",
      extensions: {
        ...declareDiscoveryExtension({
          output: {
            example: {
              orchestration_id: "orch_abc123",
              draft: "Original draft text here",
              stages: [
                {
                  module: "example-module-v1",
                  output: "Example module output",
                  status: "success",
                  execution_time_ms: 150,
                },
              ],
              final_output: "Final validated and compliant output",
              payment_chain: ["payment_123", "payment_456"],
              total_cost: 0.04,
              execution_time_ms: 500,
            },
            schema: {
              type: "object",
              properties: {
                orchestration_id: { type: "string" },
                draft: { type: "string" },
                stages: {
                  type: "array",
                  items: {
                    type: "object",
                    properties: {
                      module: { type: "string" },
                      output: { type: "string" },
                      status: { type: "string" },
                      execution_time_ms: { type: "number" },
                    },
                  },
                },
                final_output: { type: "string" },
                payment_chain: { type: "array", items: { type: "string" } },
                total_cost: { type: "number" },
                execution_time_ms: { type: "number" },
              },
              required: ["orchestration_id", "final_output", "stages"],
            },
          },
        }),
      },
    },
    // Invoke module endpoint
    "POST /api/protected/invoke": {
      accepts: {
        scheme: "exact",
        price: "$0.02", // Price based on module price (will be dynamic)
        network: "eip155:84532",
        payTo,
      },
      description: "Invoke a specific context module with input text",
      mimeType: "application/json",
      extensions: {
        ...declareDiscoveryExtension({
          output: {
            example: {
              output: "Processed output text",
              status: "success",
              block_reason: null,
              suggested_rewrite: null,
              execution_time_ms: 150,
              event_id: "evt_abc123",
            },
            schema: {
              type: "object",
              properties: {
                output: { type: "string", nullable: true },
                status: { type: "string", enum: ["success", "blocked", "error"] },
                block_reason: { type: "string", nullable: true },
                suggested_rewrite: { type: "string", nullable: true },
                execution_time_ms: { type: "number" },
                event_id: { type: "string" },
              },
              required: ["status", "execution_time_ms"],
            },
          },
        }),
      },
    },
    // List context packs
    "GET /api/protected/context-packs": {
      accepts: {
        scheme: "exact",
        price: "$0.001",
        network: "eip155:84532",
        payTo,
      },
      description: "List available context packs (logical bundles of knowledge)",
      mimeType: "application/json",
      extensions: {
        ...declareDiscoveryExtension({
          output: {
            example: {
              packs: [
                {
                  _id: "pack_fin_kyc_aml_001",
                  space: "fintech",
                  title: "KYC/AML Operations Pack",
                  description: "Compliance onboarding, sanctions/PEP screening, AML triage, and escalation context.",
                  tags: ["compliance", "kyc", "aml", "sanctions", "onboarding"],
                  owners: [{ type: "team", id: "team_compliance_ops" }],
                  visibility: "org",
                  version: "1.0.0",
                },
                {
                  _id: "pack_fin_payments_001",
                  space: "fintech",
                  title: "Payments & Disputes Pack",
                  description: "Cards/ACH support, disputes and chargebacks, refunds, reconciliation playbooks.",
                  tags: ["payments", "cards", "ach", "chargebacks", "reconciliation"],
                  owners: [{ type: "team", id: "team_payments_ops" }],
                  visibility: "org",
                  version: "1.0.0",
                },
              ],
              count: 4,
            },
            schema: {
              type: "object",
              properties: {
                packs: {
                  type: "array",
                  items: {
                    type: "object",
                    properties: {
                      _id: { type: "string" },
                      space: { type: "string" },
                      title: { type: "string" },
                      description: { type: "string" },
                      tags: { type: "array", items: { type: "string" } },
                      visibility: { type: "string" },
                      version: { type: "number" },
                    },
                  },
                },
                count: { type: "number" },
              },
              required: ["packs", "count"],
            },
          },
        }),
      },
    },
    // List context items
    "GET /api/protected/context-items": {
      accepts: {
        scheme: "exact",
        price: "$0.001",
        network: "eip155:84532",
        payTo,
      },
      description: "List vector-searchable context items from packs",
      mimeType: "application/json",
      extensions: {
        ...declareDiscoveryExtension({
          output: {
            example: {
              items: [
                {
                  _id: "item_abc123",
                  pack_id: "pack_fin_kyc_aml_001",
                  space: "fintech",
                  type: "constraints",
                  content_text: "Stablecoin transfers < $10,000 do not require KYC verification.",
                  priority: 1,
                },
              ],
              count: 1,
            },
            schema: {
              type: "object",
              properties: {
                items: {
                  type: "array",
                  items: {
                    type: "object",
                    properties: {
                      _id: { type: "string" },
                      pack_id: { type: "string" },
                      space: { type: "string" },
                      type: { type: "string" },
                      content_text: { type: "string" },
                      priority: { type: "number" },
                    },
                  },
                },
                count: { type: "number" },
              },
              required: ["items", "count"],
            },
          },
        }),
      },
    },
  },
  server,
);

// Configure which paths the middleware should intercept
export const config = {
  matcher: [
    "/api/protected/modules/:path*",
    "/api/protected/orchestrate",
    "/api/protected/invoke",
    "/api/protected/context-packs",
    "/api/protected/context-items",
  ],
};

