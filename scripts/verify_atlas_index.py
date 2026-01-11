"""Verify Atlas Vector Search Index configuration and status"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from embeddings import generate_embeddings

load_dotenv()

async def verify_index():
    """Verify the Atlas Vector Search index is configured correctly"""
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    client = AsyncIOMotorClient(uri)
    db = client.packs
    
    print("=" * 60)
    print("ATLAS VECTOR SEARCH INDEX VERIFICATION")
    print("=" * 60)
    
    # 1. Check if collection exists
    print("\n1. Checking collection...")
    collections = await db.list_collection_names()
    if "context_items" in collections:
        print("   ✅ 'context_items' collection exists")
    else:
        print("   ❌ 'context_items' collection NOT found")
        client.close()
        return
    
    # 2. Check items and embeddings
    print("\n2. Checking context items...")
    total = await db.context_items.count_documents({})
    with_emb = await db.context_items.count_documents({"content_embedding": {"$exists": True}})
    print(f"   Total items: {total}")
    print(f"   Items with embeddings: {with_emb}")
    print(f"   Items without embeddings: {total - with_emb}")
    
    if with_emb == 0:
        print("   ⚠️  No items have embeddings - vector search cannot work")
        print("   Run: python scripts/add_embeddings_to_context_items.py")
        client.close()
        return
    
    # 3. Check embedding dimensions
    print("\n3. Checking embedding dimensions...")
    item = await db.context_items.find_one({"content_embedding": {"$exists": True}})
    if item:
        emb = item.get("content_embedding", [])
        print(f"   Expected: 1024 dimensions")
        print(f"   Actual: {len(emb)} dimensions")
        if len(emb) == 1024:
            print("   ✅ Embedding dimensions match")
        else:
            print(f"   ❌ Embedding dimensions mismatch! Expected 1024, got {len(emb)}")
            client.close()
            return
    
    # 4. Test vector search with actual query
    print("\n4. Testing vector search aggregation...")
    print("   Using index: 'context_index'")
    print("   Path: 'content_embedding'")
    
    # Generate a real query embedding
    test_query = "KYC onboarding compliance"
    print(f"   Test query: '{test_query}'")
    
    try:
        query_embedding = generate_embeddings(test_query)
        print(f"   ✅ Generated query embedding: {len(query_embedding)} dimensions")
    except Exception as e:
        print(f"   ❌ Failed to generate embedding: {e}")
        client.close()
        return
    
    # Build vector search pipeline
    pipeline = [
        {
            "$vectorSearch": {
                "index": "context_index",
                "path": "content_embedding",
                "queryVector": query_embedding,
                "numCandidates": 20,
                "limit": 5
            }
        },
        {
            "$project": {
                "_id": 1,
                "pack_id": 1,
                "type": 1,
                "title": 1,
                "content_text": 1,
                "score": {"$meta": "vectorSearchScore"}
            }
        }
    ]
    
    print("\n5. Running vector search aggregation...")
    try:
        results = []
        async for doc in db.context_items.aggregate(pipeline):
            results.append(doc)
        
        print(f"   ✅ Vector search SUCCESSFUL!")
        print(f"   Results returned: {len(results)}")
        
        if results:
            print("\n   Top results:")
            for i, r in enumerate(results[:3], 1):
                print(f"   {i}. Score: {r.get('score', 0):.4f} | {r.get('title', r.get('content_text', '')[:50])}...")
        else:
            print("   ⚠️  Vector search returned 0 results (index may be empty or not indexed yet)")
            
    except Exception as e:
        print(f"   ❌ Vector search FAILED")
        print(f"   Error: {e}")
        print(f"   Error type: {type(e).__name__}")
        
        # Check for common issues
        error_str = str(e).lower()
        if "index" in error_str and "not found" in error_str:
            print("\n   💡 Possible issue: Index 'context_index' not found in Atlas")
            print("      Verify in Atlas UI: Search tab → context_index should exist and be Active")
        elif "path" in error_str or "field" in error_str:
            print("\n   💡 Possible issue: Field path mismatch")
            print("      Verify index path is 'content_embedding' (not 'embedding' or other)")
        elif "dimension" in error_str:
            print("\n   💡 Possible issue: Embedding dimensions don't match index")
            print("      Verify index expects 1024 dimensions")
        elif "numDimensions" in error_str:
            print("\n   💡 Possible issue: numDimensions mismatch in index config")
            print("      Index config should have: numDimensions: 1024")
        
        import traceback
        print("\n   Full traceback:")
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("VERIFICATION COMPLETE")
    print("=" * 60)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(verify_index())

