"""Check ContextVault setup status"""
import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def check_setup():
    uri = os.getenv("MONGODB_URL")
    print("=" * 60)
    print("ContextVault Setup Status")
    print("=" * 60)
    
    if not uri:
        print("❌ MONGODB_URL not found in .env file")
        return
    
    print(f"✓ MongoDB URL configured")
    
    try:
        client = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=5000)
        await client.admin.command('ping')
        print("✓ MongoDB connection successful")
        
        db = client.packs
        
        # Check collections
        collections = await db.list_collection_names()
        print(f"\n📦 Collections: {', '.join(collections)}")
        
        # Check modules
        module_count = await db.modules.count_documents({})
        print(f"\n🔧 Modules in database: {module_count}")
        
        if module_count > 0:
            print("\nAvailable modules:")
            async for module in db.modules.find().limit(5):
                print(f"  - {module.get('module_id')}: ${module.get('price_per_call')}/call")
                print(f"    {module.get('description')[:70]}...")
        
        # Check if vector index exists
        try:
            indexes = await db.modules.list_indexes().to_list(None)
            vector_index = [idx for idx in indexes if 'vector' in idx.get('name', '').lower()]
            if vector_index:
                print(f"\n✓ Vector search index found: {vector_index[0].get('name')}")
            else:
                print("\n⚠️  Vector search index not found - needs manual setup in MongoDB Atlas")
        except Exception as e:
            print(f"\n⚠️  Could not check indexes: {e}")
        
        # Check payments collection
        payment_count = await db.payments.count_documents({})
        print(f"\n💰 Payments in database: {payment_count}")
        
        # Check access_grants collection
        grant_count = await db.access_grants.count_documents({})
        print(f"🔑 Access grants in database: {grant_count}")
        
        client.close()
        
        print("\n" + "=" * 60)
        print("Setup Status: ✓ READY")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        print("\nPlease check:")
        print("1. MongoDB Atlas cluster is running (not paused)")
        print("2. IP address is whitelisted in Network Access")
        print("3. Credentials in .env file are correct")

if __name__ == "__main__":
    asyncio.run(check_setup())
