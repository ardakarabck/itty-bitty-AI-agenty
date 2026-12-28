import datetime
import requests
import os
import re
import subprocess
from embed import search_docs

URL = "http://localhost:11434/api/chat"
MODEL = os.environ.get("MODEL", "qwen3.5:9b")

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

# terminal commands
def run_command(command: str) -> str:
    print("The agent wants to run:", command)
    if input("Allow? [y/N] ").strip().lower() != 'y':   # which answer means yes?
        return "The user refused this command. Do not try it again."
    r = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
    return (r.stdout + r.stderr)[-4000:] or "Done, no output."

def run_tests() -> str:
    r = subprocess.run(["uv", "run", "pytest", "practice", "-q"], capture_output=True, text=True, timeout=60)
    return (r.stdout + r.stderr)[-6000:]

def write_file(path: str, content: str) -> str:
    full = os.path.realpath(path)
    allowed = os.path.realpath("practice")          # which folder may it write to?
    if not full.startswith(allowed + os.sep):
        return "Error: you can only write inside the practice folder."
    if os.path.basename(full).startswith("test_"):
        return "Error: you must not change the tests. Fix the code instead."
    print(f"--- new content for {path} ---\n{content}\n---")
    if input("Allow? [y/N] ").strip().lower() != "y":
        return "The user refused this change."
    with open(full, "w") as f:
        f.write(content)
    return "Saved. Run the tests again to check."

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
                "properties": {"path": {"type": "string", "description": "File to read, e.g. 'chat.py'"}},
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
    {
        "type": "function",
        "function": 
        {
            "name": "search_docs",
            "description": "Search the user's mammal document. ALWAYS call this before answering any question about mammals, even if you think you know the answer. If the answer is not in the results, say you don't know. Mention the page number in your answer.",  
            "parameters":
            {
                "type": "object", 
                "properties": {"query": {"type": "string", "description": "What to search for, as a short question or phrase, e.g. 'lifecycle of mammals'"}}, 
                "required": ["query"]
            },
        },
    },
    {
        "type": "function",
        "function": 
        {
            "name": "run_command",
            "description": "Run a Linux terminal command and return its output. Use this for questions about the computer, such as disk space, memory or running programs, and only when no other tool fits. The user must approve every command. Never delete or change files unless the user clearly asks for it. Never use this to run tests or to edit files.",
            "parameters": 
            {
                "type": "object",
                "properties": {"command": {"type": "string", "description": "The exact command to run, e.g. 'df -h'"}},
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": 
        {
            "name": "run_tests",
            "description": "Run all tests in the practice folder and return which ones pass or fail. Always use this to run tests, before and after fixing code.",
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
            "name": "write_file",
            "description": "Replace a file in the practice folder with new content. Read the file first, and always send the complete file, not just the changed lines. Always use this to edit files, never run_command.",
            "parameters": 
            {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File to write, e.g. 'practice/calc.py'"},
                    "content": {"type": "string", "description": "The complete new content of the file"},
                },
                "required": ["path", "content"],
            },
        },
    },
]

FUNCTIONS = {"get_time": get_time, "list_dir": list_dir, "read_file": read_file, "save_note" : save_note, "search_docs" : search_docs, "run_command": run_command, "run_tests" : run_tests, "write_file" : write_file}

SYSTEM = """You are a helpful assistant with tools. Use your tools to solve problems yourself before asking the user.
If a file is not found, call list_dir and look for a similar name.

If you can answer directly, such as simple math, translation or small talk, do not call any tool.

For questions about mammals: always call search_docs first and answer only from its results. If they don't contain the answer, say so.
End those answers with the file name and page number, like this: (mammal.pdf, page 4).
"""

def new_chat():
    return [{"role": "system", "content": SYSTEM + "\n\nThings you remember about the user:\n" + load_notes()}]


def ask(messages):
    r = requests.post(URL, json={"model": MODEL, "messages": messages, "tools": TOOLS, "stream": False, "think": False, "options": {"num_ctx": 16384, "temperature" : 0}})
    r.raise_for_status()
    return r.json()["message"]


def run(messages, question):
    messages.append({"role": "user", "content": question})
    used = []       # tools it called
    sources = []    # pages it was shown
    for step in range(25):
        msg = ask(messages)
        messages.append(msg)

        if not msg.get("tool_calls"):
            return msg["content"], used, sources

        for call in msg["tool_calls"]:
            name = call["function"]["name"]
            args = call["function"]["arguments"]
            print("[tool]", name)
            used.append(name)   # remember which tool it called
            try:
                result = FUNCTIONS[name](**args)
            except Exception as e:
                result = f"Error: {e}"
            if name == "search_docs":
                sources += re.findall(r"\[(mammal\.pdf, page \d+)\]", result)
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "Stopped: too many steps.", used, sources


if __name__ == "__main__":
    messages = new_chat()
    while True:
        answer, used, sources = run(messages, input("you> "))
        print("bot>", answer)
        if sources:
            print("searched:", ", ".join(dict.fromkeys(sources)))