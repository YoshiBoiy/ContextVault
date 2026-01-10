#!/bin/bash
# Startup script for all ContextVault services
# This starts all services in the background without opening multiple terminals

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting ContextVault services..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found in $SCRIPT_DIR"
    exit 1
fi

# Check if VOYAGE_API_KEY is set
if ! grep -q "VOYAGE_API_KEY" .env; then
    echo "⚠️  Warning: VOYAGE_API_KEY not found in .env file"
fi

# Kill any existing services on these ports
echo "🧹 Cleaning up existing processes..."
lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null || true
lsof -ti:8001 2>/dev/null | xargs kill -9 2>/dev/null || true
lsof -ti:8002 2>/dev/null | xargs kill -9 2>/dev/null || true
sleep 1

# Start Main Backend (Port 8000)
echo "📡 Starting main backend on port 8000..."
cd "$SCRIPT_DIR/backend"
python3 main.py > /tmp/contextvault_main.log 2>&1 &
MAIN_PID=$!
echo "   Main backend started (PID: $MAIN_PID)"

# Start Compliance Service (Port 8001)
sleep 2
echo "🔒 Starting compliance service on port 8001..."
cd "$SCRIPT_DIR/backend/services"
python3 compliance_context_service.py > /tmp/contextvault_compliance.log 2>&1 &
COMPLIANCE_PID=$!
echo "   Compliance service started (PID: $COMPLIANCE_PID)"

# Start Validator Service (Port 8002)
sleep 2
echo "✅ Starting validator service on port 8002..."
cd "$SCRIPT_DIR/backend/services"
python3 claim_validator_service.py > /tmp/contextvault_validator.log 2>&1 &
VALIDATOR_PID=$!
echo "   Validator service started (PID: $VALIDATOR_PID)"

# Wait a moment for services to initialize
sleep 3

# Check if services are running
echo ""
echo "🔍 Checking service status..."
for port in 8000 8001 8002; do
    if lsof -i:$port > /dev/null 2>&1; then
        echo "   ✓ Port $port is active"
    else
        echo "   ✗ Port $port is not active - check /tmp/contextvault_*.log"
    fi
done

# Check if frontend is running
if lsof -i:3000 > /dev/null 2>&1; then
    echo "   ✓ Frontend on port 3000 is already running"
else
    echo "   ℹ️  Frontend not running - start it separately with: cd frontend && npm run dev"
fi

echo ""
echo "📋 Service PIDs:"
echo "   Main Backend: $MAIN_PID"
echo "   Compliance:   $COMPLIANCE_PID"
echo "   Validator:    $VALIDATOR_PID"
echo ""
echo "📝 Logs are available at:"
echo "   /tmp/contextvault_main.log"
echo "   /tmp/contextvault_compliance.log"
echo "   /tmp/contextvault_validator.log"
echo ""
echo "🎉 Startup complete! Check logs if services aren't responding."
echo ""
echo "To stop all services, run:"
echo "  pkill -f 'python3.*main.py' && pkill -f 'python3.*compliance_context_service' && pkill -f 'python3.*claim_validator_service'"
