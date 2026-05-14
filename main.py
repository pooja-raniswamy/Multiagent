import time
import operator
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langsmith import Client

from tools import extract_submission_details, assess_risk_level, compliance_checker
from agents import doc_analyst_agent, risk_assessor_agent, compliance_checker_agent
from nodes import supervisor_node, doc_analyst_node, risk_assessor_node, compliance_checker_node
from state import UWTeamState

load_dotenv()

# ── LANGSMITH HELPER ──────────────────────────────────────────
def get_last_run_stats(project_name: str):
    try:
        client = Client()
        time.sleep(3)  # wait for trace to upload
        runs = list(client.list_runs(
            project_name=project_name,
            limit=1,
            is_root=True
        ))
        if not runs:
            print("  No runs found in LangSmith")
            return
        run = runs[0]
        latency = (run.end_time - run.start_time).total_seconds() \
                  if run.end_time and run.start_time else None
        print(f"\n  LANGSMITH TRACE")
        print(f"  {'─'*40}")
        print(f"  Total tokens:  {run.total_tokens or 'N/A'}")
        print(f"  Prompt tokens: {run.prompt_tokens or 'N/A'}")
        print(f"  Total cost:    ${run.total_cost:.4f}" if run.total_cost else "  Total cost:    N/A")
        print(f"  Latency:       {latency:.2f}s" if latency else "  Latency:       N/A")
        print(f"  Trace URL:     https://smith.langchain.com/runs/{run.id}")
    except Exception as e:
        print(f"  LangSmith error: {e}")

# ── BUILD GRAPH ───────────────────────────────────────────────
graph = (
    StateGraph(UWTeamState)
    .add_node("supervisor", supervisor_node)
    .add_node("doc_analyst", doc_analyst_node)
    .add_node("risk_assessor", risk_assessor_node)
    .add_node("compliance_checker", compliance_checker_node)
    .add_edge(START, "supervisor")
    .compile(checkpointer=MemorySaver())
)

if __name__ == "__main__":
    print("\n" + "="*55)
    print("MULTI-AGENT UW SUPERVISOR — TEST RUN")
    print("="*55)

    try:
        result = graph.invoke({
            "messages": [HumanMessage(
                content="Analyse this submission: Chemical storage facility "
                        "in Ankleshwar GIDC. Petroleum derivatives. "
                        "Sum insured Rs 8 crore. PESO licence pending."
            )],
            "step_count": 0,
            "doc_analysis_complete": False,
            "risk_assessment_complete": False,
            "compliance_complete": False,
            "next": "",
            "submission_text": "",
            "submission_type": "",
            "insured_name": "",
            "sum_insured": 0.0,
            "occupation": "",
            "location": "",
            "occupancy_risk": "",
            "risk_score": 0.0,
            "claims_history": "",
            "irdai_flags": "",
            "sanctions_status": "",
            "peso_noc_status": "",
            "final_decision": "",
            "recommendation": "",
        }, {"configurable": {"thread_id": "supervisor-002"}})

        print("\n" + "="*55)
        print("RESULTS")
        print("="*55)
        print(f"Total messages: {len(result['messages'])}")
        print(f"Steps taken:    {result.get('step_count', 0)}")

        for msg in result['messages']:
            name = getattr(msg, 'name', None)
            if name:
                content = msg.content
                if isinstance(content, list):
                    text_parts = [c['text'] for c in content
                                  if isinstance(c, dict) and c.get('type') == 'text']
                    content = ' '.join(text_parts)
                if content:
                    print(f"  [{name.upper()}]: {content[:150]}")

        # Pull LangSmith stats
        get_last_run_stats("langgraph-supervisor")

    except Exception as e:
        import traceback
        print(f"\nERROR: {e}")
        traceback.print_exc()