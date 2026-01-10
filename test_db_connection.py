"""
Test script to check database connection and change stream functionality
"""
import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

async def test_async_connection():
    """Test async MongoDB connection using motor"""
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    
    print("Testing async connection with motor...")
    try:
        client = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=5000)
        
        # Test connection
        await client.admin.command('ping')
        print("✓ Async connection successful!")
        
        db = client.neurovault
        
        # List collections
        collections = await db.list_collection_names()
        print(f"✓ Collections: {collections}")
        
        # Check synapses collection
        synapse_count = await db.synapses.count_documents({})
        print(f"✓ Synapses count: {synapse_count}")
        
        # Test change stream
        print("\nTesting change stream...")
        try:
            async with db.synapses.watch(full_document="updateLookup") as stream:
                print("✓ Change stream opened successfully!")
                # Wait a bit to see if it stays open
                await asyncio.sleep(1)
                print("✓ Change stream is active!")
        except Exception as e:
            print(f"✗ Change stream error: {e}")
            print(f"  Error type: {type(e).__name__}")
        
        client.close()
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print(f"  Error type: {type(e).__name__}")
        return False

def test_sync_connection():
    """Test sync MongoDB connection using pymongo"""
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    
    print("\nTesting sync connection with pymongo...")
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        
        # Test connection
        client.admin.command('ping')
        print("✓ Sync connection successful!")
        
        db = client.neurovault
        
        # List collections
        collections = db.list_collection_names()
        print(f"✓ Collections: {collections}")
        
        # Check synapses
        synapses = list(db.synapses.find().limit(5))
        print(f"✓ Found {len(synapses)} synapses")
        for s in synapses:
            print(f"  - {s.get('name', 'No name')}: {s.get('content', 'No content')[:50]}...")
        
        client.close()
        return True
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print(f"  Error type: {type(e).__name__}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("MongoDB Connection & Change Stream Test")
    print("=" * 60)
    
    # Test sync first
    sync_ok = test_sync_connection()
    
    # Test async
    if sync_ok:
        asyncio.run(test_async_connection())
    else:
        print("\nSkipping async test due to sync connection failure")

