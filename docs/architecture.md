# System Architecture

## Overview

The AI Research Assistant is a modular, local-first agentic research application implemented in Python.

The system separates presentation, orchestration, agent intelligence, research tools, model inference and persistent storage.

## Component Responsibilities

| Component | Responsibility |
|---|---|
| app.py | Streamlit interface and progress visualization |
| main.py | Research workflow orchestration |
| llm.py | Communication with the local Ollama model |
| planner.py | Structured research query generation |
| researcher.py | Evidence retrieval and selection |
| evaluator.py | Evidence scoring and retry recommendations |
| web_search.py | Web search and backend fallback |
| web_reader.py | Website and table extraction |
| retrieval.py | BM25 sentence ranking |
| relevance.py | Source relevance filtering |
| query_validator.py | Research query keyword validation |
| context_validator.py | Hardware context filtering |
| progress.py | Progress callback event generation |
| database.py | SQLite research session persistence |

## Research Workflow

1. The user submits a research objective.
2. The planning agent generates discovery, evidence and evaluation queries.
3. Queries are validated and repaired when necessary.
4. The search tool retrieves potential research sources.
5. Source relevance and domain limits are checked.
6. Website content and tables are extracted.
7. BM25 ranks candidate evidence.
8. Quality and hardware context filters reject unsuitable candidates.
9. The local LLM selects evidence using sentence identifiers.
10. The evaluator assesses relevance, completeness and specificity.
11. Python guardrails determine whether additional research is required.
12. The agent performs a bounded retry when appropriate.
13. A cited Markdown report is generated.
14. Citation identifiers are validated.
15. Reports, execution logs and research sessions are saved.

## Decision-Making

The research evaluator produces structured scores and identifies missing information.

Python guardrails enforce minimum source and evidence requirements.

The system currently permits one additional research round to limit execution time and resource consumption.

If evidence remains insufficient, the report explicitly warns the user rather than presenting a definitive conclusion.

## Persistent Memory

SQLite stores research sessions, source information and extracted evidence.

The database contains three primary tables:

- research_sessions
- research_sources
- research_evidence

Previous research can be accessed through the Streamlit history interface.

Persistent storage does not currently provide semantic memory retrieval or automatic reuse of historical evidence.

## Progress Tracking

The backend emits structured progress events through callback functions.

Each event includes:

- Current research stage
- Status message
- Milestone percentage
- Source count
- Evidence count
- Query count
- Timestamp

The Streamlit interface consumes these events and updates the progress bar, metrics and activity log.

## Reliability Considerations

Source text is treated as untrusted data in LLM prompts.

The application uses structured output parsing, evidence identifier validation, relevance filtering, bounded retries and citation identifier checks.

These safeguards reduce certain failure modes but do not guarantee factual correctness or complete protection against prompt injection.

## Deployment

The current implementation runs locally using Python, Streamlit, SQLite and Ollama.

No paid LLM API is required.

Future versions may introduce REST APIs, cloud deployment, semantic retrieval and more capable language models.