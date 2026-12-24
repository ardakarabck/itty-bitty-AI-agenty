import datetime
from time import time
import requests
import os

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3.5:9b"

# 1st tool I added
def get_time() -> str:
    return datetime.datetime.now().strftime("%H:%M:%S")

# 2nd
def list_dir(path: str) -> str:
    return "\n".join(os.listdir(path))

#3rd which was the most enjoyable one so far
def read_file(path: str) -> str:
    with open(path) as f:
        return f.read()

# 4th now we have the memory finally
def save_note(text: str) -> str:
    with open("notes.txt", "a") as f:
        f.write(text + "\n")
    return "Saved."

# 5th this ain't a tool but a function 
def load_notes() -> str:
    if not os.path.exists("notes.txt"):
        return "No notes yet."
    with open("notes.txt") as f:
        return f.read()


TOOLS = [
    {
        "type": "function",
        "function": 
        {
            "name": "get_time",
            "description": "Get the current time with h:m:s format",  
            "parameters": 
            {
                "type": "object", 
                "properties": {}, 
                "required": []
            },
        },
    },
    {
        "type": "function",
        "function": 
        {
            "name": "list_dir",
            "description": "List the names of files and folders in a folder. Use this when the user asks what files exist or what is in a folder. Does not read file contents.",
            "parameters": 
            {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Folder to list, e.g. '.' for the current folder"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": 
        {
            "name": "read_file",
            "description": "Reads a file under a folder. Use this when the user asks what is the content of an existing file. Does not overwrite file contents.",
            "parameters": 
            {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Folder to read, e.g. '.' for the current folder"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": 
        {
            "name": "save_note",
            "description": "Save important information that could be useful for future work in a notes.txt file. Use when the user shares a lasting fact about themselves or asks to remember something.",
            "parameters": 
            {
                "type": "object",
                "properties": {"text": {"type": "string", "description": "The fact to save, as one short sentence, e.g. 'The user's favorite language is Python'"}},
                "required": ["text"],
            },
        },
    },
]

FUNCTIONS = {"get_time": get_time, "list_dir": list_dir, "read_file": read_file, "save_note" : save_note}

SYSTEM = "...your system prompt from before..."
messages = [{"role": "system", "content": SYSTEM + "\n\nThings you remember about the user:\n" + load_notes()}]

def ask():
    r = requests.post(URL, json={"model": MODEL, "messages": messages, "tools": TOOLS, "stream": False, "think": False})
    r.raise_for_status()
    return r.json()["message"]


while True:
    messages.append({"role": "user", "content": input("you> ")})
    for step in range(10):
        msg = ask()
        messages.append(msg)

        if not msg.get("tool_calls"):
            print("bot>", msg["content"])
            break
        
        for call in msg["tool_calls"]:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            print("[tool]", name)
            try:
                result = FUNCTIONS[name](**args)
            except Exception as e:
                result = f"Error: {e}"   # which variable holds the tool's name?
            messages.append({"role": "tool", "tool_name": name, "content": result})
    else:
        print("bot> Stopped: too many steps.")