import requests


def embed(text: str) -> list[float]:
    r = requests.post("http://localhost:11434/api/embed", json={"model": "embeddinggemma", "input": text})
    r.raise_for_status()
    return r.json()["embeddings"][0]


def similarity(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    size_a = sum(x * x for x in a) ** 0.5
    size_b = sum(x * x for x in b) ** 0.5
    return dot / (size_a * size_b)


question = a = embed("bird is flying")
print(round(similarity(a, embed("bird is up in the air")), 3))
print(round(similarity(a, embed("I need to pay my taxes")), 3))

print("numbers per sentence:", len(question))

for s in ["His favorite meal is pizza.", "Python is a programming language.", "The car needs new tires."]:
    print(round(similarity(question, embed(s)), 3), s)