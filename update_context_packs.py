"""Update context packs with demo fields"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()
MONGODB_URL = os.getenv("MONGODB_URL")

# Demo data to add to each pack
PACK_ENHANCEMENTS = {
    "pack_fin_kyc_aml_001": {
        "priceUsd": 0.025,
        "confidenceScore": 0.95,
        "previewRedacted": """Comprehensive KYC/AML operations context for fintech compliance.
Includes [REDACTED - 120+ screening rules], [REDACTED - PEP/sanctions lists], and 
[REDACTED - escalation workflows]. Essential for customer onboarding and AML triage.
Contains [REDACTED] regulatory frameworks and [REDACTED] watchlist sources.""",
        "fullContent": {
            "summary": "Complete KYC/AML operations context including screening rules, watchlist management, and escalation procedures.",
            "facts": [
                "OFAC sanctions screening required for all customers and transactions",
                "PEP screening must check political exposure within last 12 months",
                "Enhanced due diligence (EDD) required for high-risk countries",
                "Customer risk ratings: Low, Medium, High, Prohibited",
                "AML alerts must be reviewed within 24 hours of generation",
                "SAR filing required within 30 days of suspicious activity detection"
            ],
            "procedures": [
                "Screen customer against OFAC, UN, EU sanctions lists",
                "Check for PEP status using World-Check and Dow Jones databases",
                "Verify customer identity using government-issued ID",
                "Assess customer risk based on occupation, country, transaction patterns",
                "Escalate Medium/High risks to compliance team for review",
                "Document all screening decisions and risk assessments"
            ],
            "watchlists": ["OFAC SDN", "UN Sanctions", "EU Sanctions", "FinCEN 314(a)", "State sanctions lists"]
        }
    },
    "pack_fin_payments_001": {
        "priceUsd": 0.020,
        "confidenceScore": 0.92,
        "previewRedacted": """Payment operations context covering ACH, cards, disputes, and reconciliation.
Includes [REDACTED - payment flows], [REDACTED - chargeback handling procedures], and 
[REDACTED - reconciliation rules]. Critical for payment processing and dispute resolution.
Contains [REDACTED] network rules and [REDACTED] settlement procedures.""",
        "fullContent": {
            "summary": "Payment processing context for ACH, card transactions, chargebacks, and reconciliation procedures.",
            "facts": [
                "ACH returns can occur up to 60 days after transaction",
                "Chargeback reason codes vary by card network (Visa, Mastercard, Amex)",
                "Merchants have 7-30 days to respond to chargebacks depending on reason code",
                "Card network rules require 3D Secure for online transactions over $30",
                "Settlement typically occurs T+1 for cards, T+2 for ACH",
                "Payment failures require retry logic with exponential backoff"
            ],
            "procedures": [
                "Validate payment method before processing transaction",
                "Apply fraud screening to all card transactions",
                "Handle ACH returns based on return reason code",
                "Respond to chargebacks with compelling evidence within deadline",
                "Reconcile settlement files daily against ledger",
                "Escalate recurring payment failures to operations team"
            ],
            "networks": ["Visa", "Mastercard", "Amex", "Discover", "ACH (Nacha)", "Wire (Fedwire)"]
        }
    },
    "pack_fin_credit_001": {
        "priceUsd": 0.030,
        "confidenceScore": 0.94,
        "previewRedacted": """Credit risk and underwriting context for lending operations.
Includes [REDACTED - underwriting models], [REDACTED - risk factors], and 
[REDACTED - collections procedures]. Essential for credit decisions and risk management.
Contains [REDACTED] FICO score interpretations and [REDACTED] debt-to-income thresholds.""",
        "fullContent": {
            "summary": "Credit underwriting and risk management context including scoring models, risk factors, and collections.",
            "facts": [
                "FICO scores range from 300-850; 670+ is considered good credit",
                "Debt-to-income ratio should not exceed 43% for qualified mortgages",
                "Hard credit inquiries remain on credit report for 2 years",
                "Federal regulations (Reg B, ECOA) prohibit discrimination in lending",
                "Loan-to-value ratio impacts approval and interest rates",
                "Collections accounts must follow FDCPA and TCPA regulations"
            ],
            "procedures": [
                "Pull credit report from all 3 bureaus (Experian, Equifax, TransUnion)",
                "Calculate debt-to-income ratio from application and credit data",
                "Apply underwriting model to generate risk score",
                "Verify income using pay stubs, tax returns, bank statements",
                "Review adverse action requirements if declining application",
                "For collections: follow up on 30/60/90 day delinquencies per policy"
            ],
            "riskFactors": ["FICO score", "DTI ratio", "Payment history", "Credit utilization", "Recent inquiries", "Public records"]
        }
    },
    "pack_fin_trading_001": {
        "priceUsd": 0.035,
        "confidenceScore": 0.90,
        "previewRedacted": """Trading operations context for market data, execution, and risk controls.
Includes [REDACTED - order types], [REDACTED - market data feeds], and 
[REDACTED - risk limit procedures]. Critical for trading operations and risk management.
Contains [REDACTED] execution venues and [REDACTED] pre-trade risk checks.""",
        "fullContent": {
            "summary": "Trading copilot context covering market data, order execution, and risk management procedures.",
            "facts": [
                "Market orders execute immediately at best available price",
                "Limit orders only execute at specified price or better",
                "Pre-trade risk checks must validate account buying power",
                "Pattern day trader rules apply to accounts with 4+ day trades in 5 days",
                "Short sales subject to Reg SHO locate requirements",
                "Order routing must seek best execution per Reg NMS"
            ],
            "procedures": [
                "Validate order parameters (symbol, quantity, price, order type)",
                "Check account buying power and margin requirements",
                "Apply pre-trade risk limits (position limits, order size limits)",
                "Route order to appropriate venue based on best execution",
                "Monitor order status and handle partial fills",
                "Generate execution reports and trade confirmations"
            ],
            "orderTypes": ["Market", "Limit", "Stop", "Stop-Limit", "Trailing Stop", "Fill-or-Kill", "Immediate-or-Cancel"]
        }
    }
}

async def update_packs():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client.packs
    
    print("Updating context packs with demo fields...")
    
    for pack_id, enhancements in PACK_ENHANCEMENTS.items():
        result = await db.context_packs.update_one(
            {"_id": pack_id},
            {"$set": enhancements}
        )
        if result.modified_count > 0:
            print(f"✅ Updated {pack_id}")
        else:
            print(f"⚠️  {pack_id} not found or already updated")
    
    print("\n=== Verification ===")
    async for pack in db.context_packs.find({}):
        print(f"\n{pack['_id']}: {pack['title']}")
        print(f"  Price: ${pack.get('priceUsd', 'NOT SET')}")
        print(f"  Has preview: {bool(pack.get('previewRedacted'))}")
        print(f"  Has fullContent: {bool(pack.get('fullContent'))}")
    
    client.close()
    print("\n✅ Context packs updated for demo!")

asyncio.run(update_packs())
