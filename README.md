# AI Research Assistant Agent

A local-first autonomous AI research assistant that plans research tasks, searches the web, retrieves relevant evidence, evaluates information quality, and generates cited research reports.

The system runs using a locally hosted large language model through Ollama, without requiring paid LLM APIs.

**Version:** 1.0.0 — MVP

## Features

- Autonomous research planning
- Multi-query web search
- Automatic search query validation and repair
- Website content and table extraction
- BM25-based evidence retrieval
- Technical relevance filtering
- Hardware context validation
- Automated research evaluation
- Autonomous research retry mechanism
- Citation ID validation
- Markdown report generation
- JSON research execution logs
- SQLite persistent research history
- Interactive Streamlit interface
- Live progress tracking and activity logs

## System Architecture

```mermaid
flowchart TD
    A[User Research Topic] --> B[Planning Agent]
    B --> C[Query Validator]
    C --> D[Web Search Tool]
    D --> E[Source Relevance Filter]
    E --> F[Website Reader]
    F --> G[BM25 Evidence Retrieval]
    G --> H[Evidence and Context Validation]
    H --> I[Research Evaluator]
    I --> J{Evidence Sufficient?}
    J -->|No - Retry Available| C
    J -->|Yes or Retry Limit Reached| K[Report Generation]
    K --> L[Citation ID Validation]
    L --> M[SQLite Database]
    L --> N[Markdown and JSON Reports]
    M --> O[Streamlit Interface]
    N --> O
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Qwen2.5 1.5B | Local language model |
| Ollama | LLM inference |
| DDGS | Web search |
| Requests | HTTP requests |
| BeautifulSoup4 | Website content extraction |
| BM25 | Evidence ranking |
| SQLite | Persistent research storage |
| Streamlit | Web-based user interface |
| Git | Version control |

## Project Structure

```text
ai_research_agents/
├── agents/
│   ├── __init__.py
│   ├── planner.py
│   ├── researcher.py
│   └── evaluator.py
├── tools/
│   ├── __init__.py
│   ├── web_search.py
│   ├── web_reader.py
│   ├── retrieval.py
│   ├── relevance.py
│   ├── query_validator.py
│   ├── context_validator.py
│   └── progress.py
├── memory/
│   ├── __init__.py
│   └── database.py
├── docs/
├── app.py
├── main.py
├── llm.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

### 1. Prerequisites

- Python
- Git
- Ollama
- Internet connection for web research

The development environment was tested using Python 3.15.0 on Windows.

### 2. Create a virtual environment

```powershell
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Install the local language model

Install Ollama from https://ollama.com and execute:

```powershell
ollama pull qwen2.5:1.5b
```

Ensure the Ollama service is running before starting the application.

## Running the Application

### Streamlit interface

```powershell
python -m streamlit run app.py
```

Open the application at:

http://localhost:8501

### Command-line interface

```powershell
python main.py
```

Enter a research topic when prompted.

## Example Research Topics

- Best lightweight object detection models for CPU inference
- Comparison of SQLite and PostgreSQL
- Advantages and limitations of retrieval augmented generation
- Comparison of TensorFlow Lite and ONNX Runtime for CPU inference

## Experimental Results

The following results were recorded during local prototype testing.

| Research Topic | Sources | Evaluator Score | Execution Time |
|---|---:|---:|---:|
| Lightweight CPU object detection | 2 | 7.0/10 | 113.14 s |
| SQLite vs PostgreSQL | 3 | 5.67/10 | 129.73 s |
| Retrieval augmented generation | 3 | 6.0/10 | 118.57 s |
| SQLite vs PostgreSQL — UI test | 3 | 7.0/10 | 124.65 s |

All four sessions completed and were saved to SQLite.

The automated evaluator marked the evidence insufficient in these sessions. Evaluation scores are internal model assessments and should not be interpreted as independently measured research accuracy.

## Research Outputs

The application generates:

- Markdown research reports
- JSON execution logs
- Source references
- Collected evidence
- Evaluation results
- Missing information
- Research execution statistics

Generated reports and the local SQLite database are excluded from version control.

## Agentic AI Concepts

This project demonstrates:

- Goal-oriented research planning
- Tool orchestration
- Evidence retrieval
- Automated decision-making
- Feedback-driven research retries
- Persistent memory
- Human-readable reporting

The research workflow is implemented using Python orchestration and local LLM calls rather than an external agent framework.

## Known Limitations

- Small language models may select irrelevant or incomplete evidence.
- Automated evaluation can be inconsistent.
- Some websites restrict automated access.
- Different URLs may represent the same underlying research paper.
- Sentence-level hardware validation can reject relevant evidence when context appears in neighboring sentences.
- Citation validation checks reference identifiers, not factual correctness or claim-level support.
- Progress percentages represent workflow milestones rather than precise remaining execution time.
- Internet access is required for web research.
- Fresh installation on other operating systems and Python versions has not yet been validated.

This application is an experimental research assistant and should not be treated as an authoritative source of verified information.

## Future Improvements

- Semantic embeddings and vector search
- Hybrid semantic and BM25 retrieval
- Context-aware paragraph retrieval
- Source credibility assessment
- Research paper deduplication
- Claim-level citation verification
- PDF document extraction
- Multiple local language model support
- REST API integration
- Automated testing and deployment

## Author

**Abbiramana S**

AI/ML and Agentic AI Developer — Portfolio Project

Built as a practical exploration of autonomous research systems, local language models, information retrieval and Python application development.

## Application Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Live Research Progress
![Research Progress](docs/screenshots/research_progress.png)

### Research Results
![Research Results](docs/screenshots/research_results.png)