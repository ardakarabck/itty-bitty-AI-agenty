import asyncio
import json
import os
import requests
from mcp import Client, StdioServerParameters


URL = "http://localhost:11434/api/chat"
MODEL = os.environ.get("MODEL", "qwen3.5:9b")
SERVER = StdioServerParameters(command="uv", args=["run", "mcp_server.py"])   # which file is your server?


def to_ollama(tool):
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
        },
    }

def ask(messages, tools):
    r = requests.post(URL, json={"model": MODEL, "messages": messages, "tools": tools, "stream": False, "think": False, "options": {"num_ctx": 16384, "temperature": 0}})
    r.raise_for_status()
    return r.json()["message"]


async def run(client, tools, messages, question):
    messages.append({"role": "user", "content": question})
    for step in range(10):
        msg = ask(messages, tools)
        messages.append(msg)
        if not msg.get("tool_calls"):
            return msg["content"]
        for call in msg["tool_calls"]:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            print("[mcp tool]", name)
            result = await client.call_tool(name, args)      # ask the server to run the tool
            text = "\n".join(c.text for c in result.content if c.type == "text")
            messages.append({"role": "tool", "tool_name": name, "content": text})   # what does the model need to see?
    return "Stopped: too many steps."

async def main():
    async with Client(SERVER) as client:
        listed = await client.list_tools()
        tools = [to_ollama(t) for t in listed.tools]
        messages = [{"role": "system", "content": """You are a helpful assistant with tools. Use your tools to solve problems yourself before asking the user.
        You don't know the current time or which files exist, so always use a tool for those. The current folder is "."
        If you can answer directly, such as simple math, translation or small talk, do not call any tool.
        For questions about mammals: always call search_docs first and answer only from its results. If they don't contain the answer, say so.
        End those answers with the file name and page number, like this: (mammal.pdf, page 4)."""}]

        print("tools:", [t["function"]["name"] for t in tools])
        while True:
            question = input("you> ")
            if question == "quit":
                break
            print("bot>", await run(client, tools, messages, question))


asyncio.run(main())