from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import Command
from langgraph.graph import END
from pydantic import BaseModel
from typing import Literal
from state import UWTeamState
from agents import doc_analyst_agent, risk_assessor_agent, compliance_checker_agent, llm
from state import UWTeamState, SupervisorDecision
def supervisor_node(state: UWTeamState) -> Command:
    # Max iterations guard
    if state.get("step_count", 0) >= 10:
        return Command(goto=END)

    # Check flags FIRST — do not ask Claude if we know what is missing
    if not state.get("doc_analysis_complete"):
        print("  [Supervisor] → doc_analyst")
        return Command(
            update={"next": "doc_analyst", "step_count": state.get("step_count", 0) + 1},
            goto="doc_analyst"
        )
    if not state.get("risk_assessment_complete"):
        print("  [Supervisor] → risk_assessor")
        return Command(
            update={"next": "risk_assessor", "step_count": state.get("step_count", 0) + 1},
            goto="risk_assessor"
        )
    if not state.get("compliance_complete"):
        print("  [Supervisor] → compliance_checker")
        return Command(
            update={"next": "compliance_checker", "step_count": state.get("step_count", 0) + 1},
            goto="compliance_checker"
        )

    print("  [Supervisor] → all done → END")
    return Command(
        update={"next": "FINISH"},
        goto=END
    )
    

def doc_analyst_node(state: UWTeamState) -> Command:
    # Invoke the doc analyst ReAct agent
    result = doc_analyst_agent.invoke({"messages": state["messages"]})
    
    # Get the final response
    last_message = result["messages"][-1]
    
    print(f"  [Doc Analyst] {last_message.content[:80]}...")
    
    return Command(
        update={
            "messages": [HumanMessage(
                content=last_message.content,
                name="doc_analyst"
            )],
            "doc_analysis_complete": True,
        },
        goto="supervisor"
    )
    
def risk_assessor_node(state: UWTeamState) -> Command:
    # Invoke the risk assessor ReAct agent
    result = risk_assessor_agent.invoke({"messages": state["messages"]})
    
    # Get the final response
    last_message = result["messages"][-1]
    
    print(f"  [Risk Assessor] {last_message.content[:80]}...")
    
    return Command(
        update={
            "messages": [HumanMessage(
                content=last_message.content,
                name="risk_assessor"
            )],
            "risk_assessment_complete": True,
        },
        goto="supervisor"
    )
    
def compliance_checker_node(state: UWTeamState) -> Command:
    # Invoke the compliance checker ReAct agent
    result = compliance_checker_agent.invoke({"messages": state["messages"]})
    
    # Get the final response
    last_message = result["messages"][-1]
    
    print(f"  [Compliance Checker] {last_message.content[:80]}...")
    
    return Command(
        update={
            "messages": [HumanMessage(
                content=last_message.content,
                name="compliance_checker"
            )],
            "compliance_complete": True,
        },
        goto="supervisor"
    )


