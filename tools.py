from langchain_core.tools import tool



@tool
def extract_submission_details(submission_text: str) -> str:
    """Extract key details from an insurance submission text.
    Returns insured name, occupation, location, and sum insured."""
    
    # Simple keyword extraction — no LLM needed here
    lines = submission_text.lower()
    
    occupation = "Chemical Storage" if "chemical" in lines else \
                 "Textile" if "textile" in lines else \
                 "Retail" if "retail" in lines else "General"
    
    return f"""Submission Analysis:
- Occupation detected: {occupation}
- High value: {'Yes' if 'crore' in lines or 'lakh' in lines else 'Unknown'}
- Location mentions: {'Ankleshwar' if 'ankleshwar' in lines else 'Surat' if 'surat' in lines else 'Pune' if 'pune' in lines else 'Unknown'}
- Raw text length: {len(submission_text)} chars"""

@tool
def compliance_checker(submission_text: str) -> str:
    """Check compliance flags for the submission text.
    Returns IRDAI flags, sanctions status, and PESO/NOC status."""
    
    lines = submission_text.lower()
    
    irdai_flags = "Flagged" if "irda" in lines else "Clear"
    sanctions_status = "Flagged" if "sanction" in lines else "Clear"
    peso_noc_status = "Obtained" if "peso" in lines or "noc" in lines else "Pending"
    
    return f"""Compliance Check:    
- IRDAI Flags: {irdai_flags}
- Sanctions Status: {sanctions_status}
- PESO/NOC Status: {peso_noc_status}"""

@tool
def assess_risk_level(submission_text: str) -> str:
    """Assess the risk level of an insurance submission.
    Returns occupancy risk, risk score, and claims history."""
    
    lines = submission_text.lower()
    
    occupancy_risk = "High" if "chemical" in lines else \
                     "Medium" if "textile" in lines else \
                     "Low" if "retail" in lines else "Unknown"  
    risk_score = 0.9 if occupancy_risk == "High" else \
                 0.5 if occupancy_risk == "Medium" else  \
                    0.1 if occupancy_risk == "Low" else 0.0
    claims_history = "Multiple Claims" if "claim" in lines else "No Claims"
    
    return f"""Risk Assessment:
- Occupancy Risk: {occupancy_risk}
- Risk Score: {risk_score}
- Claims History: {claims_history}"""

from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv

load_dotenv()

llm = ChatAnthropic(model="claude-haiku-4-5", temperature=0)

@tool
def generate_recommendation(context: str) -> str:
    """Generate final UW recommendation from analysis context."""
    response = llm.invoke([
        SystemMessage(content="You are a senior underwriter."),
        HumanMessage(content=f"Based on this analysis:\n{context}\n"
                             f"Give a one sentence UW decision.")
    ])
    return response.content