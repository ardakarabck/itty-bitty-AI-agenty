import asyncio
from mcp import Client
from mcp_server import mcp


async def main():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        for tool in tools.tools:
            print(tool.name, "|", tool.description, "|", tool.input_schema)
        result = await client.call_tool("get_time", {})
        print(result.content[0].text)
        result = await client.call_tool("list_dir", {"path": "."})
        print(result.content[0].text)


asyncio.run(main())