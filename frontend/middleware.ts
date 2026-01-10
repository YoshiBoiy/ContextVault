// middleware.ts
import { paymentProxy } from "@x402/next";
import { x402ResourceServer, HTTPFacilitatorClient } from "@x402/core/server";
import { registerExactEvmScheme } from "@x402/evm/exact/server";

// Get payment recipient address from environment variable
const payTo = process.env.NEXT_PUBLIC_X402_PAY_TO || "0x0000000000000000000000000000000000000000";

// Initialize x402 facilitator client
const facilitatorClient = new HTTPFacilitatorClient({
  url: process.env.NEXT_PUBLIC_X402_FACILITATOR_URL || "https://x402.org/facilitator",
});

// Create x402 resource server
const server = new x402ResourceServer(facilitatorClient);

// Register exact EVM payment scheme
registerExactEvmScheme(server);

// Export middleware with payment proxy configuration
export const middleware = paymentProxy(
  {
    "/api/protected": {
      accepts: [
        {
          scheme: "exact",
          price: "$0.01",
          network: "eip155:84532", // Base Sepolia
          payTo,
        },
      ],
      description: "Access to protected ContextVault module APIs",
      mimeType: "application/json",
    },
  },
  server,
);

// Configure which paths the middleware should intercept
export const config = {
  matcher: ["/api/protected/:path*"],
};

