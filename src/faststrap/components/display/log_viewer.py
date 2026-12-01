"""Scrollable monospace log viewer for training jobs, tasks, and agent runs."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from fasthtml.common import H4, Div, Pre, Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs

_LEVEL_CLASSES: dict[str, str] = {
    "DEBUG": "text-body-secondary",
    "INFO": "text-info",
    "WARN": "text-warning",
    "WARNING": "text-warning",
    "ERROR": "text-danger fw-semibold",
    "CRITICAL": "text-danger fw-bold",
}


@register(category="display")
@beta
def LogViewer(
    lines: Sequence[str | Mapping[str, Any]] | str = (),
    *,
    title: str | None = None,
    max_height: str = "24rem",
    show_line_numbers: bool = True,
    wrap: bool = False,
    empty_text: str = "No log entries.",
    endpoint: str | None = None,
    poll_interval: int | None = None,
    live: bool = False,
    **kwargs: Any,
) -> Div:
    """Render a scrollable monospace log viewer for jobs, training, and agent traces."""
    normalized_lines: list[str | Mapping[str, Any]] = (
        list(lines.splitlines()) if isinstance(lines, str) else list(lines)
    )

    body_nodes: list[Any] = []
    if not normalized_lines:
        body_nodes.append(Div(empty_text, cls="text-body-secondary small fst-italic p-3"))
    else:
        for idx, entry in enumerate(normalized_lines, 1):
            line_parts: list[Any] = []
            if show_line_numbers:
                line_parts.append(
                    Span(
                        f"{idx:>4} ",
                        cls="faststrap-log-line-no text-body-secondary user-select-none me-2",
                    )
                )
            if isinstance(entry, Mapping):
                ts = entry.get("timestamp")
                level = str(entry.get("level", "")).upper()
                msg = str(entry.get("message", ""))
                if ts:
                    line_parts.append(Span(f"[{ts}] ", cls="text-body-secondary"))
                if level:
                    lvl_cls = _LEVEL_CLASSES.get(level, "text-body-secondary")
                    line_parts.append(Span(f"{level:<7} ", cls=lvl_cls))
                line_parts.append(Span(msg))
            else:
                line_parts.append(Span(str(entry)))

            body_nodes.append(Div(*line_parts, cls="faststrap-log-line"))

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-log-viewer card", user_cls),
    }
    if live or poll_interval:
        attrs["role"] = "log"
        attrs["aria_live"] = "polite"
    if endpoint and poll_interval:
        attrs["hx_get"] = endpoint
        attrs["hx_trigger"] = f"every {poll_interval}s"
        attrs["hx_swap"] = "outerHTML"
    attrs.update(convert_attrs(kwargs))

    children: list[Any] = []
    if title:
        children.append(Div(H4(title, cls="h6 mb-0"), cls="card-header py-2 px-3"))
    children.append(
        Pre(
            *body_nodes,
            cls=merge_classes(
                "faststrap-log-viewer-body mb-0 p-3 font-monospace small overflow-auto",
                "text-wrap" if wrap else "text-nowrap",
            ),
            style=f"max-height: {max_height};",
        )
    )
    return Div(*children, **attrs)
