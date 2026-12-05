# MCP integration

`app/mcp/server.py` exposes only curated synthetic knowledge search. `client.py` provides stdio session setup. Arbitrary filesystem and shell tools are not exposed. Per-caller authorization and durable MCP-call audit are not yet integrated; treat MCP as an optional prototype until these controls and protocol tests are complete.
