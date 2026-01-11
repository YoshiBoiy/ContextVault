# How to Verify Atlas Index `context_index`

Since you've confirmed the index shows as **"Ready"** with type **"vectorSearch"** in MongoDB Atlas, let's verify the configuration matches what our code expects.

## 🔍 Step-by-Step Verification

### 1. Check Index Configuration in Atlas UI

**Navigate:**
1. Go to https://cloud.mongodb.com
2. Select your cluster
3. Click **"Search"** tab (left sidebar)
4. Find index: **`context_index`**

**Click on the index name** to view details. Verify:

#### ✅ Index Name
- **Must be exactly:** `context_index` (case-sensitive)
- **Our code expects:** `"index": "context_index"` (line 173 in `context_service.py`)

#### ✅ Collection
- **Should be:** `context_items`
- **Database:** `packs`

#### ✅ Index Type
- **Should be:** `Vector Search`

#### ✅ Field Configuration
Click "View JSON" or check the definition. It should show:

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

**Critical Points:**
- `path` must be: **`content_embedding`** (not `embedding`, not `content_text`, etc.)
- `numDimensions` must be: **`1024`** (matches Voyage AI `voyage-3-large` output)
- `similarity` should be: **`cosine`**

#### ✅ Index Status
- **Should be:** `Active` or `Ready` (not `Building`)

### 2. Common Issues When Index is "Ready" But Not Working

#### Issue A: Index Field Path Mismatch

**Symptom:** Index exists and is ready, but vector search returns 0 results

**Check:**
- In Atlas UI, verify the `path` field in index config
- Should be: `content_embedding`
- Our code uses: `"path": "content_embedding"`

**If mismatch:**
1. Delete the index in Atlas
2. Recreate with correct path: `content_embedding`

#### Issue B: Embeddings Not Indexed Yet

**Symptom:** Index is ready, but documents added after index creation aren't indexed

**Check:**
- When were embeddings added? Before or after index creation?
- If after, the index may need to be rebuilt

**Solution:**
1. Delete the existing index
2. Recreate it (this will reindex all documents)
3. Wait for status to change from "Building" to "Active"

#### Issue C: Dimension Mismatch

**Symptom:** Index expects different dimensions than embeddings

**Check:**
- Index `numDimensions`: Should be `1024`
- Actual embeddings: Run this to check:
  ```python
  # Check one document
  item = db.context_items.find_one({"content_embedding": {"$exists": True}})
  embedding_length = len(item["content_embedding"])
  print(f"Embedding dimensions: {embedding_length}")  # Should be 1024
  ```

**If mismatch:**
- Regenerate embeddings to match index config, OR
- Update index config to match embeddings (but 1024 is correct for Voyage AI)

#### Issue D: Embedding Format Issue

**Symptom:** Embeddings exist but are in wrong format

**Check:**
- Embeddings should be: `[0.1, 0.2, 0.3, ...]` (array of numbers)
- Not strings: `["0.1", "0.2", ...]`
- Not nested: `[[0.1, 0.2], ...]`

**Verify format:**
```python
item = db.context_items.find_one({"content_embedding": {"$exists": True}})
emb = item["content_embedding"]
print(f"Type: {type(emb)}")  # Should be <class 'list'>
print(f"First value type: {type(emb[0])}")  # Should be <class 'float'> or <class 'int'>
```

### 3. Test Vector Search Directly

Test if the vector search aggregation works:

```bash
# Test via API
curl -X POST http://localhost:8000/api/context-items/search \
  -H "Content-Type: application/json" \
  -d '{"query": "onboarding KYC", "limit": 5}'
```

**Check the response:**
- If `"fallback": false` → Vector search is working! ✅
- If `"fallback": true` → Still using text search fallback ⚠️

**Check backend logs** for error messages when vector search is attempted.

### 4. Diagnostic: What the Code Expects

Our code (`backend/services/context_service.py`) expects:

```python
{
    "$vectorSearch": {
        "index": "context_index",           # ← Must match Atlas index name
        "path": "content_embedding",        # ← Must match index path
        "queryVector": [1024 floats],       # ← Must be 1024 dimensions
        "numCandidates": 20,
        "limit": 5
    }
}
```

**Verify in Atlas:**
- Index name: `context_index` ✅
- Index path: `content_embedding` ✅
- Index dimensions: `1024` ✅

### 5. Quick Fix: Recreate Index

If everything looks correct but still not working, recreate the index:

1. **In Atlas UI:**
   - Go to Search tab
   - Find `context_index`
   - Click Delete (trash icon)
   - Confirm deletion

2. **Create New Index:**
   - Click "Create Search Index"
   - Choose "JSON Editor"
   - Collection: `context_items`
   - Paste this JSON:
   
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
   
   - Name: `context_index` (exact, case-sensitive)
   - Click "Create"

3. **Wait for Indexing:**
   - Status will show "Building"
   - Wait for it to change to "Active" or "Ready"
   - This can take several minutes

4. **Test Again:**
   ```bash
   curl -X POST http://localhost:8000/api/context-items/search \
     -H "Content-Type: application/json" \
     -d '{"query": "onboarding", "limit": 5}'
   ```

### 6. Verify Index is Actually Indexed

Sometimes an index shows "Ready" but hasn't actually indexed the documents yet. To verify:

1. **Check index stats in Atlas:**
   - Click on the index
   - Look for "Indexed Documents" or "Document Count"
   - Should show number > 0 if documents are indexed

2. **If 0 documents indexed:**
   - The index exists but hasn't indexed anything yet
   - Try recreating the index
   - Or wait longer for indexing to complete

### 7. Expected Behavior After Fix

Once vector search is working:

**Backend Response:**
```json
{
  "results": [
    {
      "_id": "item_fin_kyc_001",
      "title": "Onboarding stages",
      "content_text": "...",
      "score": 0.8234,  // ← Real similarity score (not 0.5)
      ...
    }
  ],
  "query": "onboarding",
  "fallback": false,  // ← Should be false
  "count": 1
}
```

**Frontend Display:**
- Badge shows: **"Vector Search"** (green) instead of "Text Search (Fallback)"
- Similarity scores are real values (0.0 - 1.0) instead of 0.5
- Results are ranked by semantic similarity

### 8. Checklist

Before testing, verify:

- [ ] Index name in Atlas: `context_index` (exact match)
- [ ] Index collection: `context_items`
- [ ] Index path: `content_embedding`
- [ ] Index dimensions: `1024`
- [ ] Index similarity: `cosine`
- [ ] Index status: `Active` or `Ready`
- [ ] At least one document has `content_embedding` field
- [ ] Embeddings are arrays of numbers (not strings)
- [ ] Embeddings are exactly 1024 dimensions
- [ ] Index was created/rebuilt AFTER embeddings were added (or reindexed)

### 9. Still Not Working?

If index config is correct but still returning 0 results:

1. **Check backend logs** when you run a search
2. Look for error messages about vector search
3. Common errors:
   - `IndexNotFound` → Index name mismatch
   - `InvalidPath` → Field path mismatch
   - `DimensionMismatch` → Embedding dimensions don't match
   - `IndexNotReady` → Index still building

4. **Contact MongoDB Support** if index is ready but aggregation still fails (rare Atlas issue)

### 10. Testing Command

After verifying/fixing the index, test:

```bash
# This should return fallback: false if vector search works
curl -X POST http://localhost:8000/api/context-items/search \
  -H "Content-Type: application/json" \
  -d '{"query": "onboarding KYC verification", "limit": 5}' \
  | jq '{count: .count, fallback: .fallback, first_score: .results[0].score}'
```

**Expected if working:**
```json
{
  "count": 1,
  "fallback": false,
  "first_score": 0.8234
}
```

**Current (fallback):**
```json
{
  "count": 1,
  "fallback": true,
  "first_score": 0.5
}
```

