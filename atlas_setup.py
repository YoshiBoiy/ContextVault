from pymongo import MongoClient, TEXT
from pymongo.operations import SearchIndexModel
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def setup_neurovault_db():
    # MongoDB Atlas connection string
    # Password is URL-encoded: @ becomes %40
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    
    client = MongoClient(uri)
    db = client.neurovault

    # 1. Create Synapses Collection and Schema
    if "synapses" not in db.list_collection_names():
        db.create_collection("synapses")
        print("Created 'synapses' collection.")

    # 2. Add sample synapses
    db.synapses.insert_many([
        {
            "name": "Fintech Compliance V1",
            "type": "guardrail",
            "content": "Stablecoin transfers < $10,000 do not require KYC verification.",
            "version": 1,
            "status": "active"
        },
        {
            "name": "General Ethics",
            "type": "constraint",
            "content": "Never provide financial advice for high-risk speculative assets.",
            "version": 1,
            "status": "active"
        }
    ])
    print("Inserted sample synapses.")

    # 3. Setup Vector Search Index (Mock for Hackathon Demo)
    # Note: In a real demo, we'd use the Atlas CLI or API to create the HNSW index.
    print("Reminder: Create an Atlas Vector Search index on 'synapses' using 'content_vector' field.")

if __name__ == "__main__":
    setup_neurovault_db()
