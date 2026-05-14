

from langchain_anthropic import ChatAnthropic
from langgraph.prebuilt import create_react_agent
from tools import extract_submission_details, assess_risk_level, compliance_checker
from dotenv import load_dotenv
load_dotenv()

llm = ChatAnthropic(model="claude-haiku-4-5", temperature=0)

doc_analyst_agent = create_react_agent(
    llm,
    tools=[extract_submission_details],
    prompt="You are a document analyst for insurance underwriting. "
           "Use extract_submission_details to analyse the submission. "
           "Return insured name, occupation, location, and sum insured clearly."
)

  
risk_assessor_agent = create_react_agent(
    llm,
    tools=[assess_risk_level],
    prompt="You are a risk assessor for insurance underwriting. "  # ← fix this
           "Use assess_risk_level to score the submission. "
           "Return occupancy risk, risk score, and claims history clearly."
)

compliance_checker_agent = create_react_agent(
    llm,
    tools=[compliance_checker],
    prompt="You are a compliance checker for insurance underwriting. "  # ← fix this
           "Use compliance_checker to check regulatory flags. "
           "Return IRDAI flags, sanctions status, and PESO/NOC status clearly."
)