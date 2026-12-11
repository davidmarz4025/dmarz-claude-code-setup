"""Model routing + client config.

Cost governance: route mechanical work to a fast/cheap model and reasoning to a
stronger one. Model IDs are env-configurable so this runs against the Anthropic API
directly, or against Bedrock / Databricks model serving by swapping the IDs.
"""
import os

MODEL_FAST = os.getenv("CLAUDE_MODEL_FAST", "claude-haiku-5-5")   # extraction, classification
MODEL_SMART = os.getenv("CLAUDE_MODEL_SMART", "claude-sonnet-5-5")  # RAG answers, reasoning
