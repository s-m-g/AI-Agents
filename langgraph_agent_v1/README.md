# LangGraph Agent V1 (Starter Skeleton)

This starter is intentionally incomplete.
You should implement each TODO yourself.

## Goal
Build a tiny LangGraph agent with:
- one LLM node
- one tool node
- conditional routing (tool call vs final answer)

## Suggested steps
1. Install dependencies.
2. Define agent state in `state.py`.
3. Add toy tools in `tools.py`.
4. Implement nodes and graph assembly in `graph.py`.
5. Add CLI loop in `main.py`.

## Dependencies (example)
- `langgraph`
- `langchain-core`
- `langchain-google-genai` (or provider of your choice)
- `python-dotenv`

## Run target
After implementation, this should run:

```bash
python main.py
```

## Success check
- Prompt that needs no tool should return text directly.
- Prompt that needs tool should route to tool node and return final answer.
