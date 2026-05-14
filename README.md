# Multi-Agent Underwriting — Supervisor Pattern

A LangGraph-based multi-agent system that automates insurance underwriting (UW) triage using a **supervisor pattern**. A central supervisor orchestrates three specialist agents in sequence.

## Architecture

```
START → Supervisor → Doc Analyst → Supervisor → Risk Assessor → Supervisor → Compliance Checker → END
```

| Agent | Role | Tool |
|---|---|---|
| `doc_analyst` | Extracts insured name, occupation, location, sum insured | `extract_submission_details` |
| `risk_assessor` | Scores occupancy risk, risk score, claims history | `assess_risk_level` |
| `compliance_checker` | Checks IRDAI flags, sanctions, PESO/NOC status | `compliance_checker` |

The supervisor reads shared state after each agent completes and decides the next step. All agents use `claude-haiku-4-5` via LangChain Anthropic.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file:
```
ANTHROPIC_API_KEY=your_key
LANGCHAIN_API_KEY=your_key          # optional, for LangSmith tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=langgraph-supervisor
```

## Run

```bash
python main.py
```

The system processes a sample UW submission (chemical storage facility, Ankleshwar GIDC, Rs 8 crore) and prints agent outputs plus LangSmith trace stats.

## Files

| File | Purpose |
|---|---|
| `main.py` | Graph definition and entry point |
| `agents.py` | ReAct agent definitions |
| `nodes.py` | LangGraph node wrappers |
| `tools.py` | Underwriting domain tools |
| `state.py` | Shared `UWTeamState` typed dict |

## Performance (sample run)

- Messages: 4 | Tokens: ~8,958 | Cost: ~$0.0167 | Latency: ~21.87s
- Tracing: LangSmith project `langgraph-supervisor`

## Related Projects

- [Multiagent_Swarm](../Multiagent_Swarm) — peer-to-peer handoff pattern (faster, cheaper)
- [Multiagent_Hierarichaical](../Multiagent_Hierarichaical) — parallel teams pattern (enterprise scale)
