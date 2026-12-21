import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server = StdioServerParameters(
        command="python",
        args=["-m", "ai_agent.mcp.mcp_server"]
    )

    async with stdio_client(server, errlog=sys.stderr) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("MCP Connected!", flush=True)

            tools = await session.list_tools()

            print("\nAvailable Tools:", flush=True)

            for tool in tools.tools:
                print(tool.name, flush=True)

            print("\nCalling Knowledge Base Tool...", flush=True)

            result = await session.call_tool(
                "knowledge_base_search",
                arguments={
                    "query": "What is the return policy?"
                }
            )

            print("\nTool Response:", result, flush=True)


if __name__ == "__main__":
    asyncio.run(main())