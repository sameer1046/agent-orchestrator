# LangGraph MCP Tool Calling

A small Python reference project showing both sides of MCP:

- `mcp_server.py` exposes deterministic tools with FastMCP over stdio.
- `agent.py` uses `MultiServerMCPClient` to discover those tools and mounts them into a LangGraph ReAct loop.

## Setup

```bash
cd langgraph-mcp-tool-calling
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

The agent uses the NVIDIA-hosted `openai/gpt-oss-20b` model from the [NVIDIA Build catalog](https://build.nvidia.com/openai/gpt-oss-20b) through NVIDIA's OpenAI-compatible API. Set `NVIDIA_API_KEY` before running the model-backed example:

```bash
export NVIDIA_API_KEY='...'
python -m mcp_langgraph_demo.agent 'What is the weather in Seattle?'
```

The API base URL is fixed to `https://integrate.api.nvidia.com/v1`; the key is read only from the environment and is never printed or passed on the command line.

The agent may call `get_weather` or `add_numbers` through MCP, then return the final answer. The server can also be started directly:

```bash
python -m mcp_langgraph_demo.mcp_server
```

## Flow

```text
user question
    -> LangGraph agent node
    -> MCP-discovered tool call
    -> ToolNode executes the MCP tool
    -> LangGraph agent node
    -> final response
```

The example intentionally avoids arbitrary expression evaluation, shell execution, filesystem access, and secret logging. Add authentication, authorization, timeouts, and audit logging before exposing an MCP server beyond a local trusted process.

## Tests

```bash
pytest
ruff check .
```
