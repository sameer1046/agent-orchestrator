"""LangGraph agent that discovers tools from the local MCP server."""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

NVIDIA_API_BASE = "https://integrate.api.nvidia.com/v1"
NVIDIA_MODEL = "openai/gpt-oss-20b"


def create_model() -> ChatOpenAI:
    """Create the NVIDIA OpenAI-compatible chat model without exposing the API key."""
    api_key = os.environ.get("NVIDIA_API_KEY")
    if not api_key:
        raise ValueError("NVIDIA_API_KEY environment variable is required")
    return ChatOpenAI(
        api_key=api_key,
        base_url=NVIDIA_API_BASE,
        model=NVIDIA_MODEL,
        temperature=0,
    )


def build_graph(model: BaseChatModel, tools: list[Any]):
    """Build a ReAct-style LangGraph using the supplied MCP-backed tools."""
    model_with_tools = model.bind_tools(tools)

    async def call_model(state: MessagesState) -> dict[str, Any]:
        response = await model_with_tools.ainvoke(state["messages"])
        return {"messages": [response]}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


async def run_agent(question: str, model: BaseChatModel, server_path: str | Path):
    """Connect to the MCP server, run one question, and return the message state."""
    client = MultiServerMCPClient(
        {
            "demo": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(Path(server_path).resolve())],
            }
        }
    )
    tools = await client.get_tools()
    graph = build_graph(model, tools)
    return await graph.ainvoke({"messages": [("user", question)]})


async def _main(question: str) -> None:
    model = create_model()
    server_path = Path(__file__).with_name("mcp_server.py")
    result = await run_agent(question, model, server_path)
    print(result["messages"][-1].content)


def main() -> None:
    """Parse the question and run the agent."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", help="Question for the LangGraph agent")
    args = parser.parse_args()
    asyncio.run(_main(args.question))


if __name__ == "__main__":
    main()
