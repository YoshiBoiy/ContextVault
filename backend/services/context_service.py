"""Context Service for managing context packs and items with vector search"""
import os
import sys
from typing import List, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from dotenv import load_dotenv

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from embeddings import generate_embeddings

load_dotenv()


class ContextService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_pack(self, pack_data: Dict) -> Dict:
        """Create a new context pack (metadata only, no embeddings)"""
        pack_doc = {
            **pack_data,
            "version": pack_data.get("version", 1),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await self.db.context_packs.insert_one(pack_doc)
        pack_doc["_id"] = str(result.inserted_id)
        return pack_doc
    
    async def get_pack(self, pack_id: str) -> Optional[Dict]:
        """Get context pack by ID (supports both ObjectId and string _id)"""
        try:
            # Try ObjectId first (for new documents)
            try:
                pack = await self.db.context_packs.find_one({"_id": ObjectId(pack_id)})
            except:
                # Fall back to string _id (for documents with string IDs like pack_fin_kyc_aml_001)
                pack = await self.db.context_packs.find_one({"_id": pack_id})
            
            if pack:
                pack["_id"] = str(pack["_id"])
            return pack
        except Exception as e:
            print(f"Error getting pack {pack_id}: {e}")
            return None
    
    async def list_packs(self, space: Optional[str] = None, limit: int = 20) -> Dict:
        """List context packs, optionally filtered by space"""
        query = {}
        if space:
            query["space"] = space
        
        packs = []
        async for pack in self.db.context_packs.find(query).limit(limit):
            pack["_id"] = str(pack["_id"])
            packs.append(pack)
        
        return {"packs": packs, "count": len(packs)}
    
    async def create_item(self, item_data: Dict) -> Dict:
        """Create a new context item with embedding generation"""
        # Generate embedding from content_text
        content_text = item_data.get("content_text", "")
        if content_text:
            embedding = generate_embeddings(content_text)
            item_data["content_embedding"] = embedding
        
        item_doc = {
            **item_data,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await self.db.context_items.insert_one(item_doc)
        item_doc["_id"] = str(result.inserted_id)
        # Don't return embedding in response (too large)
        if "content_embedding" in item_doc:
            del item_doc["content_embedding"]
        return item_doc
    
    async def get_item(self, item_id: str) -> Optional[Dict]:
        """Get context item by ID"""
        try:
            item = await self.db.context_items.find_one({"_id": ObjectId(item_id)})
            if item:
                item["_id"] = str(item["_id"])
                # Don't return embedding
                if "content_embedding" in item:
                    del item["content_embedding"]
            return item
        except:
            return None
    
    async def list_items(self, pack_id: Optional[str] = None, space: Optional[str] = None, 
                        item_type: Optional[str] = None, limit: int = 20) -> Dict:
        """List context items, optionally filtered"""
        query = {}
        if pack_id:
            try:
                query["pack_id"] = ObjectId(pack_id)
            except:
                query["pack_id"] = pack_id
        if space:
            query["space"] = space
        if item_type:
            query["type"] = item_type
        
        items = []
        async for item in self.db.context_items.find(query).limit(limit):
            item["_id"] = str(item["_id"])
            # Don't return embeddings in list view
            if "content_embedding" in item:
                del item["content_embedding"]
            items.append(item)
        
        return {"items": items, "count": len(items)}
    
    async def search_items(self, query: str, limit: int = 10, pack_id: Optional[str] = None,
                          space: Optional[str] = None, item_type: Optional[str] = None) -> Dict:
        """Vector search for context items using Atlas Vector Search"""
        # Build filter for vector search
        filter_dict = {}
        if pack_id:
            try:
                filter_dict["pack_id"] = ObjectId(pack_id)
            except:
                filter_dict["pack_id"] = pack_id
        if space:
            filter_dict["space"] = space
        if item_type:
            filter_dict["type"] = item_type
        
        # Check if items have embeddings before attempting vector search
        total_items = await self.db.context_items.count_documents({})
        items_with_embeddings = await self.db.context_items.count_documents({"content_embedding": {"$exists": True}})
        
        # If no items exist at all, return empty results
        if total_items == 0:
            return {
                "results": [],
                "query": query,
                "limit": limit,
                "count": 0,
                "fallback": False
            }
        
        # If no items have embeddings, skip vector search and use text search directly
        # This avoids generating embeddings unnecessarily (saves API calls)
        if items_with_embeddings == 0:
            print(f"⚠️  Vector search skipped: {total_items} items exist but none have embeddings.")
            print("   Using text search fallback. Generate embeddings for items to enable vector search.")
            return await self._text_search_fallback(query, limit, pack_id, space, item_type)
        
        # Only generate query embedding if we're actually going to do vector search
        try:
            query_embedding = generate_embeddings(query)
        except Exception as e:
            # If embedding generation fails (e.g., rate limit), fallback to text search
            print(f"⚠️  Failed to generate query embedding: {e}")
            print("   Falling back to text search...")
            return await self._text_search_fallback(query, limit, pack_id, space, item_type)
        
        # Atlas Vector Search aggregation pipeline
        # Index name should match the Atlas Vector Search index name
        # User confirmed: index name is "context_index" in Atlas
        # Note: filter is optional and should only be included if filter_dict is not empty
        vector_search_stage = {
            "$vectorSearch": {
                "index": "context_index",  # Must match Atlas index name (user confirmed: "context_index")
                "path": "content_embedding",
                "queryVector": query_embedding,
                "numCandidates": min(limit * 10, 10000),  # Cap at 10k for performance
                "limit": limit
            }
        }
        
        # Add filter if provided (Atlas Vector Search supports filters)
        if filter_dict:
            vector_search_stage["$vectorSearch"]["filter"] = filter_dict
        
        pipeline = [
            vector_search_stage,
            {
                "$project": {
                    "_id": 1,
                    "pack_id": 1,
                    "space": 1,
                    "type": 1,
                    "content_text": 1,
                    "priority": 1,
                    "created_at": 1,
                    "updated_at": 1,
                    "score": {"$meta": "vectorSearchScore"}
                }
            }
        ]
        
        try:
            results = []
            async for doc in self.db.context_items.aggregate(pipeline):
                doc["_id"] = str(doc.get("_id", ""))
                if "pack_id" in doc and doc["pack_id"]:
                    doc["pack_id"] = str(doc["pack_id"])
                results.append({
                    "_id": doc.get("_id"),
                    "pack_id": doc.get("pack_id"),
                    "space": doc.get("space"),
                    "type": doc.get("type"),
                    "content_text": doc.get("content_text"),
                    "priority": doc.get("priority"),
                    "score": doc.get("score", 0.0),
                    "created_at": doc.get("created_at").isoformat() if doc.get("created_at") else None,
                    "updated_at": doc.get("updated_at").isoformat() if doc.get("updated_at") else None
                })
            
            # If vector search returns 0 results, always fallback to text search (safer approach)
            # This handles cases where: index not ready, embeddings missing, index name mismatch, etc.
            if len(results) == 0:
                if items_with_embeddings > 0:
                    print(f"⚠️  Vector search returned 0 results but {items_with_embeddings} items have embeddings.")
                    print("   This may indicate: 1) Index 'context_index' not ready/active, 2) Index name mismatch, 3) Embeddings not indexed yet.")
                else:
                    print(f"⚠️  Vector search returned 0 results: {total_items} items exist but none have embeddings.")
                    print("   Generate embeddings for items to enable vector search.")
                print("   Falling back to text search...")
                return await self._text_search_fallback(query, limit, pack_id, space, item_type)
            
            return {
                "results": results,
                "query": query,
                "limit": limit,
                "count": len(results),
                "fallback": False
            }
        except Exception as e:
            # Fallback to text search if vector search fails
            print(f"Vector search failed with error: {e}")
            print(f"Error type: {type(e).__name__}")
            import traceback
            print("Traceback:")
            traceback.print_exc()
            print("Falling back to text search...")
            return await self._text_search_fallback(query, limit, pack_id, space, item_type)
    
    async def _text_search_fallback(self, query: str, limit: int, pack_id: Optional[str] = None,
                                    space: Optional[str] = None, item_type: Optional[str] = None) -> Dict:
        """Fallback text search if vector search is unavailable"""
        search_filter = {}
        if pack_id:
            try:
                search_filter["pack_id"] = ObjectId(pack_id)
            except:
                search_filter["pack_id"] = pack_id
        if space:
            search_filter["space"] = space
        if item_type:
            search_filter["type"] = item_type
        
        # Text search on content_text
        search_filter["content_text"] = {"$regex": query, "$options": "i"}
        
        results = []
        async for item in self.db.context_items.find(search_filter).limit(limit):
            item["_id"] = str(item["_id"])
            if "content_embedding" in item:
                del item["content_embedding"]
            if "pack_id" in item and item["pack_id"]:
                item["pack_id"] = str(item["pack_id"])
            item["score"] = 0.5  # Default score for text search
            results.append(item)
        
        return {
            "results": results,
            "query": query,
            "limit": limit,
            "count": len(results),
            "fallback": True
        }

