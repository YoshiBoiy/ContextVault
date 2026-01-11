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
    
    async def orchestrate(self, prompt: str, modules: List[str], payer: str = "user_123") -> Dict:
        """Run full orchestration chain: draft → modules → output"""
        orchestration_id = f"orch_{secrets.token_hex(8)}"
        start_time = time.time()
        
        # Generate draft
        draft = self._generate_draft(prompt)
        
        stages = []
        payment_chain = []
        current_input = draft
        total_cost = 0.0
        
        # Process each module in sequence
        for i, module_id in enumerate(modules):
            # Create payment and grant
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
            
            # Determine payer (user for first module, previous module for chained)
            if i == 0:
                current_payer = payer
                parent_payment_doc = None
            else:
                current_payer = f"module:{modules[i-1]}"
                # Get parent payment document by payment_id
                if payment_chain:
                    parent_payment = await self.db.payments.find_one({"payment_id": payment_chain[-1]})
                    parent_payment_doc = parent_payment
                else:
                    parent_payment_doc = None
            
            # Create payment
            if parent_payment_doc and parent_payment_doc.get("_id"):
                payment = await self.payment_service.create_chained_payment(
                    payer=current_payer,
                    payee=f"module:{module_id}",
                    amount=module["price_per_call"],
                    parent_payment_id=str(parent_payment_doc["_id"])
                )
            else:
                payment = await self.payment_service.create_payment(
                    payer=current_payer,
                    payee=f"module:{module_id}",
                    amount=module["price_per_call"]
                )
            
            payment_id = payment["payment_id"]
            payment_chain.append(payment_id)
            total_cost += module["price_per_call"]
            
            # Create grant - use _id from payment document
            payment_doc = await self.db.payments.find_one({"payment_id": payment_id})
            grant = await self.grant_service.create_grant(
                module_id=module_id,
                payment_id=str(payment_doc["_id"]) if payment_doc else payment.get("_id", payment_id),
                granted_to=current_payer if i == 0 else f"module:{modules[i-1]}"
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
            
            # Stop if error occurred
            if result["status"] == "error":
                break
        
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

