#!/bin/bash
# Quick test script for hackathon demo

echo "===== Testing Hackathon Demo Endpoints ====="
echo ""

# Test 1: Search for memory packs
echo "1. Testing memory pack search..."
SEARCH_RESULT=$(curl -s http://localhost:8000/api/demo/search \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"query":"fintech compliance","limit":3}')

echo "Search result:"
echo "$SEARCH_RESULT" | ../.venv/bin/python -m json.tool
echo ""

# Extract memory_id from first result
MEMORY_ID=$(echo "$SEARCH_RESULT" | ../.venv/bin/python -c "import sys, json; data=json.load(sys.stdin); print(data['results'][0]['memory_id'] if data.get('results') else 'none')")

if [ "$MEMORY_ID" = "none" ]; then
  echo "❌ No search results found! Check vector search fallback."
  exit 1
fi

echo "✓ Found memory: $MEMORY_ID"
echo ""

# Test 2: Generate baseline answer
echo "2. Testing baseline answer generation..."
BASELINE=$(curl -s http://localhost:8000/api/demo/generate \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"question":"How can AI agents help in fintech?"}')

echo "$BASELINE" | ../.venv/bin/python -m json.tool | head -20
echo ""

# Test 3: Unlock memory pack
echo "3. Testing memory pack unlock..."
UNLOCK=$(curl -s http://localhost:8000/api/demo/unlock \
  -X POST \
  -H "Content-Type: application/json" \
  -d "{\"memory_id\":\"$MEMORY_ID\",\"payer\":\"demo-user\"}")

echo "$UNLOCK" | ../.venv/bin/python -m json.tool
GRANT_ID=$(echo "$UNLOCK" | ../.venv/bin/python -c "import sys, json; data=json.load(sys.stdin); print(data.get('grant_id', 'none'))")
echo ""

if [ "$GRANT_ID" = "none" ]; then
  echo "❌ Failed to unlock memory pack!"
  exit 1
fi

echo "✓ Unlocked with grant: $GRANT_ID"
echo ""

# Test 4: Generate improved answer
echo "4. Testing improved answer with memory..."
IMPROVED=$(curl -s http://localhost:8000/api/demo/generate \
  -X POST \
  -H "Content-Type: application/json" \
  -d "{\"question\":\"How can AI agents help in fintech?\",\"memory_grant_id\":\"$GRANT_ID\"}")

echo "$IMPROVED" | ../.venv/bin/python -m json.tool | head -30
echo ""

# Test 5: Check grant status
echo "5. Testing grant status..."
STATUS=$(curl -s "http://localhost:8000/api/demo/grant-status?grant_id=$GRANT_ID")
echo "$STATUS" | ../.venv/bin/python -m json.tool
echo ""

echo "===== All Tests Complete! ====="
echo ""
echo "Next steps:"
echo "1. Start frontend: cd frontend && npm run dev"
echo "2. Open: http://localhost:3000/hackathon"
echo "3. Try the full demo flow!"
