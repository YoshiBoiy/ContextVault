#!/bin/bash
# NeuroVault MCP Demo - Terminal-based demonstration
# Shows: MCP Server → Search Agent → X402 Payment → Module Activation

echo "🚀 NeuroVault MCP + X402 Demo"
echo "================================"
echo ""
echo "This demo shows an autonomous agent:"
echo "  1. Querying the MCP server for context"
echo "  2. Receiving search results from the marketplace"
echo "  3. Getting X402 payment manifest"
echo "  4. Executing simulated X402 transaction"
echo "  5. Activating the module in the swarm"
echo ""
echo "Press Enter to start..."
read

cd backend
export $(grep -v '^#' .env | xargs 2>/dev/null)
../backend/venv/bin/python demo_mcp_agent.py

echo ""
echo "✅ Demo complete!"
echo ""
echo "What happened:"
echo "  - The agent used MCP tools to discover context"
echo "  - X402 payment was simulated on Base Sepolia"
echo "  - Module was activated and broadcasted to the swarm"
echo "  - Check the main backend logs to see the activation event"
