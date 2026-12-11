"""RAG-lite over a small maintenance/tariff corpus.

Retrieve top-k chunks, ground the model on them, and require inline source citations.
If the context does not answer the question, the model is told to say so (no hallucinating).
"""
import sys

import anthropic

from config import MODEL_SMART
from retriever import TfidfRetriever

client = anthropic.Anthropic()

SYSTEM = (
    "Answer ONLY from the provided context. After each claim, cite the source id in "
    "brackets, e.g. [car_status_rules.md]. If the context does not contain the answer, "
    "say you don't have it in the provided sources."
)


def answer(question, k=3):
    hits = TfidfRetriever().search(question, k=k)
    if not hits:
        return "No relevant context found."
    context = "\n\n".join(f"[{doc_id}]\n{text}" for doc_id, text in hits)
    resp = client.messages.create(
        model=MODEL_SMART,
        max_tokens=700,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}],
    )
    return "".join(b.text for b in resp.content if b.type == "text")


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "When can a car in Waiting Material be moved, and to what status?"
    print(answer(q))
