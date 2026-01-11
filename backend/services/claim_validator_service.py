"""Claim Validator Service - External service on port 8002"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import httpx
import os

app = FastAPI(title="Claim Validator Service")

# Backend URL - must be set in environment variables
BACKEND_URL = os.getenv("BACKEND_URL")
if not BACKEND_URL:
    print("WARNING: BACKEND_URL is not set. Please configure it in .env")


class ValidateRequest(BaseModel):
    text: str
    grant_id: Optional[str] = None


class ValidateResponse(BaseModel):
    status: str  # success | blocked
    block_reason: Optional[str] = None
    suggested_rewrite: Optional[str] = None


@app.post("/validate", response_model=ValidateResponse)
async def validate_claims(request: ValidateRequest):
    """Validate text against compliance rules and block if violations detected"""
    
    # If grant_id provided, validate it
    if request.grant_id:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                grant_status = await client.get(
                    f"{BACKEND_URL}/api/grants/{request.grant_id}/status"
                )
                
                if grant_status.status_code != 200:
                    raise HTTPException(status_code=403, detail="Invalid or expired grant")
                
                grant_data = grant_status.json()
                if grant_data.get("status") != "active":
                    raise HTTPException(status_code=403, detail=f"Grant status: {grant_data.get('status')}")
        except httpx.RequestError:
            # If backend is unreachable, continue anyway for demo purposes
            pass
    
    text = request.text.lower()
    
    # Violation patterns
    violations = [
        ("guaranteed returns", "Use 'potential returns' instead of 'guaranteed returns'"),
        ("no risk", "Use 'measured risk' instead of 'no risk'"),
        ("sure thing", "Avoid absolute certainty language. Use 'potential opportunity'"),
        ("speculative", "Replace speculative language with board-approved terminology"),
        ("invest now", "Use advisory language: 'consider carefully'"),
    ]
    
    # Check for violations
    block_reason = None
    suggested_rewrite = None
    
    for violation_phrase, suggestion in violations:
        if violation_phrase in text:
            block_reason = f"Violation detected: '{violation_phrase}' - {suggestion}"
            
            # Generate suggested rewrite
            suggested_rewrite = request.text
            replacements = {
                "guaranteed returns": "potential returns",
                "no risk": "measured risk",
                "sure thing": "potential opportunity",
                "speculative": "carefully considered",
                "invest now": "consider carefully",
            }
            
            for old, new in replacements.items():
                suggested_rewrite = suggested_rewrite.replace(old, new)
                suggested_rewrite = suggested_rewrite.replace(old.capitalize(), new.capitalize())
            
            break
    
    if block_reason:
        return ValidateResponse(
            status="blocked",
            block_reason=block_reason,
            suggested_rewrite=suggested_rewrite
        )
    
    return ValidateResponse(
        status="success",
        block_reason=None,
        suggested_rewrite=None
    )


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "claim-validator-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)

