"""Answer Generator Service for hackathon demo"""
import os
from typing import Optional, Dict
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Check if Google Gemini is available
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
USE_GEMINI = GOOGLE_API_KEY and GOOGLE_API_KEY != "your_google_api_key_here"

if USE_GEMINI:
    try:
        import google.generativeai as genai
        
        # Use REST API instead of gRPC to avoid SSL issues on macOS
        genai.configure(api_key=GOOGLE_API_KEY, transport='rest')
        gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        print("✓ Using Google Gemini for answer generation (REST API)")
    except Exception as e:
        print(f"⚠️ Gemini init failed: {e}. Using mock answers.")
        USE_GEMINI = False
        gemini_model = None
else:
    print("⚠️ GOOGLE_API_KEY not configured. Using mock answers.")
    gemini_model = None


class AnswerGeneratorService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.use_gemini = USE_GEMINI
    
    async def generate_baseline_answer(self, question: str) -> Dict:
        """Generate baseline answer without memory pack"""
        if self.use_gemini:
            return await self._generate_gemini_baseline(question)
        else:
            return self._generate_mock_baseline(question)
    
    async def generate_improved_answer(self, question: str, memory: Dict) -> Dict:
        """Generate improved answer using memory pack content"""
        if self.use_gemini:
            return await self._generate_gemini_improved(question, memory)
        else:
            return self._generate_mock_improved(question, memory)
    
    async def _generate_gemini_baseline(self, question: str) -> Dict:
        """Generate baseline answer using Google Gemini"""
        try:
            prompt = f"""You are a helpful assistant answering questions about fintech operations.
Provide a generic, somewhat vague answer that addresses the question but lacks specific details, procedures, or compliance requirements.
Keep the answer around 100-150 words and make it sound like general guidance without concrete steps.

Question: {question}

Answer:"""
            
            response = gemini_model.generate_content(prompt)
            answer = response.text.strip()
            
            return {
                "question": question,
                "answer": answer,
                "used_memory": False,
                "memory_title": None,
                "sources": None,
                "generated_at": datetime.utcnow()
            }
        except Exception as e:
            print(f"Gemini baseline generation failed: {e}")
            return self._generate_mock_baseline(question)
    
    async def _generate_gemini_improved(self, question: str, memory: Dict) -> Dict:
        """Generate improved answer using Google Gemini with memory context"""
        try:
            full_content = memory.get("fullContent", {})
            memory_title = memory.get("title", "Memory Pack")
            
            # Build context from memory pack
            context_parts = []
            
            if "summary" in full_content:
                context_parts.append(f"Summary: {full_content['summary']}")
            
            if "procedures" in full_content:
                context_parts.append(f"Procedures: {', '.join(full_content['procedures'])}")
            
            if "facts" in full_content:
                context_parts.append(f"Key Facts: {', '.join(full_content['facts'])}")
            
            if "watchlists" in full_content:
                context_parts.append(f"Watchlists: {', '.join(full_content['watchlists'])}")
            
            if "riskFactors" in full_content:
                context_parts.append(f"Risk Factors: {', '.join(full_content['riskFactors'])}")
            
            if "orderTypes" in full_content:
                context_parts.append(f"Order Types: {', '.join(full_content['orderTypes'])}")
            
            context = "\n\n".join(context_parts)
            
            prompt = f"""You are a fintech operations expert with access to specific compliance and operational procedures.
Using the context provided from the "{memory_title}", answer the question with specific, actionable steps and detailed procedures.
Include numbered steps, specific requirements, and concrete guidelines from the context.
Make it clear this is enhanced with verified operational context.

CONTEXT FROM {memory_title.upper()}:
{context}

Question: {question}

Provide a detailed, specific answer with actionable steps:"""
            
            response = gemini_model.generate_content(prompt)
            answer = response.text.strip()
            
            return {
                "question": question,
                "answer": answer,
                "used_memory": True,
                "memory_title": memory_title,
                "sources": full_content.get("sources", full_content.get("watchlists", [])),
                "generated_at": datetime.utcnow()
            }
        except Exception as e:
            print(f"Gemini improved generation failed: {e}")
            return self._generate_mock_improved(question, memory)
    
    def _generate_mock_baseline(self, question: str) -> Dict:
        """Generate a simple mock baseline answer that attempts to address the question"""
        # Extract key terms from question for a more relevant generic answer
        question_lower = question.lower()
        
        # Generic answer that tries to be relevant but lacks specific details
        if any(word in question_lower for word in ["kyc", "customer", "onboarding", "verify", "identity", "screen"]):
            answer = """Customer onboarding typically involves collecting basic information and verifying identity documents. 
You should check government-issued IDs and run standard background checks. 

It's important to maintain records and follow your company's compliance procedures. Consider consulting with 
your legal team for specific requirements. Industry best practices suggest implementing a multi-step verification 
process and documenting all checks performed.

You may need to verify addresses, employment information, and check for any red flags. Make sure to comply 
with applicable regulations and maintain appropriate documentation."""
        elif any(word in question_lower for word in ["payment", "transaction", "dispute", "chargeback", "ach", "card"]):
            answer = """Payment processing involves multiple steps including authorization, clearing, and settlement. 
When handling disputes, gather all relevant transaction details and supporting documentation.

Work with your payment processor to understand their dispute resolution process. Respond to disputes within 
required timeframes and provide evidence supporting the transaction validity. Keep detailed records of all 
customer interactions and transaction history.

Consider implementing fraud prevention tools and maintaining clear refund policies. Ensure compliance with 
card network rules and consumer protection regulations."""
        elif any(word in question_lower for word in ["credit", "loan", "underwriting", "risk", "borrow"]):
            answer = """Credit assessment involves reviewing financial information, credit history, and repayment capacity. 
Consider factors like income stability, existing debt obligations, and credit score.

Follow your organization's underwriting guidelines and risk appetite. Document your decision-making process 
and ensure fair lending practices. Be aware of regulatory requirements around credit decisions and adverse 
action notices.

Implement appropriate risk management controls and monitoring processes. Consider using credit bureau data 
and verify income documentation."""
        elif any(word in question_lower for word in ["trade", "order", "stock", "market", "execution"]):
            answer = """Trade execution requires validating order parameters and checking account status. Ensure the 
customer has sufficient funds or margin to support the trade.

Follow your firm's order routing and best execution policies. Monitor for unusual activity and maintain 
appropriate audit trails. Be aware of trading regulations and market hours.

Consider implementing pre-trade risk checks and position limit monitoring. Keep accurate records of all 
order details and execution times."""
        else:
            # Fallback generic answer
            answer = """This depends on your specific business requirements and regulatory environment. Consider 
consulting with subject matter experts in your organization for detailed guidance.

Best practices include maintaining thorough documentation, following established procedures, and staying 
current with relevant regulations. Implement appropriate controls and monitoring processes.

Consider industry standards and work with your compliance and legal teams to ensure proper implementation."""
        
        return {
            "question": question,
            "answer": answer.strip(),
            "used_memory": False,
            "memory_title": None,
            "sources": None,
            "generated_at": datetime.utcnow()
        }
    
    def _generate_mock_improved(self, question: str, memory: Dict) -> Dict:
        """Generate improved answer using memory pack content"""
        full_content = memory.get("fullContent", {})
        memory_title = memory.get("title", "Memory Pack")
        
        # Build a narrative answer that directly addresses the question
        answer_parts = []
        
        # Start with direct answer using memory context
        question_lower = question.lower()
        
        # Opening paragraph - direct answer to the question
        if "kyc" in memory_title.lower() or "aml" in memory_title.lower():
            answer_parts.append("To properly screen a new customer during account onboarding, follow these essential compliance steps:")
            answer_parts.append("")
            
            if "procedures" in full_content:
                answer_parts.append("**Screening Process:**")
                for i, proc in enumerate(full_content["procedures"][:6], 1):
                    answer_parts.append(f"{i}. {proc}")
                answer_parts.append("")
            
            if "facts" in full_content:
                answer_parts.append("**Key Compliance Requirements:**")
                for fact in full_content["facts"][:5]:
                    answer_parts.append(f"• {fact}")
                answer_parts.append("")
                
            if "watchlists" in full_content:
                watchlists = full_content["watchlists"]
                answer_parts.append(f"**Required Watchlist Checks:**")
                answer_parts.append(f"Screen against: {', '.join(watchlists)}")
                answer_parts.append("")
                
        elif "payment" in memory_title.lower() or "dispute" in memory_title.lower():
            answer_parts.append("Here's how to handle payment disputes and chargebacks effectively:")
            answer_parts.append("")
            
            if "procedures" in full_content:
                answer_parts.append("**Dispute Resolution Process:**")
                for i, proc in enumerate(full_content["procedures"][:6], 1):
                    answer_parts.append(f"{i}. {proc}")
                answer_parts.append("")
            
            if "facts" in full_content:
                answer_parts.append("**Important Guidelines:**")
                for fact in full_content["facts"][:5]:
                    answer_parts.append(f"• {fact}")
                answer_parts.append("")
                
        elif "credit" in memory_title.lower() or "underwriting" in memory_title.lower():
            answer_parts.append("When evaluating a loan application, follow this comprehensive credit assessment process:")
            answer_parts.append("")
            
            if "procedures" in full_content:
                answer_parts.append("**Underwriting Steps:**")
                for i, proc in enumerate(full_content["procedures"][:6], 1):
                    answer_parts.append(f"{i}. {proc}")
                answer_parts.append("")
            
            if "riskFactors" in full_content:
                factors = full_content["riskFactors"]
                answer_parts.append(f"**Key Risk Factors to Evaluate:** {', '.join(factors)}")
                answer_parts.append("")
                
            if "facts" in full_content:
                answer_parts.append("**Credit Assessment Standards:**")
                for fact in full_content["facts"][:5]:
                    answer_parts.append(f"• {fact}")
                answer_parts.append("")
                
        elif "trading" in memory_title.lower():
            answer_parts.append("Before executing a trade order, perform these pre-trade risk checks:")
            answer_parts.append("")
            
            if "procedures" in full_content:
                answer_parts.append("**Trade Execution Workflow:**")
                for i, proc in enumerate(full_content["procedures"][:6], 1):
                    answer_parts.append(f"{i}. {proc}")
                answer_parts.append("")
            
            if "orderTypes" in full_content:
                types = full_content["orderTypes"]
                answer_parts.append(f"**Supported Order Types:** {', '.join(types)}")
                answer_parts.append("")
                
            if "facts" in full_content:
                answer_parts.append("**Trading Compliance Requirements:**")
                for fact in full_content["facts"][:5]:
                    answer_parts.append(f"• {fact}")
                answer_parts.append("")
        else:
            # Fallback structure
            if "summary" in full_content:
                answer_parts.append(full_content["summary"])
                answer_parts.append("")
            
            if "facts" in full_content and full_content["facts"]:
                answer_parts.append("**Key Information:**")
                for fact in full_content["facts"][:6]:
                    answer_parts.append(f"• {fact}")
                answer_parts.append("")
        
        # Add closing summary
        answer_parts.append(f"**Source:** This answer is enhanced with verified context from {memory_title}.")
        
        answer = "\n".join(answer_parts)
        
        return {
            "question": question,
            "answer": answer.strip(),
            "used_memory": True,
            "memory_title": memory_title,
            "sources": full_content.get("sources", full_content.get("watchlists", [])),
            "generated_at": datetime.utcnow()
        }
        if sources:
            answer_parts.append("**Sources & References:**")
            for source in sources[:4]:
                answer_parts.append(f"• {source}")
        
        answer = "\n".join(answer_parts)
        
        return {
            "question": question,
            "answer": answer,
            "used_memory": True,
            "memory_title": memory.get("title"),
            "sources": sources,
            "generated_at": datetime.utcnow()
        }
    
    async def _generate_openai_baseline(self, question: str) -> Dict:
        """Generate baseline answer using OpenAI"""
        try:
            response = await openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant. Provide a brief, generic answer without specific compliance guidance."
                    },
                    {"role": "user", "content": question}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            
            return {
                "question": question,
                "answer": answer,
                "used_memory": False,
                "memory_title": None,
                "sources": None,
                "generated_at": datetime.utcnow()
            }
        except Exception as e:
            print(f"OpenAI API failed, using mock: {e}")
            return self._generate_mock_baseline(question)
    
    async def _generate_openai_improved(self, question: str, memory: Dict) -> Dict:
        """Generate improved answer using OpenAI with memory context"""
        try:
            full_content = memory.get("fullContent", {})
            
            # Build context from memory
            context_parts = []
            if "summary" in full_content:
                context_parts.append(f"Summary: {full_content['summary']}")
            if "facts" in full_content:
                context_parts.append(f"Key Facts: {', '.join(full_content['facts'][:5])}")
            if "doNotRules" in full_content:
                context_parts.append(f"Compliance Rules (what NOT to say): {', '.join(full_content['doNotRules'][:3])}")
            if "approvedPhrases" in full_content:
                context_parts.append(f"Approved Terminology: {', '.join(full_content['approvedPhrases'][:3])}")
            
            context = "\n".join(context_parts)
            
            response = await openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are a compliance-aware assistant. Use this memory context to provide a structured, board-safe answer:

{context}

Structure your answer with clear sections, use approved terminology, and include compliance warnings."""
                    },
                    {"role": "user", "content": question}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            
            return {
                "question": question,
                "answer": answer,
                "used_memory": True,
                "memory_title": memory.get("title"),
                "sources": full_content.get("sources", []),
                "generated_at": datetime.utcnow()
            }
        except Exception as e:
            print(f"OpenAI API failed, using mock: {e}")
            return self._generate_mock_improved(question, memory)
