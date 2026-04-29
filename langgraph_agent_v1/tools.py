"""
Toy tools for LangGraph starter.
Keep this simple at first.
"""

from datetime import datetime


def get_current_time() -> str:
    """Return the current local datetime as text."""
    return str(datetime.now())


# TODO:
# 1) Add one more toy tool (e.g., simple math or string helper).
# 2) Create a tool list/binding structure compatible with your chosen LLM stack.
# 3) Ensure tool schemas are clear enough for tool-calling.

