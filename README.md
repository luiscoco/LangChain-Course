# LangChain Masterclass: The 250-Prompt Method

Course materials for **Learn LangChain in 250 Prompts**: LangChain 1.x and LangGraph, from your first model call to a deployed, tested agent. It has 15 sections, 120 lectures and 250 prompts, with every prompt paired with runnable code.

Each prompt unit has three parts:

1. **A learn prompt** you send to Claude to learn the concept.
2. **A code file** in `course_code/` that shows it.
3. **The real output** of that code, from a live run with Claude Haiku 5.5.

## The documents

| File | What it is |
|---|---|
| `LangChain - Course (Part 1).docx` / `(Part 2).docx` | The full course: 120 lectures with explanations, code, outputs and infographics. Part 1 is Sections 1–7, Part 2 is Sections 8–15. |
| `Learn LangChain in 250 Prompts.docx` | The 250 prompts to send to Claude, section by section. |
| `Learn LangChain in 250 Prompts - Illustrated (Part 1).docx` / `(Part 2).docx` | The same prompts, each with its one-page infographic. |
| `Learn LangChain in 250 Prompts - Infographics (Part 1).pptx` / `(Part 2).pptx` | One slide per prompt, with the prompt in the speaker notes. |
| `LangChain - Student Setup Guide.docx` | Install Python, VS Code and LangChain, and make your first model call. |
| `LangChain - Main Features.docx` | Why LangChain exists, its licence, enterprise support and costs, and how it compares with LangGraph and Pydantic AI. |

The large files are split into two parts to stay under GitHub's 50 MB file limit.

## The 15 sections

| # | Section | Code folder |
|---|---|---|
| 1 | Welcome and Setup | `course_code/s01_welcome` |
| 2 | Python Foundations for LangChain | `course_code/s02_python` |
| 3 | Chat Models and Messages | `course_code/s03_chat_models` |
| 4 | Prompt Templates and LCEL | `course_code/s04_prompts_lcel` |
| 5 | Structured Output | `course_code/s05_structured_output` |
| 6 | Tools | `course_code/s06_tools` |
| 7 | Agents with create_agent | `course_code/s07_agents` |
| 8 | Middleware and Human in the Loop | `course_code/s08_middleware` |
| 9 | Memory and Context | `course_code/s09_memory` |
| 10 | Documents, Embeddings and Vector Stores | `course_code/s10_documents` |
| 11 | RAG: Chat with Your Documents | `course_code/s11_rag` |
| 12 | LangGraph: Stateful Workflows | `course_code/s12_langgraph` |
| 13 | Multi-Agent Systems and MCP | `course_code/s13_multi_agent` |
| 14 | Testing, Evals and LangSmith | `course_code/s14_testing` |
| 15 | Production and Capstone Project | `course_code/s15_production` |

Code files are named after their prompt number, for example `p187_loop.py` is prompt #187. The sample data for the shop used in the examples, Lumen Books, is in `course_code/data`.

## Run the code

You need **Python 3.11 or newer** and an Anthropic API key from console.anthropic.com. On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install langchain langchain-anthropic python-dotenv
$env:ANTHROPIC_API_KEY = "sk-ant-...your key..."
python hello_langchain.py
```

On macOS or Linux, activate with `source .venv/bin/activate` and set the key with `export ANTHROPIC_API_KEY="sk-ant-..."`. The key lasts until you close the terminal; to keep it for good, run `setx ANTHROPIC_API_KEY "sk-ant-..."` once and reopen the terminal (on macOS or Linux, add the `export` line to `~/.zshrc` or `~/.bashrc`). The lesson files read the key from the environment, not from `.env`. Never commit it: `.env.example` shows the names of all the keys the course uses, and `.env` is in `.gitignore`.

Then run any lesson from the repository folder, for example:

```powershell
python course_code\s01_welcome\p001_structured_demo.py
```

The course uses **Claude Haiku 5.5**, the cheapest Claude model. Running every example once costs about $0.04.

Later sections need a few more packages. Install them when you get there, or all at once:

```powershell
pip install grandalf langgraph-checkpoint-sqlite langchain-chroma langchain-ollama pypdf beautifulsoup4 rank-bm25 langchain-mcp-adapters pytest fastapi uvicorn
```

The embedding lessons (Sections 10 and 11, and the capstone in Section 15) run a free local embedding model through [Ollama](https://ollama.com). Install Ollama, then pull the two models the course uses (prompt #44 also chats with `llama3.2`):

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2
```

The LangSmith lessons (Section 14) need a free LangSmith key. The pgvector lesson (prompt #161) needs `langchain-postgres` and PostgreSQL running in Docker. `.env.example` lists the settings for both.

## How the documents are built

The documents are generated, not written by hand:

- `_course_doc/course_content.ps1` holds all 120 lectures; `build_course.ps1` turns them into the course docx.
- `_course_doc/live_run.py` runs every code file against the real model and saves the outputs in `_course_doc/live_outputs/`.
- `infographics/` builds the lecture and prompt infographics (HTML rendered to PNG with headless Microsoft Edge), and the prompts, illustrated docx and pptx files.

---

LangChain and the LangChain logo are trademarks of LangChain, Inc. This course is independent and not endorsed by LangChain, Inc.
