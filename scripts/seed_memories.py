"""Seed demo memory packs for hackathon"""
import os
import sys
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.memory_pack_service import MemoryPackService

load_dotenv()


DEMO_MEMORIES = [
    {
        "memory_id": "fintech-compliance-guide-v1",
        "title": "Fintech Compliance & Board-Safe Communication Guide",
        "tags": ["fintech", "compliance", "board-safe", "regulatory", "AI"],
        "priceUsd": 0.03,
        "confidenceScore": 0.95,
        "previewRedacted": """This comprehensive guide covers compliance requirements for AI and fintech communications. 
It includes approved terminology, regulatory constraints, and [REDACTED - 47 specific compliance rules]. 
Essential for board presentations and public communications about AI in financial services. 
Contains [REDACTED] approved phrases and [REDACTED] critical "do not" rules.""",
        "fullContent": {
            "summary": "Comprehensive guidelines for creating board-safe, regulatory-compliant communications about AI agents and automation in fintech. Covers SEC, FINRA, and international regulatory frameworks.",
            "facts": [
                "AI agents in fintech must comply with SEC Regulation Best Interest (Reg BI) when providing investment advice",
                "FINRA Rule 2210 requires all communications to be fair, balanced, and not misleading",
                "Stablecoins and crypto-related AI tools face additional scrutiny from FinCEN and state regulators",
                "Board presentations must include risk disclosures and avoid performance guarantees",
                "AI decision-making systems require explainability and audit trails under proposed EU AI Act",
                "Customer data handling by AI agents must comply with GDPR, CCPA, and financial privacy regulations"
            ],
            "doNotRules": [
                "Never claim 'guaranteed returns' or 'risk-free' outcomes - this violates SEC and FINRA rules",
                "Avoid using 'AI will replace human judgment' - regulators require human oversight",
                "Don't promise specific investment performance or use hypothetical results without proper disclaimers",
                "Never state 'fully automated' without disclosing the extent of human intervention",
                "Avoid 'this AI is unbiased' - all systems have limitations that must be disclosed"
            ],
            "approvedPhrases": [
                "subject to regulatory oversight",
                "with appropriate risk controls",
                "under human supervision",
                "board-safe communication approach",
                "regulatory-compliant framework",
                "risk-adjusted perspective",
                "with full transparency and auditability"
            ],
            "sources": [
                "SEC Regulation Best Interest (Reg BI) - June 2019",
                "FINRA Rule 2210: Communications with the Public",
                "EU AI Act - Proposed Risk Framework (2023)",
                "FinCEN Guidance on Crypto and AI - FIN-2024-G001",
                "NIST AI Risk Management Framework (2023)",
                "Federal Reserve Board SR 11-7: Guidance on Model Risk Management"
            ]
        }
    },
    {
        "memory_id": "ai-risk-disclosure-v1",
        "title": "AI Agent Risk Disclosure Templates",
        "tags": ["risk", "disclosure", "compliance", "AI", "templates"],
        "priceUsd": 0.02,
        "confidenceScore": 0.92,
        "previewRedacted": """Pre-approved risk disclosure templates for AI agent deployments in financial services.
Includes [REDACTED - 15 template disclosures] for common use cases: trading automation, customer service bots, 
credit decisions, and fraud detection. Each template is [REDACTED] and includes required elements per FINRA/SEC guidance.""",
        "fullContent": {
            "summary": "Ready-to-use risk disclosure templates for AI implementations, covering model limitations, data dependencies, human oversight requirements, and regulatory compliance statements.",
            "facts": [
                "All AI systems must disclose training data limitations and potential biases",
                "Automated trading systems require specific risk warnings about market volatility",
                "Customer-facing AI must clearly identify itself as non-human",
                "Credit decision AI must comply with Equal Credit Opportunity Act (ECOA) adverse action requirements",
                "Model performance metrics must include confidence intervals and failure modes"
            ],
            "doNotRules": [
                "Never omit model limitations or failure scenarios",
                "Don't use technical jargon without plain-language explanations",
                "Avoid minimizing the role of human oversight in final decisions"
            ],
            "approvedPhrases": [
                "AI-assisted decision with human review",
                "model predictions are subject to uncertainty",
                "past performance does not guarantee future results",
                "users should verify AI outputs independently",
                "regular model monitoring and validation"
            ],
            "sources": [
                "FINRA Regulatory Notice 21-16: AI and Digital Engagement Practices",
                "SEC Division of Examinations Risk Alert on RPA and AI (2024)",
                "OCC Bulletin 2023-17: Model Risk Management for AI/ML"
            ]
        }
    },
    {
        "memory_id": "board-presentation-framework-v1",
        "title": "Executive Board Presentation Framework for AI Projects",
        "tags": ["board", "executive", "presentation", "AI", "framework"],
        "priceUsd": 0.025,
        "confidenceScore": 0.93,
        "previewRedacted": """Structured framework for presenting AI initiatives to boards and C-suite executives.
Includes [REDACTED - executive summary templates], [REDACTED - risk assessment matrices], and 
[REDACTED - ROI calculation methodologies] specific to AI in fintech. Covers governance, compliance, and strategic positioning.""",
        "fullContent": {
            "summary": "Executive-level framework for communicating AI strategies, including governance structures, risk-adjusted business cases, regulatory positioning, and stakeholder management approaches.",
            "facts": [
                "Board presentations should lead with governance and oversight structure",
                "Include three-horizon ROI view: immediate costs, medium-term efficiencies, long-term strategic value",
                "Address regulatory landscape changes and compliance readiness",
                "Quantify risk exposure and mitigation strategies",
                "Present competitive landscape and strategic positioning",
                "Include independent validation and audit framework"
            ],
            "doNotRules": [
                "Don't lead with technology details - start with business outcomes",
                "Never present AI as a 'black box' - explain decision logic at appropriate level",
                "Avoid overpromising on timeline or impact - use conservative estimates"
            ],
            "approvedPhrases": [
                "phased implementation with defined success criteria",
                "comprehensive risk management framework",
                "independent validation and ongoing monitoring",
                "aligned with regulatory expectations",
                "board-level oversight and reporting structure",
                "competitive positioning while maintaining compliance"
            ],
            "sources": [
                "NACD Blue Ribbon Commission Report: Culture as a Corporate Asset",
                "McKinsey: Building an AI-Ready Organization (2024)",
                "Deloitte: Board Oversight of Artificial Intelligence"
            ]
        }
    },
    {
        "memory_id": "regulatory-monitoring-guide-v1",
        "title": "Regulatory Monitoring & Compliance Tracking for AI Systems",
        "tags": ["regulatory", "monitoring", "compliance", "tracking", "AI"],
        "priceUsd": 0.015,
        "confidenceScore": 0.90,
        "previewRedacted": """Practical guide for establishing ongoing monitoring and compliance tracking for AI systems.
Covers [REDACTED - monitoring frameworks], [REDACTED - key performance indicators], and 
[REDACTED - reporting templates] for regulatory submissions. Includes incident response protocols.""",
        "fullContent": {
            "summary": "Operational framework for continuous monitoring of AI systems, including performance tracking, bias detection, regulatory reporting requirements, and incident management procedures.",
            "facts": [
                "AI systems require continuous monitoring for model drift and performance degradation",
                "Regulatory reporting typically includes quarterly performance reviews and annual comprehensive audits",
                "Bias testing should be conducted on multiple protected classes and intersectional groups",
                "Incident response plans must include regulator notification timelines (typically 24-72 hours)",
                "Documentation must be maintained for minimum 5-7 years depending on jurisdiction"
            ],
            "doNotRules": [
                "Never deploy AI without establishing baseline performance metrics first",
                "Don't wait for regulatory inquiry to document decision logic",
                "Avoid single-metric evaluation - use comprehensive scorecard"
            ],
            "approvedPhrases": [
                "continuous monitoring and validation",
                "proactive regulatory engagement",
                "comprehensive audit trail",
                "timely incident reporting",
                "independent third-party validation"
            ],
            "sources": [
                "Federal Reserve SR 11-7: Model Risk Management",
                "GDPR Article 22: Automated Decision-Making",
                "NYDFS Cybersecurity Regulation Part 500"
            ]
        }
    }
]


async def seed_memories():
    """Seed demo memory packs"""
    uri = os.getenv("MONGODB_URL")
    if not uri:
        print("❌ MONGODB_URL not found in .env file")
        return
    
    client = AsyncIOMotorClient(uri)
    db = client.packs
    
    print("Seeding demo memory packs...")
    print("=" * 60)
    
    service = MemoryPackService(db)
    
    for memory_data in DEMO_MEMORIES:
        memory_id = memory_data["memory_id"]
        
        # Check if exists
        existing = await db.memories.find_one({"memory_id": memory_id})
        if existing:
            print(f"  ⚠️  Memory '{memory_id}' already exists, skipping...")
        else:
            await service.create_memory(memory_data)
            print(f"  ✅ Created '{memory_id}' (${memory_data['priceUsd']})")
    
    print("=" * 60)
    print(f"✅ Seeded {len(DEMO_MEMORIES)} memory packs successfully!")
    print("\nMemory Packs:")
    for memory in DEMO_MEMORIES:
        print(f"  • {memory['title']} - ${memory['priceUsd']}")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_memories())
