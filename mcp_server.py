import datetime
from mcp.server import MCPServer

mcp = MCPServer("itty-bitty-tools")


@mcp.tool()
def get_time()-> str:
    """This tool is to determine the curren time. Return the current time in H:M:S format"""
    return datetime.datetime.now().strftime("%H:%M:%S")


if __name__ == "__main__":
    mcp.run()