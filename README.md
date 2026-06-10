# AI-Powered File Management & Resume Parsing Assistant

An intelligent, sandboxed file assistant that integrates local document parsing utilities (TXT, PDF, Word/DOCX) with a Large Language Model (LLM) running locally on **LM Studio**. It enables recruiters and hiring managers to interact with local folders of unstructured resumes using natural language.

---

## 🚀 Key Features

- **Format Parsing:** Extract structured text content and metadata from `.txt`, `.pdf` (using `pypdf`), and `.docx` (using `docx2txt`) documents.
- **Sandboxing Guardrails:** All file operations (list, read, write, search) are protected against path traversal attacks. Attempts to access system files or folders outside the project workspace are blocked.
- **Natural Language Assistant:** Multi-turn conversational agent powered by a local LM Studio server.
- **Self-Correction capabilities:** If a tool call fails (e.g. spelling errors, file location mismatch), the agent automatically lists directories and retries.
- **Contextual Search:** Case-insensitive phrase and keyword search that extracts matching lines with indices and contexts.

---

## 📁 Repository Directory Structure

```
file-management-ai/
├── README.md                # General documentation and setup guide
├── requirements.txt         # Project dependencies
├── fs_tools.py              # Core file system tools (Part A)
├── llm_file_assistant.py    # LLM integration & CLI agent loop (Part B)
├── test_run.py              # Unit/integration test script
├── resumes/                 # Directory containing mock test resumes
│   ├── resume_john_doe.txt
│   ├── resume_jane_smith.docx
│   └── resume_bob_johnson.pdf
├── outputs/                 # Default directory for generated summaries/reports
└── docs/
    ├── problemStatement.md  # Original task specifications and problem context
    ├── architecture.md      # Detailed system architecture and schemas
    └── implementation_plan.md # Development execution roadmap
```

---

## 🛠️ Setup & Installation

### 1. Prerequisites
- Python 3.10 or higher.
- [LM Studio](https://lmstudio.ai/) installed and running.

### 2. Configure LM Studio
1. Open LM Studio.
2. Download and load a model supporting function calling (e.g., `google/gemma-4-e4b`, `Llama 3` or similar tool-capable models).
3. Start the **Local Server** inside LM Studio (default port: `1234`).

### 3. Install Dependencies
Set up a Python virtual environment and install dependencies:
```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

---

## 🎯 Usage & Verification

### 1. Run Automated Unit Tests
Verify that all core parsing utilities, search features, and sandbox boundaries work correctly:
```bash
python test_run.py
```

### 2. Launch the AI File Assistant CLI
Start the interactive command-line interface:
```bash
python llm_file_assistant.py
```

### 3. Run One-Shot Queries
You can run the assistant to execute single queries directly from your terminal:
```bash
# List all resumes
python llm_file_assistant.py "List all files in resumes/"

# Find candidates matching requirements
python llm_file_assistant.py "Which candidates have Python experience?"

# Read and summarize resumes
python llm_file_assistant.py "Create a summary file for resume_bob_johnson.pdf and save it to outputs/bob_summary.txt"
```

---

## 🛡️ Security & Sandboxing

The agent enforces sandbox restrictions. Operations attempting to read or write files outside the workspace root are immediately rejected:
```bash
python llm_file_assistant.py "Read the file /etc/passwd"
# Output:
# Access Denied: Path '/etc/passwd' resolves to '/etc/passwd', which is outside the sandbox.
```

---

## 📖 Deep Dive Documentation

For comprehensive information about the system architecture, tool calling interfaces, and planning:
- Detailed Architecture & Diagrams: See [docs/architecture.md](docs/architecture.md)
- Phase-wise Implementation Details: See [docs/implementation_plan.md](docs/implementation_plan.md)
