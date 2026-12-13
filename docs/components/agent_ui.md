# AI & Agent UI Primitives

Zero-dependency, theme-aware components for conversational AI, tool traces, and evaluation cards (`@beta`):

- `MessageThread` + `ThreadMessage(content, role="user"|"assistant"|"system"|"tool", streaming=False)`
- `ToolCallCard(tool_name, status="pending"|"running"|"success"|"error", arguments=..., result=..., duration=...)`
- `AgentTrace(*steps, title="Agent Trace", total_duration=...)`
- `ReasoningTimeline(*steps, title=...)`
- `EvalResultCard(name, score, passed=..., baseline=..., threshold=..., metrics=...)`

```python
from faststrap import AgentTrace, EvalResultCard, MessageThread, ReasoningTimeline, ThreadMessage, ToolCallCard

MessageThread(
    ThreadMessage("Compute pendulum period for L=1m", role="user"),
    ToolCallCard("physics.pendulum", status="success", arguments={"L": 1.0}, result={"T": 2.006}),
)
```
