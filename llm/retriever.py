"""Tiny dependency-free TF-IDF retriever for the RAG demo.

Real systems would use a vector store; this keeps the sample runnable with no extra
infrastructure while showing the retrieve -> rank -> top-k pattern.
"""
import math
import os
import re
from collections import Counter


def _tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class TfidfRetriever:
    def __init__(self, corpus_dir="data/corpus"):
        self.docs = []
        for name in sorted(os.listdir(corpus_dir)):
            path = os.path.join(corpus_dir, name)
            if os.path.isfile(path):
                with open(path) as fh:
                    text = fh.read()
                self.docs.append((name, text, Counter(_tokens(text))))
        self.df = Counter()
        for _, _, counts in self.docs:
            for term in counts:
                self.df[term] += 1
        self.n = len(self.docs)

    def _idf(self, term):
        return math.log((self.n + 1) / (self.df.get(term, 0) + 1)) + 1

    def _vec(self, counts):
        return {t: f * self._idf(t) for t, f in counts.items()}

    def search(self, query, k=3):
        q = self._vec(Counter(_tokens(query)))
        nq = math.sqrt(sum(v * v for v in q.values())) or 1.0
        scored = []
        for doc_id, text, counts in self.docs:
            d = self._vec(counts)
            nd = math.sqrt(sum(v * v for v in d.values())) or 1.0
            dot = sum(val * d.get(term, 0.0) for term, val in q.items())
            scored.append((dot / (nq * nd), doc_id, text))
        scored.sort(reverse=True)
        return [(doc_id, text) for score, doc_id, text in scored[:k] if score > 0]
