# App-Shell, Document & Workflow Helpers

Faststrap provides zero-dependency layout, document, clipboard, diff, and mobile refinement primitives (`@beta`).

## `Sidebar`

Two-region app shell pairing a sticky sidebar `<aside>` with a flexible main content area.

```python
from fasthtml.common import A, Div
from faststrap import Sidebar

Sidebar(
    A("Overview", href="/", cls="nav-link"),
    A("Models", href="/models", cls="nav-link"),
    header="Admin Shell",
    footer="v0.10",
    content=Div("Main content"),
    breakpoint="lg",
)
```

## `PdfViewer` (`PdfEmbed`)

Responsive `<iframe>` PDF embed with an accessible `title` and download fallback link.

```python
from faststrap import PdfViewer

PdfViewer("/assets/report.pdf", title="Quarterly Report", height="600px")
```

## `ResourceList`

Structured entity list with icon/leading, subtitle, `StatusBadge`, meta, and action slots.

```python
from faststrap import ResourceList

ResourceList(
    [
        {"title": "model-v2.pt", "subtitle": "142 MB", "icon": "box", "status": "success", "meta": "2m ago"}
    ]
)
```

## `CopyButton`

One-click clipboard button (`navigator.clipboard.writeText`) with temporary copied-label feedback.

```python
from faststrap import CopyButton

CopyButton(text="pip install faststrap", copied_label="Copied!")
```

## `DiffViewer`

Auto-escaped unified diff viewer powered by Python's stdlib `difflib`.

```python
from faststrap import DiffViewer

DiffViewer("a = 1\n", "a = 2\n", title="config.py")
```

## `BulkActionBar`

Sticky contextual action bar for multi-select tables and lists.

```python
from faststrap import BulkActionBar, Button

BulkActionBar(Button("Archive", size="sm"), count=3, clear_hx_post="/items/clear", hx_target="#items")
```

## Mobile Refinements (`MobileFilterSheet`, `TouchTarget`, `ResponsiveVisibility`)

```python
from faststrap import Input, MobileFilterSheet, ResponsiveVisibility, TouchTarget

MobileFilterSheet(Input("q", label="Search"), active_count=2)
TouchTarget(Button("Edit", size="sm"))
ResponsiveVisibility("Desktop-only panel", show_on="md", display="flex")
```
