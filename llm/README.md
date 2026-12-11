# LLM sample — document extraction, RAG, and evaluation

A compact, self-built sample of the Claude API patterns this role uses. The patterns are
production-shaped; the data here is synthetic (no employer data). Built as a portfolio /
learning piece that I can extend into real pipelines.

## What it shows
- **extract_workorder.py** — document extraction with **tool use** for guaranteed structured
  JSON, **prompt caching** on the static system prompt, and **model routing** (a fast model
  is enough for extraction). Maps to the JD's "document extraction" + "cost governance".
- **rag_maintenance.py** + **retriever.py** — **RAG** over a small maintenance/tariff corpus:
  retrieve top-k, ground the model, and require inline source citations; refuse to answer
  outside the context. Maps to "RAG over maintenance and tariff data".
- **eval_extract.py** + **cases.json** — a **field-level evaluation harness** so prompt/model
  changes are regression-tested, not eyeballed. Maps to "prompt evaluation / engineering
  hygiene around AI work".

## Run it
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # or point the SDK at Bedrock / Databricks model serving
export CLAUDE_MODEL_FAST=claude-haiku-5-5
export CLAUDE_MODEL_SMART=claude-sonnet-5-5

python extract_workorder.py data/sample_workorder.txt
python rag_maintenance.py "When can a car in Waiting Material be moved?"
python eval_extract.py
```

## Honest scope
This is a demonstration I built myself, not a year-long production system. It shows I can
design structured extraction, retrieval with citations, model routing, prompt caching, and
an eval loop with the Claude API — and it's wired to grow into the real maintenance/tariff
use cases in the job description.
