# Mermaid

Render Mermaid diagrams using Mermaid.js on the client.

---

## Quick Start

Mermaid requires the Mermaid.js runtime. Include it once:

```python
from fasthtml.common import Script
from faststrap import Mermaid

Script(src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js")
Mermaid("""
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Ship]
    B -->|No| D[Revise]
""")
```

---

## Theme and Security

```python
Mermaid(
    """
sequenceDiagram
  client->>server: request
  server-->>client: response
""",
    theme="dark",
    security_level="strict",
)
```

Mermaid configuration is global. Faststrap reads `theme` and `security_level`
from the first component it initializes; values on later Mermaid components do
not create per-diagram settings. For one configuration across the page, set the
same values on the first component. For per-diagram configuration, initialize
Mermaid manually and manage those diagrams in application code.

---

## Layout Control

```python
Mermaid(diagram, min_width=280)
```

---

## HTMX Support

Faststrap re-initializes Mermaid diagrams after HTMX swaps when Mermaid.js is available.

---

## Security Notes

Only render trusted diagrams when using relaxed security settings. Keep `security_level="strict"` for untrusted input.

---

## Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `diagram` | `str` | required | Mermaid diagram text. |
| `theme` | `str \| None` | `UNSET` | Page-level Mermaid theme; the first initialized component owns global configuration. |
| `security_level` | `str \| None` | `UNSET` | Page-level Mermaid security setting; the first initialized component owns global configuration. |
| `min_width` | `str \| int \| None` | `None` | Minimum width. Integers become pixel values. |
| `**kwargs` | `Any` | | Extra wrapper attributes. |

---

## API Reference

::: faststrap.components.display.mermaid.Mermaid
    options:
        show_source: true
        heading_level: 4
