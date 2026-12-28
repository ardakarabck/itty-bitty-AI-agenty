import datetime
import os
import embed
from mcp.server import MCPServer

mcp = MCPServer("itty-bitty-tools")


@mcp.tool()
def get_time()-> str:
    """This tool is to determine the current time. Return the current time in H:M:S format"""
    return datetime.datetime.now().strftime("%H:%M:%S")

@mcp.tool()
def list_dir(path: str) -> str:       # what type is a path?
    """Lists the directories/folders and files under a specified folder"""
    return "\n".join(os.listdir(path))


@mcp.tool()                              # what makes this function a tool?
def read_file(path: str) -> str:
    """Reads a file. Doesn't make any changes to files."""
    with open(path) as f:
        return f.read()

@mcp.tool()
def search_docs(query: str) -> str:
    """
    Search the user's mammal document. ALWAYS call this before answering any question about mammals, even if you think you know the answer. 
    If the answer is not in the results, say you don't know. Mention the page number in your answer.
    """
    return embed.search_docs(query)            # which function in embed.py does the search?


if __name__ == "__main__":
    mcp.run()