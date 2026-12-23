# Loom

A minimal terminal coding agent built from scratch in Python.

Loom is a lightweight, readable coding agent that strips away heavy frameworks to show how coding agents actually work under the hood: an LLM, a small set of tools, and a loop.

## Features

- **Autonomous tool-calling loop** — chains multiple steps on its own (e.g., reads a file before editing it)
- **Dynamic system prompt** — automatically builds tool descriptions and signatures from Python docstrings via `inspect`
- **Built-in tools**
  - `read_file` — read file contents
  - `list_files` — explore directories
  - `edit_file` — create new files or replace text inside existing files
- **Powered by Gemini** via the `google-genai` SDK (easy to swap providers in one function: `execute_llm_call`)

## How It Works

```mermaid
flowchart TB
    U["User Prompt (CLI)"] --> H["Conversation History"]
    P["prompts.py<br/>SYSTEM_PROMPT + Tool Signatures"] --> L["Gemini API<br/>execute_llm_call()"]
    H --> L
    L --> D{"Contains<br/>tool: name({...})?"}
    D -- "No" --> O["Print Final Reply"]
    O --> U
    D -- "Yes" --> R["TOOL_REGISTRY<br/>(tools.py)"]
    R --> T1["read_file"]
    R --> T2["list_files"]
    R --> T3["edit_file"]
    T1 & T2 & T3 --> FS["Local Filesystem"]
    FS --> TR["tool_result(JSON)"]
    TR --> H
```

## Project Structure

```text
loom/
├── src/loom/
│   ├── __init__.py    # Package marker
│   ├── main.py        # CLI entry point (loads .env and starts the loop)
│   ├── agent.py       # Core loop, tool-call parser, and Gemini API call
│   ├── tools.py       # Path resolver, file tools, and TOOL_REGISTRY
│   └── prompts.py     # System prompt builder
├── tests/             # Sandbox folder for testing edits
├── traces/            # Saved JSON session traces (gitignored, planned)
├── pyproject.toml     # Dependencies & `loom` CLI script
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13+
- [`uv`](https://docs.astral.sh/uv/)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### Setup

```bash
git clone <your-repo-url>
cd loom

# Install dependencies
uv sync

# Add your API key
# Create a .env file in the project root with:
# GEMINI_API_KEY=your_api_key_here
```

### Run

```bash
uv run loom
```

Press `Ctrl+C` or `Ctrl+D` to exit.

## Example Session

```text
you: edit tests/hello.py to print "loom can edit files!" instead
Assistant: tool: read_file({"filename": "tests/hello.py"})
read_file {'filename': 'tests/hello.py'}
/home/user/projects/loom/tests/hello.py
Assistant: tool: edit_file({"path": "tests/hello.py", "old_str": "print(\"hello from loom\")", "new_str": "print(\"loom can edit files!\")"})
edit_file {'path': 'tests/hello.py', 'old_str': 'print("hello from loom")', 'new_str': 'print("loom can edit files!")'}
Assistant: I have successfully edited `tests/hello.py` to print `"loom can edit files!"`.
```

## Roadmap

### Completed
- [x] Core agent loop & conversation history
- [x] Dynamic tool registry & prompt generation
- [x] `read_file`, `list_files`, and `edit_file` tools

### Quick Wins
- [ ] `bash` / `run_command` tool so Loom can run tests and verify edits
- [ ] Safety confirmation prompts (`[y/n]`) before destructive edits or shell commands
- [ ] Automatic retries on temporary API errors (e.g., `503`) and empty responses
- [ ] Cleaner error recovery (feed bad JSON, unknown tools, or missing files back as `tool_result`)

### Core Upgrades
- [ ] Session trace logging (`traces/`) to inspect raw turn-by-turn JSON
- [ ] Project context files (`AGENTS.md` / `LOOM.md`) auto-loaded into the system prompt
- [ ] Context management & conversation compaction for long sessions
- [ ] Better codebase search tools (`grep` / `glob`)

### Stretch Goals
- [ ] Native structured function calling via the SDK
- [ ] MCP (Model Context Protocol) tool support
- [ ] Streaming output & colored file diffs in the terminal
- [ ] Multi-provider support (OpenAI, Anthropic, local models via Ollama)
- [ ] Subagents for isolated tasks without cluttering main history
