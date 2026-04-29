# LangGraph Learning Plan (From Raw Python Agent)

This plan is designed for your current codebase:
- `main_agent.py`
- `brain_mem_tools.py`
- `main_agent_db.py`
- `brain_mem_tools_db.py`
- `db_tools.py`
- `db_agent_smoke_test.py`

Use this as a daily checklist. Keep sessions focused and practical.

---

## Day 0 - Foundations (2 hours)

### Goal
Understand core concepts before coding.

### Tasks
- [ ] Read LangChain basics: model, messages, tools.
- [ ] Read LangGraph basics: state, nodes, edges, conditional routing.
- [ ] Write 1-page notes in your own words:
  - [ ] "Why LangGraph over raw while-loop agents?"
  - [ ] "How my `main_agent.py` maps to graph concepts."

### Output
- [ ] `notes/day0_langgraph_notes.md`

### Exit Criteria
- [ ] You can explain `State`, `Node`, and conditional edges without looking at docs.

---

## Day 1 - First Toy Graph

### Goal
Build one tiny working graph.

### Tasks
- [ ] Create a minimal project folder (example: `langgraph_agent_v1/`).
- [ ] Implement a graph with:
  - [ ] `llm_node`
  - [ ] `tool_node` (single toy tool, e.g. time)
- [ ] Add routing:
  - [ ] tool call -> `tool_node`
  - [ ] final text -> END
- [ ] Run 3 prompts:
  - [ ] direct answer case
  - [ ] tool call case
  - [ ] error case

### Output
- [ ] `langgraph_agent_v1/main.py`

### Exit Criteria
- [ ] You see correct routing behavior for both tool and non-tool prompts.

---

## Day 2 - Generic Agent Parity

### Goal
Match `main_agent.py` behavior using LangGraph.

### Tasks
- [ ] Add all generic tools from `tools.py`.
- [ ] Add memory in graph state (messages history).
- [ ] Add loop/recursion guard (`MAX_STEPS` equivalent).
- [ ] Compare outputs against `main_agent.py` for at least 5 prompts.

### Output
- [ ] `langgraph_agent_v2_generic/`

### Exit Criteria
- [ ] Feature parity with current generic agent is achieved.

---

## Day 3 - DB Agent Integration

### Goal
Port your DB flow into graph architecture.

### Tasks
- [ ] Reuse `db_tools.py` as backend tool layer.
- [ ] Bind DB tools in LangGraph tool execution node.
- [ ] Ensure placeholder-based SQL flow remains intact.
- [ ] Keep local execution behavior.

### Output
- [ ] `langgraph_agent_v3_db/`

### Exit Criteria
- [ ] These prompts work end-to-end:
  - [ ] list tables
  - [ ] describe table
  - [ ] parameterized select

---

## Day 4 - Safety and Human Approval

### Goal
Make the DB agent demo-safe and policy-aware.

### Tasks
- [ ] Add an explicit approval step before query execution.
- [ ] Confirm placeholder params locally before execution.
- [ ] Enforce "no raw rows in model memory."
- [ ] Enforce "no param values in model memory."

### Output
- [ ] `langgraph_agent_v3_db/safety.py` (or equivalent module)

### Exit Criteria
- [ ] Deny path works (query not executed).
- [ ] Approve path works (query executes locally).

---

## Day 5 - Observability and Tests

### Goal
Make behavior reproducible and debuggable.

### Tasks
- [ ] Add structured logs per node transition.
- [ ] Add smoke tests for:
  - [ ] env validation
  - [ ] tool execution
  - [ ] safety policy behavior
- [ ] Keep one script to run all checks quickly.

### Output
- [ ] `langgraph_agent_v3_db/tests/`
- [ ] `langgraph_agent_v3_db/run_checks.py`

### Exit Criteria
- [ ] You can reproduce runs and debug failures quickly.

---

## Weekly Deliverable (Demo Story)

- [ ] 2-minute explanation of architecture.
- [ ] 5-minute live demo:
  - [ ] generic agent flow
  - [ ] DB agent flow with approval and redaction
- [ ] 1 slide: "Raw Python -> LangGraph evolution"

Suggested narrative:
1. Started with raw loop (`main_agent.py`)
2. Built specialized DB agent (`main_agent_db.py`)
3. Rebuilt with LangGraph for cleaner orchestration and production readiness

---

## Guardrails for Learning

- [ ] Do not start with multi-agent setups.
- [ ] Do not add RAG before core parity is done.
- [ ] Do not optimize performance before correctness and safety.
- [ ] Keep each day shippable.

---

## Progress Tracker

- [ ] Day 0 complete
- [ ] Day 1 complete
- [ ] Day 2 complete
- [ ] Day 3 complete
- [ ] Day 4 complete
- [ ] Day 5 complete

