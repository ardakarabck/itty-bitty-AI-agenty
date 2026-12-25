# Itty Bitty AI Agenty

A small AI agent that runs entirely on my own PC. Built from scratch in Python with Ollama, without any agent framework.

## What it can do

- **Use tools:** check the time, list and read files, save notes
- **Remember:** facts about the user survive a restart
- **Answer from a PDF (RAG):** finds the right passages with embeddings and cites the page
- **Fix code:** runs tests, edits the code and repeats until they pass

## Safety

- Terminal commands and file edits need my approval every time
- `write_file` only works inside `practice/` and refuses to change tests

## Results

Tested on a PC with a 16 GB NVIDIA GPU and 64 GB RAM.

| Model | 12 agent questions | Time | Bug fixing (5 bugs, 1 run) | Tool calls |
|---|---|---|---|---|
| qwen3.5:9b | 12/12 | 16 s | 7/7 tests pass | 7 |
| qwen3.6:35b-a3b | 12/12 | 27 s | 7/7 tests pass | 11 |

## Run it

You need [Ollama](https://ollama.com) and [uv](https://docs.astral.sh/uv/).

```bash
ollama pull qwen3.5:9b
ollama pull embeddinggemma
uv sync
uv run tools.py
```

Put a PDF named `mammal.pdf` in the project folder first. It isn't included in this repo.
For a different PDF, also change the `search_docs` description and the system prompt in `tools.py`.

To run the 12 questions: `uv run test_agent.py`. They are written for my PDF.

## Files

- `tools.py`: the tools and the agent loop
- `embed.py`: PDF search
- `test_agent.py`: the automatic test
- `bugs/`: broken code for the agent to fix
- `chat.py`: the first version, a simple chat loop

## What I learned

- An agent is a bridge between a model and tools. The model only asks for a tool; my code runs it and sends the result back.
- Tool descriptions matter as much as the code. When mine were vague, the agent picked the wrong tool. When it skipped the PDF search, it gave a confident answer with mistakes in it (It's because model was hallucinating).
- Embeddings turn pieces of text into numbers that represent their meaning, so the agent can find the right passage even when the question uses different words.
- I learned the JSON format for describing tools, and how to debug an agent when it does something unexpected.

## Next

- Compare JSON with the TOON format for tool results
- Connect the tools through MCP