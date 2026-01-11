"""Memory Pack Service for hackathon demo"""
import os
from typing import List, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from embeddings import generate_embeddings
from dotenv import load_dotenv

load_dotenv()


class MemoryPackService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_memory(self, memory_data: Dict) -> Dict:
        """Create a new memory pack with embedding generation"""
        # Generate embedding from title + tags + preview
        search_text = f"{memory_data['title']} {' '.join(memory_data['tags'])} {memory_data.get('previewRedacted', '')}"
        embedding = generate_embeddings(search_text)
        
        memory_doc = {
            "memory_id": memory_data.get("memory_id") or f"mem_{int(datetime.utcnow().timestamp())}",
            "title": memory_data["title"],
            "tags": memory_data["tags"],
            "priceUsd": memory_data["priceUsd"],
            "confidenceScore": memory_data.get("confidenceScore", 0.9),
            "previewRedacted": memory_data["previewRedacted"],
            "fullContent": memory_data["fullContent"],
            "embedding": embedding,
            "lastUpdated": datetime.utcnow(),
            "created_at": datetime.utcnow(),
            "status": "active"
        }
        
        result = await self.db.context_packs.insert_one(memory_doc)
        memory_doc["_id"] = str(result.inserted_id)
        
        return memory_doc
    
    async def get_memory_preview(self, memory_id: str) -> Optional[Dict]:
        """Get memory preview (without full content)"""
        memory = await self.db.context_packs.find_one(
            {"_id": memory_id},
            {"fullContent": 0, "embedding": 0}  # Exclude full content and embedding
        )
        
        if memory:
            memory["_id"] = str(memory["_id"])
            memory["memory_id"] = memory["_id"]  # Map _id to memory_id for compatibility
        return memory
    
    async def get_memory_full(self, memory_id: str, grant_id: str) -> Optional[Dict]:
        """Get full memory content (requires valid grant)"""
        # Validate grant
        from backend.services.access_grant_service import AccessGrantService
        grant_service = AccessGrantService(self.db)
        
        is_valid, grant_or_error = await grant_service.validate_grant(
            grant_id, 
            memory_id,  # memory_id is used as module_id in grants
            "demo-user"
        )
        
        if not is_valid:
            return None
        
        # Get full memory
        memory = await self.db.context_packs.find_one(
            {"_id": memory_id},
            {"embedding": 0}  # Exclude embedding
        )
        
        if memory:
            memory["_id"] = str(memory["_id"])
            memory["memory_id"] = memory["_id"]  # Map _id to memory_id for compatibility
            # Mark grant as used
            await grant_service.use_grant(grant_id)
        
        return memory
    
    async def vector_search(self, query: str, limit: int = 10) -> Dict:
        """Vector search for memory packs using Atlas Vector Search"""
        # Generate query embedding
        query_embedding = generate_embeddings(query)
        
        # Try Atlas Vector Search first
        try:
            pipeline = [
                {
                    "$vectorSearch": {
                        "index": "context_pack_vector_index",  # Atlas vector index for context_packs
                        "path": "embedding",
                        "queryVector": query_embedding,
                        "numCandidates": limit * 10,
                        "limit": limit
                    }
                },
                {
                    "$project": {
                        "_id": 1,
                        "title": 1,
                        "description": 1,
                        "tags": 1,
                        "priceUsd": {"$ifNull": ["$priceUsd", 0.02]},
                        "confidenceScore": {"$ifNull": ["$confidenceScore", 0.9]},
                        "previewRedacted": {"$ifNull": ["$previewRedacted", "$description"]},
                        "lastUpdated": {"$ifNull": ["$updated_at", "$created_at"]},
                        "score": {"$meta": "vectorSearchScore"}
                    }
                },
                {
                    "$addFields": {
                        "memory_id": "$_id"
                    }
                }
            ]
            
            cursor = self.db.context_packs.aggregate(pipeline)
            results = []
            async for doc in cursor:
                doc["_id"] = str(doc["_id"])
                results.append(doc)
            
            # If vector search returns no results, fall back to text search
            if len(results) == 0:
                print("Vector search returned 0 results, falling back to text search")
                return await self.text_search(query, limit)
            
            return {
                "results": results,
                "total": len(results),
                "query": query,
                "search_type": "vector"
            }
            
        except Exception as e:
            print(f"Vector search failed, falling back to text search: {e}")
            # Fallback to text search
            return await self.text_search(query, limit)
    
    async def text_search(self, query: str, limit: int = 10) -> Dict:
        """Fallback text search using title/tags matching"""
        query_lower = query.lower()
        query_words = query_lower.split()
        
        # Get ALL context packs and score them
        cursor = self.db.context_packs.find(
            {},
            {"fullContent": 0, "embedding": 0}
        )
        
        results = []
        async for doc in cursor:
            doc["_id"] = str(doc["_id"])
            doc["memory_id"] = doc["_id"]  # Map _id to memory_id
            doc["priceUsd"] = doc.get("priceUsd", 0.02)  # Default price
            doc["confidenceScore"] = doc.get("confidenceScore", 0.9)  # Default confidence
            doc["previewRedacted"] = doc.get("previewRedacted", doc.get("description", ""))
            doc["lastUpdated"] = doc.get("updated_at", doc.get("created_at"))
            
            # Calculate relevance score based on matches
            title_lower = doc["title"].lower()
            tags = doc.get("tags", [])
            tag_matches = sum(1 for word in query_words if word in tags)
            title_matches = sum(1 for word in query_words if word in title_lower)
            
            # Count partial matches in tags (more lenient)
            partial_tag_matches = sum(
                1 for word in query_words 
                for tag in tags 
                if word in tag.lower() or tag.lower() in word
            )
            
            # Score: title matches worth 3x, exact tag matches 2x, partial matches 1x
            doc["score"] = (title_matches * 3 + tag_matches * 2 + partial_tag_matches)
            
            # Include all memories with any relevance (even 0 to show all available)
            results.append(doc)
        
        # Sort by score (highest first), then by title
        results.sort(key=lambda x: (x.get("score", 0), x.get("title", "")), reverse=True)
        
        # Return top results based on limit
        results = results[:limit]
        
        return {
            "results": results,
            "total": len(results),
            "query": query,
            "search_type": "text"
        }
    
    async def unlock_memory(self, memory_id: str, payer: str) -> Dict:
        """Unlock a memory pack (create payment + grant)"""
        # Get memory to check price
        memory = await self.get_memory_preview(memory_id)
        if not memory:
            raise ValueError(f"Memory pack {memory_id} not found")
        
        # Create payment
        from backend.services.x402_payment_service import X402PaymentService
        payment_service = X402PaymentService(self.db)
        
        payment_result = await payment_service.create_payment(
            payer=payer,
            payee="contextvault",
            amount=memory["priceUsd"]
        )
        
        # Create access grant
        from backend.services.access_grant_service import AccessGrantService
        grant_service = AccessGrantService(self.db)
        
        grant = await grant_service.create_grant(
            module_id=memory_id,  # Use memory_id as module_id
            payment_id=payment_result["payment_id"],
            granted_to=payer,
            max_invocations=10  # Allow multiple answer generations
        )
        
        return {
            "grant_id": grant["grant_id"],
            "memory_id": memory_id,
            "expires_at": grant["expires_at"],
            "payment_id": payment_result["payment_id"],
            "receipt": payment_result["receipt"]
        }
