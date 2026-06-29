# MediGuard Flow

MediGuard Flow is an Agentic AI application built using Streamlit, LangGraph, LangChain, Ollama, PyMuPDF, and python-dotenv. It facilitates the ingestion, translation, auditing, and disclaimer generation of complex medical records and patient inputs.

## Project Architecture

The system uses a multi-agent workflow coordinated using LangGraph to analyze complex medical texts and produce simplified summaries for patients:

```mermaid
graph TD
    Start[User Upload / Input] --> GuardAgent[Guard Agent: Safety & Suitability]
    GuardAgent -->|Safe| TranslatorAgent[Translator Agent: Simplify Jargon]
    GuardAgent -->|Unsafe/Emergency| Emergency[Emergency Alert / Reject]
    TranslatorAgent --> AuditorAgent[Auditor Agent: Medical Accuracy Check]
    AuditorAgent -->|Audit Pass| DisclaimerAgent[Disclaimer Agent: Add Warnings/Disclaimers]
    AuditorAgent -->|Audit Fail| TranslatorAgent
    DisclaimerAgent --> Output[Final Simplified Summary]
```

## Folder Structure

```text
├── agents/                  # Multi-agent prompt execution and decision logic
│   ├── guard_agent.py       # Screens input for safety and emergency conditions
│   ├── translator_agent.py  # Translates complex medical terminology to plain language
│   ├── auditor_agent.py     # Reviews output for accuracy and potential safety issues
│   └── disclaimer_agent.py  # Appends localized disclaimers and guidance
├── graph/                   # LangGraph orchestration
│   ├── builder.py           # Constructs the state graph
│   ├── router.py            # Contains conditional edge logic
│   └── state.py             # Defines the AgentState schema
├── tools/                   # Utility helpers and APIs used by agents
│   ├── pdf_reader.py        # Extracts text from uploaded PDFs using PyMuPDF
│   ├── medical_dictionary.py# Dictionary-based jargon checks and definitions
│   └── emergency_checker.py # Immediate emergency keyword scanner
├── prompts/                 # System prompt templates
│   ├── guard.md
│   ├── translator.md
│   ├── auditor.md
│   └── disclaimer.md
├── data/                    # JSON assets used by lookup tools
│   ├── medical_dictionary.json
│   └── emergency_keywords.json
├── assets/                  # App assets (images, logos)
├── output/                  # Logged outputs or reports
├── app.py                   # Streamlit Web Interface
├── .env                     # Configuration file
├── .gitignore               # Ignored files for Git
└── requirements.txt         # Pre-configured package requirements
```

## Setup and Running

1. **Install Dependencies**:
   Ensure you have Python 3.10+ and packages installed.
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Ollama**:
   - Install Ollama from [ollama.com](https://ollama.com).
   - Pull the configured model (e.g., Qwen 2.5):
     ```bash
     ollama pull qwen2.5:1.5b
     ```
   - Ensure the Ollama service is running.

3. **Environment Setup**:
   Create a `.env` file (copied from `.env` template):
   ```ini
   OLLAMA_MODEL=qwen2.5:1.5b
   OLLAMA_BASE_URL=http://localhost:11434
   ```

4. **Run the Streamlit App**:
   ```bash
   streamlit run app.py
   ```
