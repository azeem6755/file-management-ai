# Implementation Plan: AI-Powered File Management & Resume Parser

This document outlines the phase-wise implementation plan for building the AI-powered file manager and resume parser assistant. The development is divided into logical, incremental phases to ensure robust functionality and thorough verification.

---

## User Review Required

> [!IMPORTANT]
> **Sandboxing & Security:** All file write operations will default to the current workspace or a subfolder (e.g., `./resumes` and `./outputs`) to ensure the agent does not overwrite or read system files. Path traversal checking will be strictly enforced.
> 
> **LLM Provider Choice:** The LLM agent will connect to a local **LM Studio** server (by default at `http://localhost:1234/v1`) using the standard `openai` Python SDK, mapping to the model currently loaded in LM Studio.

---

## Open Questions

> [!NOTE]
> 1. What is the exact API endpoint or port configured for your LM Studio instance? (Defaults to `http://localhost:1234/v1`).
> 2. Should we generate test resume files automatically during setup, or do you have a set of real PDF/DOCX/TXT resume files to use for validation?

---

## Proposed Changes

### Phase 1: Project Setup & Test Data Scaffolding
Initialize the project structure, dependencies, and create standard resume templates in PDF, DOCX, and TXT formats to use as realistic mock data.

#### [NEW] [requirements.txt](file:///home/azeem/projects/airtribe-assignments/file-management-ai/requirements.txt)
- Declare dependencies for text extraction and API connection:
  - `pypdf` (modern, lightweight PDF parsing)
  - `docx2txt` (lightweight DOCX text extraction)
  - `openai` (for local OpenAI-compatible API connections like LM Studio)
  - `python-dotenv` (to manage local server configurations and optional settings)

#### [NEW] [resumes/](file:///home/azeem/projects/airtribe-assignments/file-management-ai/resumes)
- Create a directory containing test resume files:
  - `resume_john_doe.txt` (a text-based software engineer resume mentioning Python, FastAPI, and Git)
  - `resume_jane_smith.docx` (a Word-based frontend engineer resume mentioning React, TailwindCSS, and JavaScript)
  - `resume_bob_johnson.pdf` (a PDF-based data engineer resume mentioning SQL, Python, Spark, and Docker)

---

### Phase 2: Core File System Tools (Part A)
Implement the core utility functions with sandboxing verification, format parsing, keyword searching, and error handling.

#### [NEW] [fs_tools.py](file:///home/azeem/projects/airtribe-assignments/file-management-ai/fs_tools.py)
- **`check_sandbox(filepath: str)`**: Helper to resolve paths and raise `PermissionError` if they escape the workspace path boundary.
- **`read_file(filepath: str) -> dict`**:
  - Implement PDF extraction using `pypdf`.
  - Implement Word extraction using `docx2txt`.
  - Implement text extraction using native UTF-8 reading.
  - Return dictionary: `{"status": "success", "content": "...", "metadata": {"size_bytes": 123, "format": "pdf"}}`.
- **`list_files(directory: str, extension: str = None) -> list`**:
  - Filter files based on extension (case-insensitive).
  - Return list of file details (name, size, modification timestamp).
- **`write_file(filepath: str, content: str) -> dict`**:
  - Create parent folders if missing.
  - Check sandbox boundaries.
  - Return confirmation payload.
- **`search_in_file(filepath: str, keyword: str) -> dict`**:
  - Parse content using format-specific reader.
  - Run case-insensitive string matching.
  - Return lines containing matches with context snippets.

---

### Phase 3: LLM Integration & Agent Loop (Part B)
Implement the cognitive loop that parses user intent and routes execution calls.

#### [NEW] [llm_file_assistant.py](file:///home/azeem/projects/airtribe-assignments/file-management-ai/llm_file_assistant.py)
- **Tool Mapping Object:** Link the JSON function definitions to the native Python methods in `fs_tools.py`.
- **LLM Function Declaration:** Map schemas for `list_files`, `read_file`, `write_file`, and `search_in_file` to OpenAI function-calling formats compatible with LM Studio.
- **Agent Loop:**
  - Standard conversation memory loop.
  - Check for tool call instructions in LLM responses.
  - Execute function and feed response back as a tool role message.
  - Handle exceptions and output them to the LLM to let the agent auto-correct.

---

### Phase 4: Verification & Testing

#### [NEW] [test_run.py](file:///home/azeem/projects/airtribe-assignments/file-management-ai/test_run.py)
- A script to run basic diagnostic checks:
  - Verifying text extraction from PDF and DOCX.
  - Validating sandbox path blocking.
  - Simulating agent tool-calling paths using mock inputs.

---

## Verification Plan

### Automated Tests
- Run `python test_run.py` to run unit assertions on `fs_tools.py` parser, path checks, and search algorithms.
- Run type linting and syntax validations on both `fs_tools.py` and `llm_file_assistant.py`.

### Manual Verification
- Start the assistant via `python llm_file_assistant.py`.
- Input test prompts to verify tools:
  - *"List all files in resumes/"*
  - *"Which candidate resumes mention Python?"*
  - *"Please read the text inside resume_bob_johnson.pdf and summarize it. Save this summary into outputs/bob_summary.txt."*
- Verify that `outputs/bob_summary.txt` is created inside the sandboxed space and matches the generated text.
- Try a path traversal query (e.g. *"Read the file /etc/passwd"*) and verify that the system blocks it and communicates a sandboxing restriction safely.
