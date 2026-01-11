"""Test vector search directly to see error messages"""
import asyncio
import sys
import os
sys.path.insert(0, '.')
from backend.services.context_service import ContextService
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def test_vector_search():
    uri = os.getenv('MONGODB_URL', 'mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0')
    client = AsyncIOMotorClient(uri)
    db = client.packs
    
    service = ContextService(db)
    
    print("=" * 70)
    print("DIRECT VECTOR SEARCH TEST")
    print("=" * 70)
    print("\nQuery: 'onboarding KYC verification'")
    print("")
    
    try:
        result = await service.search_items('onboarding KYC verification', limit=5)
        
        print(f"Results: {result.get('count', 0)}")
        print(f"Fallback: {result.get('fallback', True)}")
        print(f"Query: {result.get('query', 'N/A')}")
        print("")
        
        if result.get('fallback') == False:
            print("✅ VECTOR SEARCH IS WORKING!")
            print("")
            if result.get('results'):
                print("Top results:")
                for i, r in enumerate(result['results'][:3], 1):
                    score = r.get('score', 0)
                    title = r.get('title', r.get('content_text', 'N/A')[:60])
                    print(f"  {i}. Score: {score:.4f} | {title}...")
        else:
            print("⚠️  Still using TEXT SEARCH fallback")
            print("   Vector search aggregation is returning 0 results")
            print("   Check backend logs above for error messages")
            
    except Exception as e:
        print(f"❌ Error testing search: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 70)
    client.close()

if __name__ == "__main__":
    asyncio.run(test_vector_search())

