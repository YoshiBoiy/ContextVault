# MongoDB Atlas Connection Issues - Diagnosis

## Problem
Database updates are not showing on the frontend because the backend cannot connect to MongoDB Atlas.

## Root Cause
**Network Connectivity Timeout**: The MongoDB Atlas cluster is timing out when trying to connect. This prevents:
- Change streams from working (they require an active connection)
- Any database operations from succeeding
- Real-time updates from reaching the frontend

## Issues Found

### 1. MongoDB Atlas Connection Timeout
```
ServerSelectionTimeoutError: cluster0-shard-00-01.h0ohv8.mongodb.net:27017: timed out
```

**Possible causes:**
- MongoDB Atlas cluster is paused/sleeping (free tier auto-pauses after inactivity)
- IP address not whitelisted in MongoDB Atlas Network Access
- Network/firewall blocking connections to MongoDB Atlas
- VPN or proxy interfering with connection

### 2. Change Stream Dependencies
Change streams require:
- ✅ Active MongoDB connection
- ✅ Replica set or sharded cluster (Atlas provides this)
- ✅ MongoDB 3.6+ (Atlas has this)
- ❌ **Currently failing due to connection timeout**

### 3. Code Improvements Made
✅ Added retry logic for change streams
✅ Improved error handling and logging
✅ Added test endpoints (`/api/synapses/test`)
✅ Better WebSocket connection management
✅ Proper error messages and debugging

## Solutions

### Solution 1: Check MongoDB Atlas Cluster Status
1. Go to MongoDB Atlas Dashboard: https://cloud.mongodb.com
2. Check if your cluster is **running** (not paused)
3. If paused, click **"Resume"** to wake it up
4. Wait 2-3 minutes for the cluster to fully start

### Solution 2: Whitelist IP Address
1. In MongoDB Atlas Dashboard, go to **Network Access**
2. Click **"Add IP Address"**
3. Add your current IP address:
   - Use **"Add Current IP Address"** button, OR
   - Add `0.0.0.0/0` for development (⚠️ less secure, only for testing)
4. Click **"Confirm"**

### Solution 3: Verify Connection String
1. In MongoDB Atlas Dashboard, go to **Database Access**
2. Verify user `yash` exists and has read/write permissions
3. Go to **Database > Connect > Drivers**
4. Copy the connection string and verify it matches your `.env` file
5. Make sure password is URL-encoded (`@` becomes `%40`)

### Solution 4: Test Connection
After fixing the above, test with:
```bash
python test_db_connection.py
```

Or test the API endpoint:
```bash
curl -X POST http://localhost:8000/api/synapses/test
```

## Database Schema

Current schema for `synapses` collection:
```javascript
{
  "_id": ObjectId,
  "name": String,        // e.g., "Fintech Compliance V1"
  "type": String,        // e.g., "guardrail", "constraint"
  "content": String,     // The actual synapse content
  "version": Number,     // Version number
  "status": String,      // e.g., "active", "inactive"
  "content_vector": Array[Float]  // (Optional) Vector embeddings
}
```

## Testing Change Streams

Once the connection is fixed, test change streams by:

1. **Creating a test synapse via API:**
   ```bash
   curl -X POST http://localhost:8000/api/synapses/test
   ```

2. **Or manually via MongoDB:**
   ```python
   from pymongo import MongoClient
   client = MongoClient("your-connection-string")
   db = client.neurovault
   db.synapses.insert_one({
       "name": "Test Synapse",
       "type": "test",
       "content": "This should trigger a change stream event",
       "version": 1,
       "status": "active"
   })
   ```

3. **Check frontend logs** - You should see:
   - WebSocket message received
   - Log entry: "IMPULSE DETECTED: Test Synapse"
   - Visual pulsing in the 3D visualization

## Current Status

- ✅ Backend server: Running on port 8000
- ✅ Frontend: Running on port 3000
- ✅ WebSocket endpoint: `/ws/swarm` (connected)
- ❌ MongoDB Connection: **FAILING** (timeout)
- ❌ Change Streams: **NOT WORKING** (no connection)
- ❌ Real-time Updates: **NOT WORKING** (depends on change streams)

## Next Steps

1. **Fix MongoDB Atlas connection** (most critical)
2. Once connected, restart the backend
3. Test with `/api/synapses/test` endpoint
4. Verify frontend receives WebSocket updates
5. Check backend logs for change stream events

