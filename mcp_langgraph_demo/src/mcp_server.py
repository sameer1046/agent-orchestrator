"""MCP server exposing safe, deterministic example tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("demo-tools")

_WEATHER = {
    "seattle": "Cool and rainy, 12°C.",
    "austin": "Warm and sunny, 27°C.",
    "new york": "Mild with partial clouds, 18°C.",
}


@mcp.tool()
def get_weather(city: str) -> str:
    """Return a demo weather report for a supported city."""
    normalized_city = city.strip().casefold()
    if not normalized_city:
        return "City is required."
    return _WEATHER.get(normalized_city, f"No demo weather data is available for {city.strip()}.")


@mcp.tool()
def add_numbers(left: float, right: float) -> float:
    """Add two numbers without evaluating user-provided expressions."""
    return left + right


def main() -> None:
    """Run the MCP server over stdio for an MCP client."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
