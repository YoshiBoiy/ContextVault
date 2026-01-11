# Atlas Index Verification Checklist

## ✅ What You've Confirmed
- Index `context_index` exists in Atlas
- Status: "Ready"
- Type: "vectorSearch"

## 🔍 What to Verify in Atlas UI

### 1. Index Name (CRITICAL - Case Sensitive)
- [ ] Name is exactly: `context_index` (not `Context_Index` or `context-index`)
- [ ] Matches code: `"index": "context_index"` in `context_service.py:173`

### 2. Index Configuration
Click on the index → "View JSON" or check definition:

- [ ] **Path:** `content_embedding` (not `embedding` or other)
- [ ] **Dimensions:** `1024` (matches Voyage AI output)
- [ ] **Similarity:** `cosine`
- [ ] **Collection:** `context_items`
- [ ] **Database:** `packs`

### 3. Index Status
- [ ] Status is `Active` or `Ready` (not `Building`)
- [ ] Indexed documents count > 0 (if shown)

### 4. Common Issues to Check

#### If Path is Wrong:
- Index path in Atlas ≠ `content_embedding`
- **Fix:** Delete and recreate index with path: `content_embedding`

#### If Dimensions Don't Match:
- Index expects different dimensions than 1024
- **Fix:** Recreate index with `numDimensions: 1024`

#### If Indexed Documents = 0:
- Index exists but hasn't indexed documents yet
- **Fix:** Delete and recreate index (will reindex all documents)

#### If Embeddings Added After Index Creation:
- Documents with embeddings added after index was created
- **Fix:** Recreate index to include new documents

## 🧪 Quick Test

After verifying configuration, test:

```bash
curl -X POST http://localhost:8000/api/context-items/search \
  -H "Content-Type: application/json" \
  -d '{"query": "onboarding", "limit": 5}' | jq '.fallback'
```

- `false` = Vector search working ✅
- `true` = Still using fallback ⚠️

## 🔧 If Still Not Working After Verification

1. **Recreate the index** (this fixes most issues):
   - Delete `context_index` in Atlas
   - Recreate with exact config:
     ```json
     {
       "fields": [{
         "type": "vector",
         "path": "content_embedding",
         "numDimensions": 1024,
         "similarity": "cosine"
       }]
     }
     ```
   - Name: `context_index`
   - Wait for status: "Active"

2. **Check backend logs** for specific error messages

3. **Verify embeddings exist:**
   - At least one document has `content_embedding` field
   - Embeddings are arrays of 1024 floats
