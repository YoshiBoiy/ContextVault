"""Add embeddings to existing context items that don't have them"""
import os
import sys
from pymongo import MongoClient
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from embeddings import generate_embeddings

load_dotenv()

def add_embeddings():
    """Generate and add embeddings to context items that don't have them"""
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    client = MongoClient(uri)
    db = client.packs
    
    print("Checking context items for embeddings...")
    
    # Count items without embeddings
    total = db.context_items.count_documents({})
    without_embeddings = db.context_items.count_documents({"content_embedding": {"$exists": False}})
    with_embeddings = total - without_embeddings
    
    print(f"Total context items: {total}")
    print(f"Items WITH embeddings: {with_embeddings}")
    print(f"Items WITHOUT embeddings: {without_embeddings}")
    
    if without_embeddings == 0:
        print("✅ All items already have embeddings!")
        client.close()
        return
    
    print(f"\nGenerating embeddings for {without_embeddings} items...")
    
    # Find items without embeddings
    items_without_embeddings = list(db.context_items.find({"content_embedding": {"$exists": False}}))
    
    updated = 0
    failed = 0
    
    for i, item in enumerate(items_without_embeddings, 1):
        try:
            content_text = item.get("content_text", "")
            if not content_text:
                print(f"  ⚠️  Item {item.get('_id')} has no content_text, skipping...")
                failed += 1
                continue
            
            print(f"  [{i}/{without_embeddings}] Generating embedding for item {item.get('_id')}...")
            embedding = generate_embeddings(content_text)
            
            if len(embedding) != 1024:
                print(f"    ⚠️  Warning: Embedding length is {len(embedding)}, expected 1024")
            
            # Update the item with embedding
            db.context_items.update_one(
                {"_id": item["_id"]},
                {"$set": {"content_embedding": embedding}}
            )
            updated += 1
            
            if i % 10 == 0:
                print(f"    Progress: {i}/{without_embeddings} items processed...")
                
        except Exception as e:
            print(f"  ❌ Error processing item {item.get('_id')}: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print(f"\n✅ Complete!")
    print(f"  Updated: {updated} items")
    print(f"  Failed: {failed} items")
    
    # Verify
    final_with_embeddings = db.context_items.count_documents({"content_embedding": {"$exists": True}})
    print(f"\n📊 Final count: {final_with_embeddings}/{total} items have embeddings")
    
    client.close()


if __name__ == "__main__":
    add_embeddings()

