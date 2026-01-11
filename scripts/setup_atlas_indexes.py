"""Setup MongoDB Atlas collections and indexes"""
import os
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.operations import IndexModel
from dotenv import load_dotenv

load_dotenv()

def setup_collections_and_indexes():
    """Create collections and indexes for ContextVault x402 MVP"""
    uri = os.getenv("MONGODB_URL", "mongodb+srv://yash:Yash%402006@cluster0.h0ohv8.mongodb.net/?appName=Cluster0")
    client = MongoClient(uri)
    db = client.packs
    
    print("Setting up MongoDB Atlas collections and indexes...")
    
    # 1. Context Packs collection (metadata only, no embeddings)
    print("\n1. Setting up 'context_packs' collection...")
    if "context_packs" not in db.list_collection_names():
        db.create_collection("context_packs")
        print("  ✓ Created 'context_packs' collection")
    
    packs_indexes = [
        IndexModel([("space", ASCENDING), ("title", ASCENDING)], name="space_title_idx"),
        IndexModel([("visibility", ASCENDING)], name="visibility_idx"),
        IndexModel([("tags", ASCENDING)], name="tags_idx"),
        IndexModel([("updated_at", DESCENDING)], name="packs_recency_idx"),
    ]
    db.context_packs.create_indexes(packs_indexes)
    print("  ✓ Created indexes for 'context_packs' collection")
    
    # 2. Context Items collection (vector searchable)
    print("\n2. Setting up 'context_items' collection...")
    if "context_items" not in db.list_collection_names():
        db.create_collection("context_items")
        print("  ✓ Created 'context_items' collection")
    
    items_indexes = [
        IndexModel([("pack_id", ASCENDING)], name="pack_id_idx"),
        IndexModel([("space", ASCENDING), ("type", ASCENDING)], name="space_type_idx"),
        IndexModel([("priority", DESCENDING)], name="priority_idx"),
        IndexModel([("created_at", DESCENDING)], name="items_recency_idx"),
    ]
    db.context_items.create_indexes(items_indexes)
    print("  ✓ Created indexes for 'context_items' collection")
    print("  ⚠ Note: Vector Search index must be created via Atlas UI or API")
    print("    - Collection: 'context_items'")
    print("    - Field: 'content_embedding'")
    print("    - Type: Vector Search (HNSW)")
    print("    - Dimension: 1024 (voyage-3-large)")
    print("    - Similarity: cosine")
    print("    - Index Name: (create via Atlas UI)")
    
    # 3. Modules collection (for x402 MVP - service registry)
    print("\n3. Setting up 'modules' collection (x402 MVP)...")
    if "modules" not in db.list_collection_names():
        db.create_collection("modules")
        print("  ✓ Created 'modules' collection")
    
    # Indexes for modules
    modules_indexes = [
        IndexModel([("module_id", ASCENDING)], unique=True, name="module_id_unique"),
        IndexModel([("status", ASCENDING), ("quality_signals.success_rate", DESCENDING)], name="status_rating"),
        IndexModel([("name", TEXT), ("description", TEXT), ("tags", TEXT)], name="text_search"),
        IndexModel([("category", ASCENDING)], name="category_idx"),
        IndexModel([("updated_at", DESCENDING)], name="recency_idx"),
    ]
    db.modules.create_indexes(modules_indexes)
    print("  ✓ Created indexes for 'modules' collection")
    print("  ⚠ Note: Vector Search index for modules must be created via Atlas UI or API")
    print("    - Field: 'embedding'")
    print("    - Type: Vector Search (HNSW)")
    print("    - Dimension: 1024 (voyage-3-large)")
    print("    - Index Name: 'module_vector_index'")
    
    # 4. Payments collection (x402 MVP)
    print("\n4. Setting up 'payments' collection...")
    if "payments" not in db.list_collection_names():
        db.create_collection("payments")
        print("  ✓ Created 'payments' collection")
    
    payments_indexes = [
        IndexModel([("payment_id", ASCENDING)], unique=True, name="payment_id_unique"),
        IndexModel([("payer", ASCENDING)], name="payer_idx"),
        IndexModel([("payee", ASCENDING)], name="payee_idx"),
        IndexModel([("parent_payment_id", ASCENDING)], name="parent_payment_idx"),
        IndexModel([("created_at", DESCENDING)], name="payment_created_idx"),
    ]
    db.payments.create_indexes(payments_indexes)
    print("  ✓ Created indexes for 'payments' collection")
    
    # 5. Access grants collection (x402 MVP)
    print("\n5. Setting up 'access_grants' collection...")
    if "access_grants" not in db.list_collection_names():
        db.create_collection("access_grants")
        print("  ✓ Created 'access_grants' collection")
    
    grants_indexes = [
        IndexModel([("grant_id", ASCENDING)], unique=True, name="grant_id_unique"),
        IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0, name="ttl_idx"),  # TTL index
        IndexModel([("granted_to", ASCENDING), ("module_id", ASCENDING), ("status", ASCENDING)], name="grant_validation_idx"),
        IndexModel([("payment_id", ASCENDING)], name="payment_grant_idx"),
    ]
    db.access_grants.create_indexes(grants_indexes)
    print("  ✓ Created indexes for 'access_grants' collection (including TTL index)")
    
    # 6. Usage events collection (x402 MVP)
    print("\n6. Setting up 'usage_events' collection...")
    if "usage_events" not in db.list_collection_names():
        db.create_collection("usage_events")
        print("  ✓ Created 'usage_events' collection")
    
    events_indexes = [
        IndexModel([("module_id", ASCENDING), ("created_at", DESCENDING)], name="module_events_idx"),
        IndexModel([("grant_id", ASCENDING)], name="grant_events_idx"),
        IndexModel([("status", ASCENDING)], name="status_idx"),
        IndexModel([("module_id", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING)], name="quality_signals_idx"),
    ]
    db.usage_events.create_indexes(events_indexes)
    print("  ✓ Created indexes for 'usage_events' collection")
    
    print("\n✓ All collections and indexes set up successfully!")
    print("\nNext steps:")
    print("  1. Create Vector Search index via Atlas UI:")
    print("     - Collection: 'modules'")
    print("     - Field: 'embedding'")
    print("     - Type: Vector Search")
    print("     - Dimension: 1024")
    print("     - Index Name: 'module_vector_index'")
    print("  2. Run seed_modules.py to populate initial modules")


if __name__ == "__main__":
    setup_collections_and_indexes()

