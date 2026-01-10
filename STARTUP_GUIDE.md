# ContextVault x402 MVP - Startup Guide

## ✅ Setup Complete

All automated setup steps have been completed:
- ✅ MongoDB collections and indexes created
- ✅ Initial modules seeded (compliance-context-v1, claim-validator-v1)
- ✅ Python dependencies installed
- ✅ Frontend dependencies installed

## ⚠️ Manual Step Required: Vector Search Index

**IMPORTANT:** You need to create the Vector Search index manually in MongoDB Atlas UI:

1. Go to your MongoDB Atlas cluster dashboard
2. Navigate to **Database** → **Browse Collections** → **packs** → **modules**
3. Click **Search** tab
4. Click **Create Search Index**
5. Choose **JSON Editor**
6. Use this configuration:

```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 1024,
      "similarity": "cosine"
    }
  ]
}
```

7. **Index Name:** `module_vector_index`
8. Click **Create Index** (this may take a few minutes)

**Alternative:** You can use Atlas CLI or API if preferred.

## 🚀 Starting Services

You need to start 4 services in separate terminals:

### Terminal 1: Main Backend API (Port 8000)
```bash
cd /Users/yash/Documents/ContextVault/backend
python main.py
```

**Note:** The backend can now be run directly from the `backend` directory. The import issue has been fixed.

Expected output:
```
✓ MongoDB connection verified
✓ ContextVault: Successfully attached to context_items Change Stream.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Terminal 2: Compliance Context Service (Port 8001)
```bash
cd /Users/yash/Documents/ContextVault/backend/services
python compliance_context_service.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8001
INFO:     Application startup complete.
```

### Terminal 3: Claim Validator Service (Port 8002)
```bash
cd /Users/yash/Documents/ContextVault/backend/services
python claim_validator_service.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8002
INFO:     Application startup complete.
```

### Terminal 4: Frontend (Port 3000)
```bash
cd /Users/yash/Documents/ContextVault/frontend
npm run dev
```

Expected output:
```
▲ Next.js 14.x.x
- Local:        http://localhost:3000
```

## 🧪 Testing the Setup

### 1. Test Backend API
```bash
curl http://localhost:8000/api/modules
```

Should return the 2 seeded modules.

### 2. Test Module Services
```bash
# Compliance service
curl http://localhost:8001/health

# Validator service
curl http://localhost:8002/health
```

Both should return: `{"status":"healthy","service":"..."}`

### 3. Test Frontend
Open browser to: http://localhost:3000

You should see:
- Module browse/search page
- 2 modules displayed (Compliance Context Service, Claim Validator Service)
- "Run Demo" button in header

### 4. Test Full Demo Flow

1. Go to http://localhost:3000
2. Click "Run Demo" button
3. Enter prompt: "Generate a board presentation about stablecoin adoption and market potential"
4. Click "Run Demo"
5. Watch the orchestration execute:
   - Draft generation
   - Compliance service application
   - Validator service check
   - Payment chain visualization
   - TTL countdown

## 🔍 Verification Checklist

- [ ] Vector Search index created in Atlas UI
- [ ] Main backend running on port 8000
- [ ] Compliance service running on port 8001
- [ ] Validator service running on port 8002
- [ ] Frontend running on port 3000
- [ ] Can browse modules at http://localhost:3000
- [ ] Can click module to see details
- [ ] Can run demo orchestration

## 🐛 Troubleshooting

### Port Already in Use
If a port is already in use:
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 8001
lsof -ti:8001 | xargs kill -9

# Kill process on port 8002
lsof -ti:8002 | xargs kill -9

# Kill process on port 3000
lsof -ti:3000 | xargs kill -9
```

### MongoDB Connection Issues
- Verify `.env` file has correct `MONGODB_URL`
- Check IP whitelist in Atlas dashboard
- Verify network connectivity

### Module Services Not Found
- Ensure all 4 services are running
- Check service logs for errors
- Verify endpoints are correct (localhost:8001, localhost:8002)

### Vector Search Not Working
- Verify index is created and status is "Active"
- Check index name is exactly `module_vector_index`
- Verify embedding dimension is 1024

## 📝 Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```

Then edit `.env` with your actual values:
```bash
# MongoDB Atlas Connection
# Replace <db_password> with your actual password (URL-encoded if special characters)
MONGODB_URL=mongodb+srv://<username>:<db_password>@cluster0.h0ohv8.mongodb.net/?appName=Cluster0

# Voyage AI API Key for embeddings
VOYAGE_API_KEY=your_voyage_api_key_here

# OpenAI API Key (optional, for Jury Agent)
OPENAI_API_KEY=your_openai_api_key_here
```

Optional (with defaults):
```bash
BACKEND_URL=http://localhost:8000
GRANT_TTL_MINUTES=2
JWT_SECRET=your_secret_key_here
```

## 🎯 Next Steps After Startup

1. **Create Vector Search Index** (if not done yet)
2. **Start all 4 services** (use the commands above)
3. **Test the demo flow** at http://localhost:3000/demo
4. **Verify payment chains** appear in demo
5. **Check TTL expiration** by waiting 2 minutes and re-running

---

**Ready to start!** Run the 4 terminal commands above to get everything running.

