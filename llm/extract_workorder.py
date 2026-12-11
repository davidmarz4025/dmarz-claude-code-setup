"""Document extraction: pull structured fields from a maintenance work order.

Demonstrates: tool use for guaranteed-structured JSON output, prompt caching on the
static system prompt (cost governance), and model routing (a cheap model is enough).
"""
import json
import sys

import anthropic

from config import MODEL_FAST

client = anthropic.Anthropic()

EXTRACT_TOOL = {
    "name": "record_workorder",
    "description": "Record the structured fields extracted from a maintenance work order.",
    "input_schema": {
        "type": "object",
        "properties": {
            "car_number": {"type": "string"},
            "work_center": {"type": "string"},
            "status": {"type": "string"},
            "line_items": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "part_number": {"type": "string"},
                        "description": {"type": "string"},
                        "quantity": {"type": "number"},
                    },
                    "required": ["part_number", "quantity"],
                },
            },
        },
        "required": ["car_number", "work_center", "line_items"],
    },
}

# cache_control marks the static instructions for prompt caching across calls.
SYSTEM = [
    {
        "type": "text",
        "text": (
            "You extract structured data from rail maintenance work orders. "
            "Return every line item. Do not invent fields; omit anything missing."
        ),
        "cache_control": {"type": "ephemeral"},
    }
]


def extract(document_text: str) -> dict:
    resp = client.messages.create(
        model=MODEL_FAST,
        max_tokens=1024,
        system=SYSTEM,
        tools=[EXTRACT_TOOL],
        tool_choice={"type": "tool", "name": "record_workorder"},
        messages=[{"role": "user", "content": document_text}],
    )
    for block in resp.content:
        if block.type == "tool_use" and block.name == "record_workorder":
            return block.input
    raise RuntimeError("No structured output returned")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/sample_workorder.txt"
    with open(path) as fh:
        print(json.dumps(extract(fh.read()), indent=2))
