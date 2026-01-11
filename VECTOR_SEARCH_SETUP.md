t# Vector Search Setup Guide

## ✅ Changes Made

### 1. Removed Payment Buttons from Module Pages
- ✅ Removed "Unlock Access" payment button from module detail page
- ✅ Removed access grant/payment functionality (agent-to-agent only)
- ✅ Updated UI to show agent-to-agent transaction info instead

### 2. Created Vector Search for Context Items
- ✅ Created `backend/services/context_service.py` with vector search
- ✅ Created `backend/routes/context_items.py` with search endpoint
- ✅ Added `/api/context-items/search` POST endpoint
- ✅ Vector search uses Atlas Vector Search with fallback to text search

## 📋 MongoDB Atlas Vector Search Indexes Required

For vector search to work, you need to create Vector Search indexes in MongoDB Atlas:

### 1. Context Items Vector Index

**Collection:** `context_items`
**Index Name:** `context_items_vector_index`
**Configuration:**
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

**Filterable Fields (optional):**
- `pack_id`
- `space`
- `type`
- `priority`

### 2. Modules Vector Index (if not already created)

**Collection:** `modules`
**Index Name:** `module_vector_index`
**Configuration:**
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

## 🔧 How to Create Vector Search Indexes in Atlas

1. Go to MongoDB Atlas Dashboard
2. Navigate to your cluster → Search tab
3. Click "Create Search Index"
4. Choose "JSON Editor"
5. Select collection (`context_items` or `modules`)
6. Paste the index configuration above
7. Name the index (`context_items_vector_index` or `module_vector_index`)
8. Click "Create Index"

**Note:** Index creation can take several minutes depending on data volume.

## 🧪 Testing Vector Search

### Test Context Items Vector Search

```bash
curl -X POST http://localhost:8000/api/context-items/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "KYC verification requirements",
    "limit": 5,
    "space": "fintech"
  }'
```

### Test Modules Vector Search

```bash
curl -X POST http://localhost:8000/api/modules/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "fintech compliance",
    "limit": 5
  }'
```

## 🔄 Fallback Behavior

If the Atlas Vector Search index doesn't exist or there's an error:
- **Context Items:** Falls back to text search on `content_text` field
- **Modules:** Falls back to text search on `name`, `description`, and `tags`

The fallback is automatic and will return results with a `score` of 0.5 and `fallback: true` in the response.

## 📊 API Endpoints

### Context Items Vector Search
- **POST** `/api/context-items/search`
- **Body:**
  ```json
  {
    "query": "search query text",
    "limit": 10,
    "pack_id": "optional_pack_id",
    "space": "optional_space",
    "type": "optional_type"
  }
  ```
- **Response:**
  ```json
  {
    "results": [
      {
        "_id": "...",
        "pack_id": "...",
        "space": "fintech",
        "type": "constraints",
        "content_text": "...",
        "score": 0.85,
        "priority": 1
      }
    ],
    "query": "search query text",
    "limit": 10,
    "count": 5,
    "fallback": false
  }
  ```

### Modules Vector Search (existing)
- **POST** `/api/modules/search`
- Works the same as before but with improved error handling

## ⚠️ Troubleshooting

### Vector search returns fallback results

**Symptoms:** Response includes `"fallback": true`

**Possible Causes:**
1. Vector Search index not created in Atlas
2. Index name mismatch (check index name in Atlas matches code)
3. Embeddings not generated for documents
4. Index still building (check status in Atlas)

**Solution:**
1. Verify index exists in Atlas Search tab
2. Check index name matches exactly (`context_items_vector_index` or `module_vector_index`)
3. Verify documents have embeddings:
   - Context items should have `content_embedding` field (1024 dimensions)
   - Modules should have `embedding` field (1024 dimensions)
4. Wait for index to finish building

### Vector search returns no results

**Possible Causes:**
1. No documents in collection
2. Filter too restrictive
3. Embeddings not matching query

**Solution:**
1. Check if documents exist: `GET /api/context-items` or `GET /api/modules`
2. Try search without filters
3. Verify embeddings are generated correctly

## ✅ Verification Checklist

- [ ] Context Items Vector Search index created in Atlas
- [ ] Index name is exactly `context_items_vector_index`
- [ ] Index status is "Active" in Atlas
- [ ] Context items have `content_embedding` field
- [ ] Test search endpoint returns results (or fallback)
- [ ] Modules Vector Search index created (if needed)
- [ ] Module detail page no longer shows payment buttons

