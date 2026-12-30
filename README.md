# YouTube Shorts Viral Testing Agent (MCP)
Local MCP server built with Python and FastMCP (mcp==1.30.0) for Claude Desktop.

## Tools
- score_short_idea: Scores a Short idea (0-100) and generates A/B hook variants.
- generate_test_matrix: Builds a 3-variant testing matrix and retention checklist.
- log_short_result: Logs actual metrics locally and returns a verdict.

## Setup
uv run shorts_viral_agent.py
