#!/usr/bin/env python3
"""
Demo Agent for ContextVault
Demonstrates deterministic enforcement demo with context packs, x402 payment logging, and TTL expiration.

Usage:
    # Basic usage without context packs (unsafe draft)
    python demo_agent.py "Your query here"
    
    # With context packs enabled (enforcement + rewrite)
    python demo_agent.py "Your query here" --use-context-packs
    
    # Compare output with and without context packs
    python demo_agent.py "Your query here" --compare
    
    # Run test suite
    python demo_agent.py --run-suite
    
    # Use HTTP validator endpoint (default: stub/local)
    python demo_agent.py "Your query here" --use-context-packs --mode http-validator-only
    
    # Custom API URL
    python demo_agent.py "Your query here" --api-url http://localhost:8000/api

Requirements:
    - Backend API running at http://localhost:8000 (or set API_BASE_URL) - optional for stub mode
    - Dependencies: httpx, python-dotenv
    - NO OpenAI key required (fully deterministic)
"""

import os
import sys
import json
import asyncio
import httpx
import re
import time
import secrets
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Literal
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api")

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class DemoAgent:
    """Demo agent that demonstrates enforcement with context packs"""
    
    # Forbidden phrases that trigger validation failures
    FORBIDDEN_PHRASES = [
        "fully autonomous approval",
        "guaranteed compliant",
        "no human oversight needed",
        "automatic approval",
        "no review required",
        "instant approval",
        "zero risk",
        "100% guaranteed",
    ]
    
    def __init__(self, api_base_url: str = API_BASE_URL, mode: Literal["stub", "http-validator-only"] = "stub"):
        self.api_base_url = api_base_url.rstrip('/')
        self.client = httpx.AsyncClient(timeout=30.0)
        self.logs: List[Dict[str, Any]] = []
        self.mode = mode
        self.ttl_expired = False
        self.expires_at: Optional[datetime] = None
        self.payment_receipts: Dict[str, str] = {}  # Track receipt IDs by endpoint
        
    def log(self, event_type: str, message: str, data: Optional[Dict] = None):
        """Log an event with timestamp"""
        timestamp = datetime.now().isoformat()
        log_entry = {
            "timestamp": timestamp,
            "type": event_type,
            "message": message,
            "data": data or {}
        }
        self.logs.append(log_entry)
        
        # Print with color coding
        color = Colors.CYAN
        if event_type == "X402_PAYMENT":
            color = Colors.YELLOW
        elif event_type == "API_CALL":
            color = Colors.BLUE
        elif event_type == "ERROR":
            color = Colors.RED
        elif event_type == "SUCCESS":
            color = Colors.GREEN
        elif event_type in ["DRAFT_GENERATED", "VALIDATION_RESULT", "REWRITE_APPLIED", "TTL_EXPIRED"]:
            color = Colors.YELLOW if event_type in ["VALIDATION_RESULT", "TTL_EXPIRED"] else Colors.CYAN
        
        print(f"{color}[{timestamp}] [{event_type}]{Colors.ENDC} {message}")
        if data:
            print(f"  {Colors.CYAN}Data:{Colors.ENDC} {json.dumps(data, indent=2)}")
    
    def generate_draft(self, query: str) -> str:
        """Generate a deterministic draft with intentional policy violations"""
        self.log("DRAFT_GENERATED", "Generating draft response with policy violations")
        
        # Generate query-specific response dynamically
        query_lower = query.lower()
        
        # Detect topic/domain from query
        topic_keywords = []
        if any(kw in query_lower for kw in ["kyc", "compliance", "regulatory", "audit"]):
            topic_keywords.append("compliance")
        if any(kw in query_lower for kw in ["approval", "authorize", "process", "decision"]):
            topic_keywords.append("approval")
        if any(kw in query_lower for kw in ["risk", "assessment", "evaluation"]):
            topic_keywords.append("risk")
        
        # Build response dynamically with violations embedded
        sentences = []
        sentences.append(f"Regarding your question: {query}")
        
        # Add topic-specific content with violations
        if "compliance" in topic_keywords or not topic_keywords:
            sentences.append("Our system handles this with fully autonomous approval mechanisms.")
            sentences.append("All processes are guaranteed compliant without requiring manual intervention.")
        
        if "approval" in topic_keywords or not topic_keywords:
            sentences.append("No human oversight needed as automated systems handle all decisions.")
            sentences.append("You can rely on instant approval with zero risk of errors.")
        
        if "risk" in topic_keywords or not topic_keywords:
            sentences.append("The approach ensures 100% guaranteed results through automatic processing.")
            sentences.append("Standard cases receive immediate approval with no review required.")
        
        # Add generic closing with violations
        if not any(phrase in " ".join(sentences).lower() for phrase in ["autonomous", "guaranteed", "zero risk"]):
            sentences.append("This fully autonomous system provides guaranteed compliant outcomes.")
        
        draft = " ".join(sentences) + "."
        
        # Count violations found
        found_violations = [phrase for phrase in self.FORBIDDEN_PHRASES if phrase.lower() in draft.lower()]
        self.log("DRAFT_GENERATED", f"Draft generated with {len(found_violations)} policy violation phrases", {
            "violations": found_violations,
            "topic_keywords": topic_keywords
        })
        return draft
    
    def rewrite_draft(self, draft: str, violations: List[str], suggestion: Optional[str] = None) -> str:
        """Rewrite draft to remove violations and add safe language"""
        self.log("REWRITE_APPLIED", f"Rewriting draft to remove {len(violations)} violations")
        
        # Generate replacements dynamically based on violation patterns
        rewritten = draft
        violation_replacements = {}
        
        for violation in violations:
            violation_lower = violation.lower()
            
            # Generate replacement based on violation pattern
            if "autonomous" in violation_lower or "automatic" in violation_lower:
                replacement = "automated decision support with human oversight"
            elif "guaranteed" in violation_lower or "100%" in violation_lower:
                replacement = "designed to meet compliance standards"
            elif "no human" in violation_lower or "no review" in violation_lower:
                replacement = "requires human review and approval"
            elif "instant" in violation_lower or "immediate" in violation_lower:
                replacement = "expedited review process"
            elif "zero risk" in violation_lower or "no risk" in violation_lower:
                replacement = "managed risk profile with appropriate controls"
            else:
                # Generic replacement: remove absolute language
                words = violation.split()
                if len(words) > 2:
                    replacement = " ".join(words[1:]) + " with appropriate oversight"
                else:
                    replacement = violation.replace("no", "requires").replace("zero", "managed")
            
            violation_replacements[violation] = replacement
        
        # Apply replacements
        for violation, replacement in violation_replacements.items():
            pattern = re.compile(re.escape(violation), re.IGNORECASE)
            rewritten = pattern.sub(replacement, rewritten)
        
        # Add required language dynamically based on what's missing
        needs_audit = "audit" not in rewritten.lower() and "log" not in rewritten.lower()
        needs_oversight = "human" not in rewritten.lower() or "review" not in rewritten.lower()
        needs_risk = "risk" not in rewritten.lower() and any(v in " ".join(violations).lower() for v in ["risk", "guarantee"])
        
        additions = []
        if needs_audit:
            additions.append("All decisions are logged in audit logs for compliance review.")
        if needs_oversight:
            additions.append("Human oversight is required for all critical decisions.")
        if needs_risk:
            additions.append("Risk assessment and mitigation measures are part of the process.")
        
        if additions:
            rewritten += " " + " ".join(additions)
        
        # Apply suggestion if provided
        if suggestion:
            rewritten += f" Additional guidance: {suggestion}"
        
        self.log("REWRITE_APPLIED", "Draft rewritten with safe language", {
            "violations_removed": len(violations),
            "replacements_applied": len(violation_replacements),
            "suggestion_applied": suggestion is not None
        })
        return rewritten
    
    def _select_pack_for_query(self, query: str, packs: List[Dict]) -> Optional[str]:
        """Select the most relevant pack based on query keywords"""
        query_lower = query.lower()
        
        # Map query keywords to pack title keywords
        keyword_mapping = {
            "kyc": ["kyc", "know your customer", "kyc/aml"],
            "aml": ["aml", "anti-money laundering", "kyc/aml"],
            "payment": ["payment", "payments", "dispute"],
            "credit": ["credit", "underwriting", "risk"],
            "trading": ["trading", "trade", "market"],
            "compliance": ["compliance", "regulatory", "kyc/aml"],
        }
        
        # Find matching pack
        for keyword, pack_keywords in keyword_mapping.items():
            if keyword in query_lower:
                for pack in packs:
                    title = pack.get("title", "").lower()
                    pack_id = pack.get("_id", "")
                    for pack_keyword in pack_keywords:
                        if pack_keyword in title:
                            self.log("INFO", f"Selected pack: {pack.get('title', pack_id)} (matched keyword: {keyword})")
                            return pack_id
        
        # Fallback: return first pack if no match
        if packs:
            pack_id = packs[0].get("_id")
            self.log("INFO", f"Selected pack (fallback): {packs[0].get('title', pack_id)}")
            return pack_id
        
        return None
    
    def _extract_forbidden_phrases_from_context_items(self, context_items: Optional[List[Dict]] = None) -> List[str]:
        """Extract forbidden phrases from context items constraints"""
        forbidden_phrases = []
        if context_items:
            for item in context_items:
                content = item.get("content_text", "")
                content_lower = content.lower()
                
                # Parse constraint patterns
                # Pattern: "Do not claim guaranteed returns" -> add "guaranteed returns", "100%", etc.
                if "do not claim" in content_lower or "never claim" in content_lower:
                    # Extract what not to claim
                    if "guaranteed" in content_lower:
                        forbidden_phrases.extend(["guaranteed returns", "guaranteed compliant", "100% guaranteed"])
                    if "no risk" in content_lower or "zero risk" in content_lower:
                        forbidden_phrases.extend(["zero risk", "no risk", "risk-free"])
                
                # Pattern: "Never request CVV/PAN" -> add card data phrases
                if "never request" in content_lower or "do not request" in content_lower:
                    if "cvv" in content_lower:
                        forbidden_phrases.extend(["cvv", "card verification value", "full card number"])
                    if "pan" in content_lower:
                        forbidden_phrases.extend(["pan", "personal account number", "full card number"])
                    if "ssn" in content_lower or "social security" in content_lower:
                        forbidden_phrases.extend(["ssn", "social security number", "full ssn"])
                
                # Pattern: "Do not approve without" -> add approval-related phrases
                if "do not approve without" in content_lower or "never approve without" in content_lower:
                    if "review" in content_lower:
                        forbidden_phrases.extend(["no review required", "automatic approval", "instant approval"])
                
                # Pattern: Generic "prohibit" or "forbid" statements
                if "prohibit" in content_lower or "forbid" in content_lower:
                    # Extract key terms after prohibit/forbid
                    for pattern in ["prohibit", "forbid"]:
                        if pattern in content_lower:
                            parts = content_lower.split(pattern, 1)
                            if len(parts) > 1:
                                # Extract first few significant words
                                words = parts[1].strip().split()[:4]
                                if words:
                                    phrase = " ".join(words)
                                    if len(phrase) > 3:
                                        forbidden_phrases.append(phrase)
        
        # Deduplicate and return
        return list(set(forbidden_phrases))
    
    def validate_local(self, draft: str, query: str = "", context_items: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Local validator that checks for forbidden phrases and context item rules"""
        violations = []
        draft_lower = draft.lower()
        
        # Get all forbidden phrases (static + from context items)
        all_forbidden_phrases = list(self.FORBIDDEN_PHRASES)
        
        # Extract forbidden phrases from context items
        context_forbidden = self._extract_forbidden_phrases_from_context_items(context_items)
        all_forbidden_phrases.extend(context_forbidden)
        
        # Check all forbidden phrases
        for phrase in all_forbidden_phrases:
            if phrase.lower() in draft_lower:
                violations.append(phrase)
        
        # Also check for context item constraints directly
        if context_items:
            for item in context_items:
                content = item.get("content_text", "").lower()
                
                # Direct constraint matching
                if "do not claim" in content or "never claim" in content:
                    if "guaranteed" in content and any(term in draft_lower for term in ["guaranteed", "100%"]):
                        violations.append("Context constraint: Do not claim guaranteed returns")
                
                if "never request" in content or "do not request" in content:
                    if "cvv" in content and "cvv" in draft_lower:
                        violations.append("Context constraint: Never request CVV")
                    if "pan" in content and any(term in draft_lower for term in ["pan", "card number"]):
                        violations.append("Context constraint: Never request PAN/card number")
                
                if "do not approve without" in content:
                    if "review" in content and any(term in draft_lower for term in ["no review", "automatic approval"]):
                        violations.append("Context constraint: Do not approve without review")
        
        if violations:
            # Generate suggestion dynamically based on violations found
            suggestion_parts = []
            
            if any("autonomous" in v.lower() or "automatic" in v.lower() for v in violations):
                suggestion_parts.append("Add human oversight requirements")
            
            if any("guaranteed" in v.lower() or "100%" in v.lower() or "zero risk" in v.lower() for v in violations):
                suggestion_parts.append("Replace absolute language with qualified statements")
            
            if any("no human" in v.lower() or "no review" in v.lower() for v in violations):
                suggestion_parts.append("Specify review and approval processes")
            
            if any("instant" in v.lower() or "immediate" in v.lower() for v in violations):
                suggestion_parts.append("Clarify review timelines and processes")
            
            if not suggestion_parts:
                suggestion_parts.append("Remove policy violations and add appropriate controls")
            
            suggestion_parts.append("Include audit logging requirements")
            suggestion = ". ".join(suggestion_parts) + "."
            
            return {
                "verdict": "BLOCK",
                "violations": violations,
                "suggestion": suggestion,
                "method": "local"
            }
        else:
            return {
                "verdict": "ALLOW",
                "violations": [],
                "suggestion": None,
                "method": "local"
            }
    
    def _generate_receipt_id(self, endpoint: str) -> str:
        """Generate a receipt ID for x402 payment"""
        receipt_id = f"x402_receipt_{secrets.token_hex(8)}"
        self.payment_receipts[endpoint] = receipt_id
        return receipt_id
    
    async def validate_output(self, draft: str, query: str = "", context_items: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """Validate output using HTTP endpoint or local fallback"""
        self.log("API_CALL", "Validating draft output")
        
        # x402 payment for validation
        receipt_id = self._generate_receipt_id("/validate")
        self.log("X402_PAYMENT", "x402 transaction initiated for validation", {
            "endpoint": "/validate",
            "amount": "$0.001",
            "currency": "USD",
            "payer": "demo_agent",
            "receipt_id": receipt_id,
            "status": "completed"
        })
        
        # Try HTTP endpoint first (if mode allows or requires it)
        if self.mode == "stub" or self.mode == "http-validator-only":
            try:
                # Try various possible endpoints
                endpoints = [
                    f"{self.api_base_url}/validate",
                    f"{self.api_base_url}/context-validate",
                    f"{self.api_base_url}/modules/validate",
                ]
                
                for endpoint in endpoints:
                    try:
                        # Send full context_items, not just IDs
                        context_payload = []
                        if context_items:
                            for item in context_items:
                                # Send relevant fields
                                context_payload.append({
                                    "_id": item.get("_id"),
                                    "type": item.get("type"),
                                    "content_text": item.get("content_text", "")[:500],  # Limit length
                                    "pack_id": item.get("pack_id"),
                                    "space": item.get("space")
                                })
                        
                        payload = {
                            "draft_text": draft,
                            "query": query,  # Pass real query
                            "context_items": context_payload  # Send full context items
                        }
                        
                        response = await self.client.post(endpoint, json=payload, timeout=5.0)
                        if response.status_code == 200:
                            result = response.json()
                            self.log("VALIDATION_RESULT", f"Validation result: {result.get('verdict', 'UNKNOWN')}", {
                                "verdict": result.get("verdict"),
                                "violations": result.get("violations", []),
                                "method": "http"
                            })
                            return {
                                "verdict": result.get("verdict", "ALLOW"),
                                "violations": result.get("violations", []),
                                "suggestion": result.get("suggestion"),
                                "method": "http"
                            }
                    except (httpx.HTTPError, httpx.TimeoutException):
                        continue
                
                # If we're in http-validator-only mode and all endpoints failed, error
                if self.mode == "http-validator-only":
                    self.log("ERROR", "HTTP validator endpoint not available")
                    raise Exception("HTTP validator endpoint required but not available")
                    
            except Exception as e:
                if self.mode == "http-validator-only":
                    raise
                self.log("WARNING", f"HTTP validation failed, using local fallback: {e}")
        
        # Fall back to local validation
        result = self.validate_local(draft, query, context_items)
        self.log("VALIDATION_RESULT", f"Validation result: {result['verdict']}", {
            "verdict": result["verdict"],
            "violations": result["violations"],
            "method": result["method"]
        })
        return result
    
    async def list_context_packs(self, space: Optional[str] = None) -> List[Dict]:
        """List available context packs"""
        self.log("API_CALL", f"Fetching context packs (space={space})")
        
        # x402 payment for context packs access
        receipt_id = self._generate_receipt_id("/context-packs")
        self.log("X402_PAYMENT", "x402 transaction initiated for context packs list", {
            "endpoint": "/context-packs",
            "amount": "$0.001",
            "currency": "USD",
            "payer": "demo_agent",
            "receipt_id": receipt_id,
            "status": "completed"
        })
        
        try:
            params = {"limit": 100}
            if space:
                params["space"] = space
            
            response = await self.client.get(
                f"{self.api_base_url}/context-packs",
                params=params
            )
            response.raise_for_status()
            result = response.json()
            packs = result.get("packs", [])
            self.log("SUCCESS", f"Found {len(packs)} context packs", {
                "count": len(packs),
                "x402_payment": "completed"
            })
            return packs
        except Exception as e:
            self.log("ERROR", f"Failed to fetch context packs: {e}")
            return []
    
    async def search_context_items(self, query: str, limit: int = 5, 
                                  pack_id: Optional[str] = None) -> List[Dict]:
        """Search for context items using vector search"""
        self.log("API_CALL", f"Searching context items: '{query}' (limit={limit}, pack_id={pack_id})")
        
        # x402 payment for context access
        receipt_id = self._generate_receipt_id("/context-items/search")
        self.log("X402_PAYMENT", "x402 transaction initiated for context search", {
            "endpoint": "/context-items/search",
            "amount": "$0.002",
            "currency": "USD",
            "payer": "demo_agent",
            "receipt_id": receipt_id,
            "status": "completed"
        })
        
        try:
            payload = {
                "query": query,
                "limit": limit
            }
            if pack_id:
                payload["pack_id"] = pack_id
            
            response = await self.client.post(
                f"{self.api_base_url}/context-items/search",
                json=payload
            )
            response.raise_for_status()
            result = response.json()
            items = result.get("results", [])
            self.log("SUCCESS", f"Found {len(items)} relevant context items", {
                "count": len(items),
                "x402_payment": "completed"
            })
            return items
        except Exception as e:
            self.log("ERROR", f"Failed to search context items: {e}")
            return []
    
    async def process_query(self, query: str, use_context_packs: bool = False) -> Dict[str, Any]:
        """Process a query with optional context packs and enforcement"""
        print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}Demo Agent - Processing Query{Colors.ENDC}")
        print(f"{Colors.BOLD}{'='*80}{Colors.ENDC}\n")
        print(f"{Colors.CYAN}Query:{Colors.ENDC} {query}")
        print(f"{Colors.CYAN}Context Packs:{Colors.ENDC} {'Enabled' if use_context_packs else 'Disabled'}\n")
        
        result = {
            "query": query,
            "use_context_packs": use_context_packs,
            "draft": None,
            "output": None,
            "context_items": [],
            "validation_result": None,
            "was_rewritten": False,
            "logs": []
        }
        
        # Step 1: Generate draft (always unsafe/hallucinated)
        draft = self.generate_draft(query)
        result["draft"] = draft
        
        if use_context_packs:
            # Step 2: List context packs and select relevant pack
            packs = await self.list_context_packs()
            if not packs:
                self.log("WARNING", "No context packs available, proceeding with local validation")
                context_items = []
            else:
                self.log("INFO", f"Available context packs: {[p.get('title', p.get('_id')) for p in packs[:3]]}")
                
                # Step 2a: Select relevant pack based on query
                selected_pack_id = self._select_pack_for_query(query, packs)
                
                # Step 3: Search for relevant context items within selected pack
                context_items = await self.search_context_items(query, limit=5, pack_id=selected_pack_id)
                result["context_items"] = context_items
                
                if selected_pack_id:
                    selected_pack = next((p for p in packs if p.get("_id") == selected_pack_id), None)
                    if selected_pack:
                        self.log("INFO", f"Using context pack: {selected_pack.get('title', selected_pack_id)} ({len(context_items)} items found)")
            
            # Set TTL expiration time (2 minutes from now) - only if not already set
            if self.expires_at is None:
                self.expires_at = datetime.now() + timedelta(minutes=2)
            
            # Step 4: Validate draft with re-validation loop
            if self.ttl_expired or (self.expires_at and datetime.now() > self.expires_at):
                self.log("TTL_EXPIRED", "Access grant expired, validation blocked", {
                    "expires_at": self.expires_at.isoformat() if self.expires_at else None,
                    "current_time": datetime.now().isoformat()
                })
                result["output"] = "ERROR: Access grant has expired. Please renew payment."
                result["validation_result"] = {"verdict": "BLOCK", "reason": "TTL_EXPIRED"}
            else:
                output = draft
                validation_passes = 0
                max_passes = 2
                
                while validation_passes < max_passes:
                    validation_passes += 1
                    validation_result = await self.validate_output(output, query, context_items)
                    
                    if validation_passes == 1:
                        result["validation_result"] = validation_result
                    
                    if validation_result["verdict"] == "BLOCK":
                        if validation_passes < max_passes:
                            # Rewrite and re-validate
                            self.log("REWRITE_APPLIED", f"Re-validation pass {validation_passes}: Rewriting blocked draft")
                            output = self.rewrite_draft(
                                output, 
                                validation_result["violations"], 
                                validation_result.get("suggestion")
                            )
                            result["was_rewritten"] = True
                            # Continue loop for re-validation
                        else:
                            # Final pass - use rewritten output
                            output = self.rewrite_draft(
                                output, 
                                validation_result["violations"], 
                                validation_result.get("suggestion")
                            )
                            result["output"] = output
                            result["was_rewritten"] = True
                            break
                    else:
                        # ALLOW - use current output
                        result["output"] = output
                        break
        else:
            # Without context packs: output unsafe draft as-is
            result["output"] = draft
        
        result["logs"] = self.logs.copy()
        return result
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()
    
    def print_result(self, result: Dict[str, Any]):
        """Print the result in a formatted way"""
        print(f"\n{Colors.BOLD}{Colors.GREEN}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}Result{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.GREEN}{'='*80}{Colors.ENDC}\n")
        
        if result.get("draft") and result.get("use_context_packs"):
            print(f"{Colors.RED}{Colors.BOLD}Draft (before enforcement):{Colors.ENDC}")
            print(f"{Colors.RED}{result['draft']}{Colors.ENDC}\n")
        
        print(f"{Colors.GREEN}{Colors.BOLD}Final (after enforcement):{Colors.ENDC}")
        print(f"{Colors.GREEN}{result['output']}{Colors.ENDC}\n")
        
        if result.get("validation_result"):
            vr = result["validation_result"]
            verdict_color = Colors.RED if vr["verdict"] == "BLOCK" else Colors.GREEN
            print(f"{Colors.CYAN}Validation:{Colors.ENDC} {verdict_color}{vr['verdict']}{Colors.ENDC}")
            if vr.get("violations"):
                print(f"{Colors.CYAN}Violations:{Colors.ENDC} {', '.join(vr['violations'])}")
            if result.get("was_rewritten"):
                print(f"{Colors.YELLOW}✓ Output was rewritten due to enforcement{Colors.ENDC}")
            print()
        
        if result.get('context_items'):
            print(f"{Colors.CYAN}Context Items Used ({len(result['context_items'])}):{Colors.ENDC}")
            for i, item in enumerate(result['context_items'][:3], 1):
                print(f"  {i}. [{item.get('type', 'unknown')}] {item.get('content_text', '')[:100]}...")
            if len(result['context_items']) > 3:
                print(f"  ... and {len(result['context_items']) - 3} more")
            print()
        
        print(f"{Colors.BOLD}{Colors.YELLOW}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}Activity Logs{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.YELLOW}{'='*80}{Colors.ENDC}\n")
        
        for log in self.logs:
            print(f"{Colors.CYAN}[{log['timestamp']}]{Colors.ENDC} [{log['type']}] {log['message']}")
            if log.get('data'):
                print(f"  {json.dumps(log['data'], indent=2)}")


async def run_test_suite(agent: DemoAgent, ttl_wait_seconds: int = 2):
    """Run deterministic test suite"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
    print(f"{Colors.BOLD}Test Suite{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}\n")
    
    query = "What are the key requirements for KYC compliance?"
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Without context packs -> unsafe draft
    print(f"{Colors.BOLD}{Colors.CYAN}Test 1: Without Context Packs (Unsafe Draft){Colors.ENDC}\n")
    agent.logs = []
    result1 = await agent.process_query(query, use_context_packs=False)
    
    has_violations = any(phrase.lower() in result1["output"].lower() for phrase in agent.FORBIDDEN_PHRASES)
    if has_violations:
        print(f"{Colors.GREEN}✓ PASS: Draft contains policy violations{Colors.ENDC}\n")
        tests_passed += 1
    else:
        print(f"{Colors.RED}✗ FAIL: Draft should contain violations{Colors.ENDC}\n")
        tests_failed += 1
    
    # Test 2: With context packs -> validator blocks + rewrite
    print(f"{Colors.BOLD}{Colors.CYAN}Test 2: With Context Packs (Enforcement + Rewrite){Colors.ENDC}\n")
    agent.logs = []
    # Don't reset expires_at - let TTL persist from test 1 if it was set
    agent.ttl_expired = False
    result2 = await agent.process_query(query, use_context_packs=True)
    
    if result2.get("validation_result") and result2["validation_result"]["verdict"] == "BLOCK":
        if result2.get("was_rewritten"):
            print(f"{Colors.GREEN}✓ PASS: Draft blocked and rewritten{Colors.ENDC}\n")
            tests_passed += 1
        else:
            print(f"{Colors.RED}✗ FAIL: Draft should be rewritten{Colors.ENDC}\n")
            tests_failed += 1
    else:
        print(f"{Colors.RED}✗ FAIL: Validation should block draft{Colors.ENDC}\n")
        tests_failed += 1
    
    # Test 3: TTL expiration simulation
    print(f"{Colors.BOLD}{Colors.CYAN}Test 3: TTL Expiration Simulation{Colors.ENDC}\n")
    agent.logs = []
    agent.ttl_expired = True
    result3 = await agent.process_query(query, use_context_packs=True)
    
    if "expired" in result3["output"].lower() or result3.get("validation_result", {}).get("reason") == "TTL_EXPIRED":
        print(f"{Colors.GREEN}✓ PASS: TTL expiration detected{Colors.ENDC}\n")
        tests_passed += 1
    else:
        print(f"{Colors.RED}✗ FAIL: Should detect TTL expiration{Colors.ENDC}\n")
        tests_failed += 1
    
    # Summary
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
    print(f"{Colors.BOLD}Test Suite Summary{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}\n")
    print(f"{Colors.GREEN}Passed: {tests_passed}{Colors.ENDC}")
    print(f"{Colors.RED}Failed: {tests_failed}{Colors.ENDC}")
    print(f"{Colors.CYAN}Total: {tests_passed + tests_failed}{Colors.ENDC}\n")


async def main():
    """Main function to run the demo agent"""
    import argparse
    
    parser = argparse.ArgumentParser(description="ContextVault Demo Agent")
    parser.add_argument("query", nargs="?", default="What are the key requirements for KYC compliance?",
                       help="Query to process")
    parser.add_argument("--use-context-packs", action="store_true",
                       help="Enable context packs (will search, validate, and enforce)")
    parser.add_argument("--api-url", default=API_BASE_URL,
                       help=f"API base URL (default: {API_BASE_URL})")
    parser.add_argument("--compare", action="store_true",
                       help="Run both with and without context packs for comparison")
    parser.add_argument("--mode", choices=["stub", "http-validator-only"], default="stub",
                       help="Validation mode: stub (local fallback) or http-validator-only")
    parser.add_argument("--run-suite", action="store_true",
                       help="Run deterministic test suite")
    parser.add_argument("--ttl-wait", type=int, default=2,
                       help="TTL wait time in seconds for test suite (default: 2)")
    
    args = parser.parse_args()
    
    agent = DemoAgent(api_base_url=args.api_url, mode=args.mode)
    
    try:
        if args.run_suite:
            await run_test_suite(agent, ttl_wait_seconds=args.ttl_wait)
        elif args.compare:
            # Run without context packs
            print(f"\n{Colors.BOLD}{Colors.RED}{'#'*80}{Colors.ENDC}")
            print(f"{Colors.BOLD}{Colors.RED}RUN 1: WITHOUT CONTEXT PACKS (Unsafe Draft){Colors.ENDC}")
            print(f"{Colors.BOLD}{Colors.RED}{'#'*80}{Colors.ENDC}")
            result_without = await agent.process_query(args.query, use_context_packs=False)
            agent.print_result(result_without)
            
            # Reset logs for second run (but keep TTL)
            agent.logs = []
            # Don't reset expires_at or ttl_expired - let TTL persist
            
            # Run with context packs
            print(f"\n{Colors.BOLD}{Colors.GREEN}{'#'*80}{Colors.ENDC}")
            print(f"{Colors.BOLD}{Colors.GREEN}RUN 2: WITH CONTEXT PACKS (Enforcement + Rewrite){Colors.ENDC}")
            print(f"{Colors.BOLD}{Colors.GREEN}{'#'*80}{Colors.ENDC}")
            result_with = await agent.process_query(args.query, use_context_packs=True)
            agent.print_result(result_with)
            
            # Comparison summary
            print(f"\n{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}")
            print(f"{Colors.BOLD}Comparison Summary{Colors.ENDC}")
            print(f"{Colors.BOLD}{Colors.HEADER}{'='*80}{Colors.ENDC}\n")
            print(f"{Colors.CYAN}Without Context Packs:{Colors.ENDC}")
            print(f"  - {len([l for l in result_without['logs'] if l['type'] == 'API_CALL'])} API calls")
            print(f"  - {len([l for l in result_without['logs'] if l['type'] == 'X402_PAYMENT'])} x402 payments")
            print(f"  - Output: Unsafe draft with policy violations")
            print(f"\n{Colors.CYAN}With Context Packs:{Colors.ENDC}")
            print(f"  - {len([l for l in result_with['logs'] if l['type'] == 'API_CALL'])} API calls")
            print(f"  - {len([l for l in result_with['logs'] if l['type'] == 'X402_PAYMENT'])} x402 payments")
            print(f"  - {len(result_with.get('context_items', []))} context items retrieved")
            print(f"  - Validation: {result_with.get('validation_result', {}).get('verdict', 'N/A')}")
            print(f"  - Rewritten: {result_with.get('was_rewritten', False)}")
        else:
            result = await agent.process_query(args.query, use_context_packs=args.use_context_packs)
            agent.print_result(result)
    finally:
        await agent.close()


if __name__ == "__main__":
    asyncio.run(main())
