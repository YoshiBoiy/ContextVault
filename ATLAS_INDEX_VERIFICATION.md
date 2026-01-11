# MongoDB Atlas Vector Search Index Verification Guide

## Current Status
You've confirmed that the index `context_index` shows as **"Ready"** with type **"vectorSearch"** in MongoDB Atlas. However, vector search is still returning 0 results.

## How to Verify Atlas Index Configuration

### 1. Check Index in Atlas UI

1. **Navigate to Atlas Dashboard**
   - Go to https://cloud.mongodb.com
   - Select your cluster
   - Click on **"Search"** tab (left sidebar)

2. **Find the Index**
   - Look for index named: `context_index`
   - Status should be: **"Active"** or **"Ready"**
   - Type should be: **"Vector Search"**

3. **Verify Index Configuration**
   Click on the index name to view details. It should match:

   ```json
   {
     "name": "context_index",
     "type": "vectorSearch",
     "database": "packs",
     "collectionName": "context_items",
     "definition": {
       "fields": [
         {
           "type": "vector",
           "path": "content_embedding",
           "numDimensions": 1024,
           "similarity": "cosine"
         }
       ]
     }
   }
   ```

   **Key Points to Verify:**
   - ✅ Index name: `context_index` (exact match, case-sensitive)
   - ✅ Collection: `context_items`
   - ✅ Path: `content_embedding` (not `embedding` or other)
   - ✅ Dimensions: `1024` (must match embedding dimensions)
   - ✅ Similarity: `cosine`
   - ✅ Status: `Active` or `Ready`

### 2. Common Issues and Solutions

#### Issue 1: Index Path Mismatch
**Symptom:** Index exists but vector search returns 0 results or error

**Check:**
- In Atlas, verify the index path is exactly `content_embedding`
- In code, verify we're using `"path": "content_embedding"` in `$vectorSearch`

**Solution:**
If path doesn't match:
1. Delete the existing index
2. Recreate with correct path: `content_embedding`

#### Issue 2: Dimension Mismatch
**Symptom:** Vector search fails with dimension error

**Check:**
- Verify embeddings in database are exactly 1024 dimensions
- Verify index config has `numDimensions: 1024`

**Solution:**
- Ensure all embeddings are 1024 dimensions (Voyage AI `voyage-3-large` produces 1024)
- If mismatch, regenerate embeddings or update index config

#### Issue 3: Index Still Building
**Symptom:** Index shows "Building" status

**Check:**
- In Atlas UI, check index status

**Solution:**
- Wait for index to finish building (can take several minutes for large datasets)
- Index must be "Active" or "Ready" before vector search works

#### Issue 4: Embeddings Not Indexed
**Symptom:** Index is ready but returns 0 results

**Possible Causes:**
- Documents were added AFTER index was created
- Index needs to be rebuilt/reindexed

**Solution:**
1. **Reindex the collection:**
   - In Atlas, delete the index
   - Recreate it (this will reindex all documents)
   - Wait for indexing to complete

2. **Or use Atlas API to trigger reindex:**
   ```bash
   # This would require Atlas Admin API credentials
   # Usually not necessary - recreating index is easier
   ```

#### Issue 5: Embedding Format Issues
**Symptom:** Embeddings exist but vector search fails

**Check:**
- Embeddings must be array of floats: `[0.1, 0.2, ...]`
- Not strings: `["0.1", "0.2", ...]`
- Not nested: `[[0.1, 0.2], ...]`

**Solution:**
- Verify embeddings are stored as arrays of numbers
- If stored as strings, update documents to convert to numbers

### 3. Test Vector Search Directly

Run this diagnostic script to test vector search:

```bash
cd /Users/yash/Documents/ContextVault
python3 scripts/verify_atlas_index.py
```

This will:
1. Check if items have embeddings
2. Verify embedding dimensions
3. Test vector search aggregation directly
4. Show detailed error messages if it fails

### 4. Manual Verification Steps

#### Step 1: Verify Index Name
In Atlas UI, confirm index name is exactly: **`context_index`**

In our code (`backend/services/context_service.py` line 173), we use:
```python
"index": "context_index",
```

#### Step 2: Verify Collection
Index should be on collection: **`context_items`**

#### Step 3: Verify Field Path
Index should be on field: **`content_embedding`**

Our code uses:
```python
"path": "content_embedding",
```

#### Step 4: Verify Dimensions
Index should expect: **`1024` dimensions**

Our embeddings from Voyage AI `voyage-3-large` are 1024 dimensions.

#### Step 5: Verify Index Status
Index should be: **"Active"** or **"Ready"** (not "Building")

### 5. If Index Configuration is Correct

If the index configuration matches exactly but still returns 0 results:

1. **Check if embeddings are actually indexed:**
   - Sometimes Atlas needs time to index documents
   - Try waiting 5-10 minutes after adding embeddings

2. **Try recreating the index:**
   - Delete the existing `context_index`
   - Recreate it with the same config
   - Wait for indexing to complete

3. **Check if query embedding matches format:**
   - Query embedding must be same format as document embeddings
   - Both should be arrays of 1024 floats

4. **Test with a simple query:**
   - Use a query that definitely matches some content
   - E.g., if you have content about "KYC", search for "KYC"

### 6. Expected Index Configuration (JSON)

```json
{
  "name": "context_index",
  "type": "vectorSearch",
  "database": "packs",
  "collectionName": "context_items",
  "status": "ACTIVE",
  "definition": {
    "fields": [
      {
        "type": "vector",
        "path": "content_embedding",
        "numDimensions": 1024,
        "similarity": "cosine"
      }
    ]
  }
}
```

### 7. Troubleshooting Checklist

- [ ] Index name is exactly `context_index` (case-sensitive)
- [ ] Index is on collection `context_items`
- [ ] Index path is `content_embedding`
- [ ] Index dimensions are `1024`
- [ ] Index similarity is `cosine`
- [ ] Index status is `Active` or `Ready` (not `Building`)
- [ ] At least one document has `content_embedding` field
- [ ] Embeddings are arrays of numbers (not strings)
- [ ] Embeddings are exactly 1024 dimensions
- [ ] Documents were added before index was created, OR index was rebuilt after adding documents

### 8. Quick Fix: Recreate Index

If everything looks correct but still not working, try recreating:

1. **In Atlas UI:**
   - Go to Search tab
   - Find `context_index`
   - Click "Delete" (or trash icon)
   - Click "Create Search Index"
   - Use JSON Editor
   - Paste this config:
   
   ```json
   {
     "fields": [
       {
         "type": "vector",
         "path": "content_embedding",
         "numDimensions": 1024,
         "similarity": "cosine"
       }
     ]
   }
   ```
   
   - Name: `context_index`
   - Collection: `context_items`
   - Click "Create"
   - Wait for index to finish building (status changes to "Active")

2. **After index is Active, test again:**
   ```bash
   curl -X POST http://localhost:8000/api/context-items/search \
     -H "Content-Type: application/json" \
     -d '{"query": "onboarding", "limit": 5}'
   ```

### 9. Verification Command

After fixing, run this to verify:

```bash
cd /Users/yash/Documents/ContextVault
python3 scripts/verify_atlas_index.py
```

Expected output:
```
✅ Vector search SUCCESSFUL!
Results returned: X
```

If still failing, the script will show specific error messages to help diagnose the issue.

