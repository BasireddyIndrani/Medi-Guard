# MediGuard

MediGuard is an AI-powered medical report simplifier and jargon translation safety assistant. It helps patients understand complex clinical records, lab charts, and physician notes by converting them into clear, plain language while checking for emergency symptoms, providing dictionary definitions, performing medical accuracy audits, and appending legal/clinical compliance disclaimers.

## Key Features

- **Ingestion & Text Extraction**: Seamlessly upload medical documents in PDF format or paste raw clinical notes directly.
- **Safety Triage (Guard Agent)**: Screens patient reports and clinical inputs for critical, life-threatening symptoms and emergency indicators.
- **Jargon Translation (Translator Agent)**: Uses local LLMs to translate dense clinical terminology into clear, patient-friendly explanations.
- **Medical Dictionary Lookup**: Explains specific jargon terms found in the text using a localized glossary of Cardiology, Neurology, Pulmonology, Gastroenterology, Orthopedics, Endocrinology, Dermatology, and Emergency Medicine terms.
- **AI Audit Report (Auditor Agent)**: Audits the simplified summary against the original medical text to ensure accuracy, detect clinical omissions, and prevent hallucinations.
- **Compliance & Guidance (Disclaimer Agent)**: Attaches professional medical disclaimers to remind patients that the AI report is for informational purposes and is not a substitute for clinical advice.
- **Dual Export Options**: Download the final patient report in standard plain text (`.txt`) or format-preserved PDF (`.pdf`).

## System Architecture

The multi-agent execution pipeline is coordinated as a stateful graph using LangGraph:

```mermaid
graph TD
    Start[User Upload / Input] --> GuardAgent[Guard Agent: Safety & Suitability]
    GuardAgent -->|Safe| TranslatorAgent[Translator Agent: Simplify Jargon]
    GuardAgent -->|Unsafe/Emergency| Emergency[Emergency Alert / Reject]
    TranslatorAgent --> DictionaryAgent[Dictionary Agent: Scan & Define Jargon]
    DictionaryAgent --> AuditorAgent[Auditor Agent: Medical Accuracy Check]
    AuditorAgent --> DisclaimerAgent[Disclaimer Agent: Add Warnings/Disclaimers]
    DisclaimerAgent --> ReportGenerator[Report Generator: Compile Final Summary]
    ReportGenerator --> Output[Final Simplified Summary & Export]
```

## Folder Structure

```text
├── agents/                  # Multi-agent prompt execution and decision logic
│   ├── guard_agent.py       # Screens input for safety and emergency conditions
│   ├── translator_agent.py  # Translates complex medical terminology to plain language
│   ├── dictionary_agent.py  # Performs dictionary lookups and resolves medical glossary
│   ├── auditor_agent.py     # Reviews output for accuracy and potential safety issues
│   ├── disclaimer_agent.py  # Appends localized disclaimers and guidance
│   └── report_generator.py  # Compiles and formats the final structured report
├── graph/                   # LangGraph orchestration
│   ├── builder.py           # Constructs and compiles the state graph
│   ├── router.py            # Contains conditional edge logic
│   └── state.py             # Defines the MedicalState schema
├── tools/                   # Utility helpers and APIs used by agents
│   ├── pdf_reader.py        # Extracts text from uploaded PDFs using PyMuPDF (PyMuPDF)
│   └── dictionary_lookup.py # Core dictionary scanning matching logic
├── prompts/                 # System prompt templates
│   ├── guard.md
│   ├── translator.md
│   ├── auditor.md
│   └── disclaimer.md
├── data/                    # JSON assets used by lookup tools
│   ├── medical_dictionary.json # JSON medical terminology reference dictionary
│   └── emergency_keywords.json   # JSON immediate emergency keyword list
├── app.py                   # Streamlit UI Dashboard Interface
├── .env                     # Local environment configuration
├── .gitignore               # Ignored files for Git
└── requirements.txt         # Pre-configured package requirements
```

## Tech Stack

- **Frontend**: Streamlit
- **Agent Orchestration**: LangGraph
- **AI Integration**: LangChain / LangChain-Ollama
- **Local Language Model**: Ollama (`qwen2.5:1.5b`)
- **PDF Extraction**: PyMuPDF (fitz)
- **PDF Generation**: ReportLab
- **Programming Language**: Python 3.10+

## Setup & Execution

### 1. Install Dependencies
Make sure you have Python 3.10+ and packages installed:
```bash
pip install -r requirements.txt
```

### 2. Configure local LLM via Ollama
- Download and run Ollama from [ollama.com](https://ollama.com).
- Pull the default configured model:
  ```bash
  ollama pull qwen2.5:1.5b
  ```

### 3. Configure local Environment
Create a `.env` file in the project root:
```ini
OLLAMA_MODEL=qwen2.5:1.5b
OLLAMA_BASE_URL=http://localhost:11434
```

### 4. Run the Streamlit Dashboard
```bash
streamlit run app.py
```
