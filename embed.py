import requests
import sys
from pypdf import PdfReader

def embed(text: str) -> list[float]:
    r = requests.post("http://localhost:11434/api/embed", json={"model": "embeddinggemma", "input": text})
    r.raise_for_status()
    return r.json()["embeddings"][0]


def similarity(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(x * x for x in b) ** 0.5
    return dot / (size_a * size_b)


chunks = []
for number, page in enumerate(PdfReader("mammal.pdf").pages, start=1):
    text = page.extract_text()
    for i in range(0, len(text), 800):
        piece = text[i:i + 1000]        # 1000 letters, overlapping the next piece by 200
        if piece.strip():
            chunks.append(f"[mammal.pdf, page {number}]\n{piece}")   # which variable is the page number?

index = [(chunk, embed(chunk)) for chunk in chunks]
print("loaded", len(chunks), "pieces from mammal.pdf", file=sys.stderr)

n_max = 3
def search_docs(query: str) -> str:
    q = embed(query)
    ranked = sorted(index, key=lambda item: similarity(q, item[1]), reverse=True)
    results = "\n\n".join(chunk for chunk, _ in ranked[:n_max])
    return results + "\n\nEnd your answer with the source, like this: (mammal.pdf, page 4)"


if __name__ == "__main__":
    print(search_docs(input("search> ")))