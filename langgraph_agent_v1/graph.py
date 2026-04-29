"""
Graph assembly and node logic.
Implement core LangGraph flow here.
"""

# TODO imports:
# - LangGraph StateGraph, END
# - LLM/message classes from your provider stack
# - Local state + tools modules


def llm_node(state):
    """
    TODO:
    1) Read messages from state.
    2) Call model with tool bindings.
    3) Append model output to state.
    4) Increment step counter.
    5) Return updated partial state.
    """
    raise NotImplementedError("Implement llm_node")


def tool_node(state):
    """
    TODO:
    1) Read latest model tool call from state.
    2) Execute exactly one tool.
    3) Append tool result message to state.
    4) Return updated partial state.
    """
    raise NotImplementedError("Implement tool_node")


def route_after_llm(state):
    """
    TODO routing function:
    - return 'tool' if model requested tool call
    - return 'end' if model returned final answer
    - optionally guard with max step limit
    """
    raise NotImplementedError("Implement route_after_llm")


def build_graph():
    """
    TODO:
    1) Create StateGraph with your state type.
    2) Add llm and tool nodes.
    3) Add edges:
       START -> llm
       llm -> (tool or END) via conditional routing
       tool -> llm
    4) Compile and return graph.
    """
    raise NotImplementedError("Implement build_graph")

