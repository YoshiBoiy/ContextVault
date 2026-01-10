"""Orchestrator Service for chaining modules"""
import time
import secrets
import httpx
from typing import List, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from .x402_payment_service import X402PaymentService
from .access_grant_service import AccessGrantService
from .module_registry_service import ModuleRegistryService


class OrchestratorService:
    def __init__(self, db: AsyncIOMotorDatabase, payment_service: X402PaymentService, 
                 grant_service: AccessGrantService, module_service: ModuleRegistryService):
        self.db = db
        self.payment_service = payment_service
        self.grant_service = grant_service
        self.module_service = module_service
    
    def _generate_draft(self, prompt: str) -> str:
        """Generate a draft response (stub or simple LLM call)"""
        # Stub implementation - can be replaced with actual LLM call
        return f"[DRAFT] Based on your request: {prompt}. This is a preliminary draft that will be processed by context modules for compliance and validation."
    
    async def _invoke_module(self, module_id: str, grant_id: str, input_text: str, 
                            invoked_by: str = "orchestrator") -> Dict:
        """Invoke a module service with a grant"""
        # Get module details
        module = await self.module_service.get_module(module_id)
        if not module:
            return {
                "output": None,
                "status": "error",
                "block_reason": f"Module {module_id} not found",
                "execution_time_ms": 0
            }
        
        start_time = time.time()
        
        try:
            # Make HTTP call to module service
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    module["endpoint"],
                    json={
                        "input": input_text,
                        "grant_id": grant_id
                    },
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    execution_time = int((time.time() - start_time) * 1000)
                    
                    # Log usage event
                    await self._log_usage_event(
                        module_id=module_id,
                        grant_id=grant_id,
                        invoked_by=invoked_by,
                        input_text=input_text,
                        output=result.get("output", ""),
                        status=result.get("status", "success"),
                        block_reason=result.get("block_reason"),
                        suggested_rewrite=result.get("suggested_rewrite"),
                        execution_time_ms=execution_time
                    )
                    
                    return {
                        "output": result.get("output"),
                        "status": result.get("status", "success"),
                        "block_reason": result.get("block_reason"),
                        "suggested_rewrite": result.get("suggested_rewrite"),
                        "execution_time_ms": execution_time
                    }
                else:
                    return {
                        "output": None,
                        "status": "error",
                        "block_reason": f"Module returned status {response.status_code}",
                        "execution_time_ms": int((time.time() - start_time) * 1000)
                    }
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            return {
                "output": None,
                "status": "error",
                "block_reason": str(e),
                "execution_time_ms": execution_time
            }
    
    async def orchestrate(self, prompt: str, modules: List[str], payer: str = "user_123", 
                         headers: Optional[Dict[str, str]] = None) -> Dict:
        """Run full orchestration chain: draft → modules → output
        
        Note: Initial payment is handled by x402 middleware. This method validates the receipt
        and uses it for the first module. Subsequent module-to-module payments are tracked internally
        for accounting purposes (not real payments since middleware already handled access).
        """
        orchestration_id = f"orch_{secrets.token_hex(8)}"
        start_time = time.time()
        
        # Generate draft
        draft = self._generate_draft(prompt)
        
        stages = []
        payment_chain = []
        current_input = draft
        total_cost = 0.0
        initial_payment = None
        payment_doc = None  # Track current payment document for chaining
        
        # Extract and validate x402 receipt from headers (if provided)
        if headers:
            try:
                initial_payment = await self.payment_service.get_or_validate_payment_from_headers(
                    headers=headers,
                    payer=payer,
                    payee=f"orchestrate:{orchestration_id}"
                )
                if initial_payment:
                    payment_chain.append(initial_payment["payment_id"])
                    total_cost = initial_payment.get("amount", 0.0)
                    payment_doc = initial_payment  # Set for chaining
            except Exception as e:
                print(f"Warning: Could not validate x402 receipt from headers: {e}")
                # Continue without receipt for testing/development
                # Will create internal tracking for all modules
        
        # Process each module in sequence
        for i, module_id in enumerate(modules):
            # Get module details
            module = await self.module_service.get_module(module_id)
            if not module:
                stages.append({
                    "module": module_id,
                    "output": None,
                    "status": "error",
                    "block_reason": "Module not found",
                    "execution_time_ms": 0
                })
                continue
            
            # For first module: use initial payment receipt or create internal tracking
            # For subsequent modules: create internal tracking for chained payments (accounting only)
            if i == 0 and initial_payment:
                # Use validated receipt from middleware for first module
                payment_id = initial_payment["payment_id"]
                payment_doc = initial_payment  # Ensure payment_doc is set
                payment_chain.append(payment_id)
                total_cost = initial_payment.get("amount", 0.0)
            else:
                # Create internal tracking record for chained payments (not real payments)
                # These are for accounting/tracking purposes only
                current_payer = payer if i == 0 else f"module:{modules[i-1]}"
                parent_obj_id = None
                
                # Get parent payment _id if chained
                if i > 0 and payment_doc:
                    if isinstance(payment_doc.get("_id"), str):
                        try:
                            parent_obj_id = ObjectId(payment_doc["_id"])
                        except:
                            pass
                    elif payment_doc.get("_id"):
                        parent_obj_id = payment_doc["_id"]
                
                # Create internal payment tracking (not a real payment - middleware already handled access)
                internal_payment_doc = {
                    "payment_id": f"internal_{secrets.token_hex(12)}",
                    "payer": current_payer,
                    "payee": f"module:{module_id}",
                    "amount": module["price_per_call"],
                    "currency": "USD",
                    "status": "internal",  # Mark as internal tracking
                    "receipt": {
                        "x402_tx_hash": f"internal_{secrets.token_hex(16)}",
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "payer_address": f"internal:{current_payer}",
                        "payee_address": f"internal:module:{module_id}",
                        "amount": str(module["price_per_call"]),
                        "currency": "USD",
                        "network": "internal",
                        "mock": True,
                        "internal": True  # Mark as internal
                    },
                    "parent_payment_id": parent_obj_id,
                    "payment_chain": [],
                    "created_at": datetime.utcnow(),
                    "internal": True  # Mark as internal tracking
                }
                
                # Store internal payment for tracking
                result = await self.db.payments.insert_one(internal_payment_doc)
                internal_payment_doc["_id"] = result.inserted_id
                
                # Link to parent if chained
                if parent_obj_id:
                    await self.payment_service.link_payment_to_parent(
                        payment_id=internal_payment_doc["payment_id"],
                        parent_payment_id=str(parent_obj_id)
                    )
                
                payment_id = internal_payment_doc["payment_id"]
                payment_doc = internal_payment_doc
                payment_chain.append(payment_id)
                total_cost += module["price_per_call"]
            
            # Create grant linked to payment (real or internal)
            # Use _id from payment_doc, or payment_id as fallback
            payment_ref_id = None
            if payment_doc and payment_doc.get("_id"):
                payment_ref_id = str(payment_doc["_id"]) if isinstance(payment_doc["_id"], ObjectId) else payment_doc["_id"]
            else:
                # Try to find payment document by payment_id
                found_payment = await self.db.payments.find_one({"payment_id": payment_id})
                if found_payment:
                    payment_ref_id = str(found_payment["_id"])
            
            grant = await self.grant_service.create_grant(
                module_id=module_id,
                payment_id=payment_ref_id or payment_id,
                granted_to=payer if i == 0 else f"module:{modules[i-1]}",
                max_invocations=1
            )
            
            grant_id = grant["grant_id"]
            
            # Invoke module
            result = await self._invoke_module(
                module_id=module_id,
                grant_id=grant_id,
                input_text=current_input,
                invoked_by="orchestrator" if i == 0 else f"module:{modules[i-1]}"
            )
            
            # Use grant (increment invocation count)
            try:
                await self.grant_service.use_grant(grant_id)
            except:
                pass  # Continue even if grant usage fails
            
            # Update quality signals
            success = result["status"] == "success"
            try:
                await self.module_service.update_quality_signals(module_id, success)
            except:
                pass  # Continue even if quality signal update fails
            
            # If blocked, apply suggested rewrite
            if result["status"] == "blocked" and result.get("suggested_rewrite"):
                current_input = result["suggested_rewrite"]
                result["output"] = result["suggested_rewrite"]
            elif result["output"]:
                current_input = result["output"]
            
            # If error, stop processing
            if result["status"] == "error":
                break
            
            stages.append({
                "module": module_id,
                "output": result.get("output"),
                "payment_id": payment_id,
                "status": result["status"],
                "block_reason": result.get("block_reason"),
                "suggested_rewrite": result.get("suggested_rewrite"),
                "execution_time_ms": result.get("execution_time_ms", 0)
            })
            
            # Update payment_doc for next iteration (for chaining)
            # Ensure we have the full document from DB
            if payment_doc and not payment_doc.get("_id"):
                # Fetch from DB to get _id
                payment_doc = await self.db.payments.find_one({"payment_id": payment_id})
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        final_output = current_input
        
        return {
            "orchestration_id": orchestration_id,
            "draft": draft,
            "stages": stages,
            "final_output": final_output,
            "payment_chain": payment_chain,
            "total_cost": total_cost,
            "execution_time_ms": execution_time_ms
        }
    
    async def _log_usage_event(self, module_id: str, grant_id: str, invoked_by: str,
                               input_text: str, output: str, status: str,
                               block_reason: Optional[str], suggested_rewrite: Optional[str],
                               execution_time_ms: int):
        """Log usage event to MongoDB"""
        event_id = f"evt_{secrets.token_hex(8)}"
        
        # Get payment_id from grant
        grant = await self.db.access_grants.find_one({"grant_id": grant_id})
        payment_id = str(grant["payment_id"]) if grant and grant.get("payment_id") else None
        
        # Get payment chain
        payment_chain = []
        if payment_id:
            payment = await self.db.payments.find_one({"_id": grant["payment_id"]})
            if payment:
                payment_chain = [str(p) for p in payment.get("payment_chain", [])]
        
        event_doc = {
            "event_id": event_id,
            "module_id": module_id,
            "grant_id": grant_id,
            "payment_id": payment_id,
            "invoked_by": invoked_by,
            "input_prompt": input_text[:500],  # Truncate for storage
            "output": output[:1000] if output else None,
            "status": status,
            "block_reason": block_reason,
            "suggested_rewrite": suggested_rewrite,
            "execution_time_ms": execution_time_ms,
            "payment_chain": payment_chain,
            "created_at": datetime.utcnow()
        }
        
        await self.db.usage_events.insert_one(event_doc)

