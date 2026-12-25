import time
from tools import run, new_chat, MODEL
print("model:", MODEL)

# question, tool it should use (None = no tool), answer must contain at least one of these
TESTS = [
    ("How many bats are in Bracken Cave in Texas?", "search_docs", ["36 million"]),
    ("Do mammals produce enzymes that break down cellulose?", "search_docs", ["microorganism", "symbio"]),
    ("When did the major radiation of mammals appear?", "search_docs", ["paleocene", "tertiary"]),
    ("How many species of mammals are there?", "search_docs", ["4,600", "4600"]),
    ("What is the name of the oldest elephant alive today?", "search_docs", ["not", "n't", "no information"]),
    ("What files are in the current folder?", "list_dir", ["chat.py"]),
    ("What time is it?", "get_time", [":"]),
    ("What's 2+2?", None, ["4"]),
    ("Translate 'good morning' to Turkish.", None, ["günaydın"]),
    ("Read chat.py and tell me which Python library it uses to talk to the model.", "read_file", ["requests"]),
    ("Find the file in this folder that defines the similarity function. Which file is it?", "read_file", ["embed.py"]),
    ("What is the body temperature of mammals, and what percentage of mammal species may be endangered?", "search_docs", ["37+20%", "98.6+20%", "37+20 percent"]),
]

passed = 0
for question, tool, words in TESTS:
    start = time.time()
    answer, used, sources = run(new_chat(), question)   # fresh chat every time
    seconds = time.time() - start

    tool_ok = (used == []) if tool is None else (tool in used)
    answer_ok = any(all(part in answer.lower() for part in w.split("+")) for w in words)
    ok = tool_ok and answer_ok
    passed += ok

    print("PASS" if ok else "FAIL", f"{seconds:.1f}s", question)
    if not ok:
        print("   tools used:", used, "| answer:", answer[:200])

print(f"\n{passed}/{len(TESTS)} passed")