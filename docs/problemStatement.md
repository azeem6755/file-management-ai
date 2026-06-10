# AI-Powered File Management & Resume Parsing Assistant

## 1. Project Overview & Context
This project is an AI-powered File Management and Resume Parsing Assistant. In modern recruitment, HR departments and hiring managers are often overwhelmed with high volumes of resumes submitted in various formats (PDF, DOCX, TXT). Manually opening, reading, searching, and summarizing these documents is inefficient and error-prone.

The goal of this project is to build a smart assistant that combines **local file system manipulation tools** with **Large Language Model (LLM) reasoning**. By exposing file system operations as tools to an LLM, we allow users to interact with, search, and extract value from local resume folders using natural language queries.

---

## 2. Core Problem We Are Solving
- **Unstructured Resume Data:** Resumes come in diverse formats (PDFs, Microsoft Word DOCX, plain text TXT) with varied structures.
- **Search & Retrieval Friction:** Standard file search tools only look for exact filename matches or simple text string matches, failing to understand semantically complex user intent.
- **Cognitive Load:** Reviewing every resume manually to check for qualifications (e.g., "resumes mentioning Python experience") and writing summaries takes significant time.

We solve these issues by building a unified Python-based utility that can parse documents, index files, and let an LLM act as an agent to read, filter, summarize, and query files on behalf of the user.

---

## 3. System Architecture & Workflows

```mermaid
graph TD
    User([User Query]) --> LLM[LLM Agent / Assistant]
    LLM -->|Identify Action & Parameters| ToolRouter{Tool Call Router}
    ToolRouter -->|read_file| FSTools[fs_tools.py]
    ToolRouter -->|list_files| FSTools
    ToolRouter -->|write_file| FSTools
    ToolRouter -->|search_in_file| FSTools
    FSTools -->|Read / Write / Search| LocalStorage[(Local Resume Folder)]
    LocalStorage -->|File Content / Metadata| FSTools
    FSTools -->|Return Dict/List JSON| LLM
    LLM -->|Synthesize Final Answer| User
```

---

## 4. Assignment Requirements

### Part A: Core File System Tools (60%)
Develop a Python module `fs_tools.py` containing robust file utilities with error handling:

1. **`read_file(filepath: str) -> dict`**
   - **Purpose:** Read resume files (`.pdf`, `.txt`, `.docx`) and extract their raw text content.
   - **Metadata Extraction:** Extract file information such as character count, word count, and file size.
   - **Error Handling:** Gracefully handle missing files, unsupported formats, or decoding errors, returning a clean dictionary with status information.

2. **`list_files(directory: str, extension: str = None) -> list`**
   - **Purpose:** List all files inside a target directory.
   - **Filtering:** Filter list results by a specified file extension (e.g., `.pdf`, `.txt`).
   - **Metadata:** Return a list of dictionaries containing file metadata (name, size in bytes, and last modified timestamp).

3. **`write_file(filepath: str, content: str) -> dict`**
   - **Purpose:** Write string content to a specified file path.
   - **Directory Creation:** Automatically create parent directories if they do not exist.
   - **Return Status:** Return a structured dictionary indicating success, file path, and size written, or failure details.

4. **`search_in_file(filepath: str, keyword: str) -> dict`**
   - **Purpose:** Perform case-insensitive search for a keyword in a given file.
   - **Context Extraction:** Return matches with a snippet of surrounding text (context) for ease of reading.
   - **Return Status:** Return a dictionary showing status, keyword, number of occurrences, and matching line contexts.

---

### Part B: LLM Integration (40%)
Develop an execution script/module `llm_file_assistant.py`:

1. **Agentic Tool Integration:**
   - Integrate the tools from `fs_tools.py` with an LLM of your choice (e.g., OpenAI's GPT models, Anthropic's Claude, Google's Gemini, or local models).
   - Use the LLM's **native tool-calling API** (function calling) to let the LLM decide which tool(s) to call based on the user's intent.

2. **Natural Language Interface:**
   - The assistant must map unstructured user requests to tool executions.
   - **Example Queries:**
     - *"Read all resumes in the resumes folder"*
     - *"Find resumes mentioning Python experience"*
     - *"Create a summary file for resume_john_doe.pdf"*

---

## 5. Directory Structure Reference
The project should follow a clean, modular structure:
```
file-management-ai/
├── README.md
├── requirements.txt         # Project dependencies (e.g., openai, PyPDF2, docx2txt)
├── fs_tools.py              # Part A: Core file system tools
├── llm_file_assistant.py    # Part B: LLM agent and prompt loop
├── docs/
│   └── problemStatement.md  # Project requirements and context
└── resumes/                 # Directory containing test resumes
```

---

## 6. Github Repository
The codebase for this assignment is maintained at:
[https://github.com/azeem6755/file-management-ai](https://github.com/azeem6755/file-management-ai)