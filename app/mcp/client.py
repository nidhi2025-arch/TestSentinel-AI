"""MCP client factory for explicitly configured MCP transports."""

from contextlib import asynccontextmanager


@asynccontextmanager
async def connect_stdio(command: str, args: list[str]):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    parameters = StdioServerParameters(command=command, args=args)
    async with stdio_client(parameters) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            yield session
