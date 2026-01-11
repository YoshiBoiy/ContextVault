"""Module Registry Service with vector search"""
import os
from typing import List, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from embeddings import generate_embeddings
from dotenv import load_dotenv

load_dotenv()


class ModuleRegistryService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_module(self, module_data: Dict) -> Dict:
        """Create a new module with embedding generation"""
        # Generate embedding from name + description
        search_text = f"{module_data['name']} {module_data['description']}"
        embedding = generate_embeddings(search_text)
        
        module_doc = {
            **module_data,
            "embedding": embedding,
            "quality_signals": {
                "avg_rating": 0.0,
                "total_uses": 0,
                "success_rate": 0.0,
                "last_updated": datetime.utcnow()
            },
            "status": "active",
            "version": 1,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await self.db.modules.insert_one(module_doc)
        module_doc["_id"] = str(result.inserted_id)
        
        return module_doc
    
    async def get_module(self, module_id: str) -> Optional[Dict]:
        """Get module by module_id"""
        module = await self.db.modules.find_one({"module_id": module_id, "status": "active"})
        if module:
            module["_id"] = str(module["_id"])
        return module
    
    async def list_modules(self, page: int = 1, limit: int = 20, category: Optional[str] = None, sort: str = "rating") -> Dict:
        """List modules with pagination and filtering"""
        skip = (page - 1) * limit
        query = {"status": "active"}
        
        if category:
            query["category"] = category
        
        # Sort options
        sort_options = {
            "rating": [("quality_signals.avg_rating", -1), ("quality_signals.success_rate", -1)],
            "price": [("price_per_call", 1)],
            "recency": [("updated_at", -1)]
        }
        sort_dict = sort_options.get(sort, sort_options["rating"])
        
        cursor = self.db.modules.find(query).sort(sort_dict).skip(skip).limit(limit)
        
        modules = []
        async for module in cursor:
            module["_id"] = str(module["_id"])
            modules.append(module)
        
        total = await self.db.modules.count_documents(query)
        
        return {
            "modules": modules,
            "total": total,
            "page": page,
            "limit": limit
        }
    
    async def vector_search(self, query: str, limit: int = 10) -> Dict:
        """Vector search for modules using Atlas Vector Search"""
        # Generate query embedding
        query_embedding = generate_embeddings(query)
        
        # Atlas Vector Search aggregation pipeline
        # Note: For context_items, use the context_items vector index
        # For modules, use module_vector_index
        pipeline = [
            {
                "$vectorSearch": {
                    "index": "module_vector_index",  # Must match Atlas index name for modules
                    "path": "embedding",
                    "queryVector": query_embedding,
                    "numCandidates": min(limit * 10, 10000),  # Cap at 10k for performance
                    "limit": limit
                }
            },
            {
                "$project": {
                    "module_id": 1,
                    "name": 1,
                    "description": 1,
                    "price_per_call": 1,
                    "quality_signals": 1,
                    "category": 1,
                    "tags": 1,
                    "score": {"$meta": "vectorSearchScore"}
                }
            }
        ]
        
        try:
            results = []
            async for doc in self.db.modules.aggregate(pipeline):
                doc["_id"] = str(doc.get("_id", ""))
                results.append({
                    "module_id": doc.get("module_id"),
                    "name": doc.get("name"),
                    "description": doc.get("description"),
                    "score": doc.get("score", 0.0),
                    "price_per_call": doc.get("price_per_call"),
                    "quality_signals": doc.get("quality_signals", {}),
                    "category": doc.get("category"),
                    "tags": doc.get("tags", [])
                })
            
            return {
                "results": results,
                "query_embedding": query_embedding[:10]  # Return first 10 dims for preview
            }
        except Exception as e:
            # Fallback to text search if vector search fails
            print(f"Vector search failed, falling back to text search: {e}")
            return await self._text_search_fallback(query, limit)
    
    async def _text_search_fallback(self, query: str, limit: int) -> Dict:
        """Fallback text search if vector search is unavailable"""
        # Simple text matching on name and description
        results = []
        async for module in self.db.modules.find({
            "status": "active",
            "$or": [
                {"name": {"$regex": query, "$options": "i"}},
                {"description": {"$regex": query, "$options": "i"}},
                {"tags": {"$in": [query]}}
            ]
        }).limit(limit):
            module["_id"] = str(module["_id"])
            results.append({
                "module_id": module.get("module_id"),
                "name": module.get("name"),
                "description": module.get("description"),
                "score": 0.5,  # Default score for text search
                "price_per_call": module.get("price_per_call"),
                "quality_signals": module.get("quality_signals", {}),
                "category": module.get("category"),
                "tags": module.get("tags", [])
            })
        
        return {
            "results": results,
            "query_embedding": None
        }
    
    async def update_quality_signals(self, module_id: str, success: bool):
        """Update quality signals after module invocation"""
        module = await self.db.modules.find_one({"module_id": module_id})
        if not module:
            return
        
        signals = module.get("quality_signals", {})
        total_uses = signals.get("total_uses", 0) + 1
        success_count = int(signals.get("success_rate", 0.0) * (total_uses - 1)) + (1 if success else 0)
        success_rate = success_count / total_uses
        
        await self.db.modules.update_one(
            {"module_id": module_id},
            {
                "$set": {
                    "quality_signals.total_uses": total_uses,
                    "quality_signals.success_rate": success_rate,
                    "quality_signals.last_updated": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )

