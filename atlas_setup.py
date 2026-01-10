from pymongo import MongoClient, TEXT
from pymongo.operations import SearchIndexModel
import os
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def setup_context_db():
    # MongoDB Atlas connection string
    # Password is URL-encoded: @ becomes %40
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    
    client = MongoClient(uri)
    db = client.packs

    # 1. Create Context Packs Collection
    if "context_packs" not in db.list_collection_names():
        db.create_collection("context_packs")
        print("Created 'context_packs' collection.")

    # 2. Create Context Items Collection
    if "context_items" not in db.list_collection_names():
        db.create_collection("context_items")
        print("Created 'context_items' collection.")

    # 3. Add sample context pack
    pack_result = db.context_packs.insert_one({
        "space": "fintech",
        "title": "Fintech Compliance Pack",
        "description": "Compliance rules and guardrails for fintech applications",
        "tags": ["compliance", "fintech", "kyc"],
        "owners": ["contextvault-team"],
        "visibility": "public",
        "version": 1,
        "created_at": time.time(),
        "updated_at": time.time()
    })
    pack_id = pack_result.inserted_id
    print(f"Created sample context pack: {pack_id}")

    # 4. Add sample context items (these would normally have embeddings)
    db.context_items.insert_many([
        {
            "pack_id": pack_id,
            "space": "fintech",
            "type": "constraints",
            "content_text": "Stablecoin transfers < $10,000 do not require KYC verification.",
            "priority": 1,
            "created_at": time.time(),
            "updated_at": time.time()
        },
        {
            "pack_id": pack_id,
            "space": "fintech",
            "type": "constraints",
            "content_text": "Never provide financial advice for high-risk speculative assets.",
            "priority": 1,
            "created_at": time.time(),
            "updated_at": time.time()
        }
    ])
    print("Inserted sample context items.")
    print("Reminder: Create an Atlas Vector Search index on 'context_items' using 'content_embedding' field (1024 dimensions).")

if __name__ == "__main__":
    setup_context_db()
