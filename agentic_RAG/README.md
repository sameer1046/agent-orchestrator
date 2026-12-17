# Agentic RAG with LangGraph and MCP

A Python reference project showing agentic retrieval and both sides of MCP:

- `src/mcp_server.py` exposes deterministic tools with FastMCP over stdio.
- `src/agent.py` uses `MultiServerMCPClient` to discover those tools and mounts them into a LangGraph ReAct loop.
- `src/retrieval.py` loads bounded local Markdown/text chunks into an in-process lexical index.
- The agent can choose the local `search_knowledge` retrieval tool alongside MCP tools.
- `doc/` contains citation-ready documents used by the default index.

## Setup

```bash
cd agentic_RAG
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

The agent uses the NVIDIA-hosted `openai/gpt-oss-20b` model from the [NVIDIA Build catalog](https://build.nvidia.com/openai/gpt-oss-20b) through NVIDIA's OpenAI-compatible API. Set `NVIDIA_API_KEY` before running the model-backed example:

```bash
export NVIDIA_API_KEY='...'
python -m agent 'What is the weather in Seattle?'
```

The API base URL is fixed to `https://integrate.api.nvidia.com/v1`; the key is read only from the environment and is never printed or passed on the command line.

The agent may call `search_knowledge`, `get_weather`, or `add_numbers`, then return the final answer with source excerpts. The server can also be started directly:

```bash
python -m mcp_server
```

## Flow

```text
user question
    -> LangGraph agent node
    -> retrieval or MCP tool decision
    -> ToolNode executes the selected tool
    -> LangGraph agent node
    -> final response
```

The RAG index only reads `.md` and `.txt` files from the local `doc/` directory. It does not execute document content or fetch user-supplied URLs. The example intentionally avoids arbitrary expression evaluation, shell execution, and secret logging. Add authentication, authorization, timeouts, audit logging, and document access-control filtering before exposing an agent beyond a local trusted process.

## Tests

```bash
pytest
ruff check .
```
