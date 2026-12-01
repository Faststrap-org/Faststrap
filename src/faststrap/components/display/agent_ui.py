"""AI and Agent interface display primitives."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any, Literal

from fasthtml.common import H4, Div, Pre, Span, Summary

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs
from .card import Card
from .status_badge import StatusBadge

MessageRole = Literal["user", "assistant", "system", "tool"]
ToolStatus = Literal["pending", "running", "success", "error"]


def _format_payload(value: Any) -> str:
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, indent=2, sort_keys=True, default=str)
    except TypeError:
        return str(value)


@register(category="display")
@beta
def ThreadMessage(
    content: Any,
    *,
    role: MessageRole = "assistant",
    sender: str | None = None,
    timestamp: str | None = None,
    avatar: Any | None = None,
    streaming: bool = False,
    **kwargs: Any,
) -> Div:
    """Render one message bubble/row inside a ``MessageThread``."""
    if role not in {"user", "assistant", "system", "tool"}:
        raise ValueError("role must be 'user', 'assistant', 'system', or 'tool'")

    role_labels = {
        "user": "You",
        "assistant": "Assistant",
        "system": "System",
        "tool": "Tool",
    }
    display_sender = sender or role_labels[role]

    header_parts: list[Any] = [Span(display_sender, cls="fw-semibold small")]
    if timestamp:
        header_parts.append(Span(timestamp, cls="text-body-secondary small"))
    if streaming:
        header_parts.append(
            Span(
                "Streaming",
                cls="badge text-bg-primary rounded-pill",
                aria_label="Generating response",
            )
        )

    surface_cls = (
        "bg-primary-subtle border-primary-subtle" if role == "user" else "bg-body-tertiary border"
    )
    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-thread-message d-flex gap-3 p-3 rounded-3",
            f"faststrap-thread-message-{role}",
            surface_cls,
            user_cls,
        ),
        "data_fs_role": role,
    }
    if streaming:
        attrs["aria_busy"] = "true"
    attrs.update(convert_attrs(kwargs))

    row_parts: list[Any] = []
    if avatar is not None:
        row_parts.append(Div(avatar, cls="flex-shrink-0"))
    row_parts.append(
        Div(
            Div(*header_parts, cls="d-flex align-items-center gap-2 mb-1"),
            Div(content, cls="faststrap-thread-message-body"),
            cls="flex-grow-1 min-w-0",
        )
    )
    return Div(*row_parts, **attrs)


@register(category="display")
@beta
def MessageThread(
    *messages: Any,
    label: str = "Conversation",
    live: bool = True,
    empty: Any | None = None,
    **kwargs: Any,
) -> Div:
    """Render an accessible conversation thread for AI/assistant interfaces."""
    items = list(messages)
    if not items and empty is not None:
        items = [Div(empty, cls="faststrap-message-thread-empty")]

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-message-thread d-flex flex-column gap-3", user_cls),
        "aria_label": label,
    }
    if live:
        attrs["role"] = "log"
        attrs["aria_live"] = "polite"
    attrs.update(convert_attrs(kwargs))
    return Div(*items, **attrs)


@register(category="display")
@beta
def ToolCallCard(
    tool_name: str,
    *,
    status: ToolStatus = "success",
    arguments: Any | None = None,
    result: Any | None = None,
    duration: str | None = None,
    expanded: bool = False,
    **kwargs: Any,
) -> Div:
    """Render an inspectable tool invocation card for agent traces."""
    status_map: dict[ToolStatus, tuple[Literal["neutral", "info", "success", "danger"], str]] = {
        "pending": ("neutral", "Pending"),
        "running": ("info", "Running"),
        "success": ("success", "Success"),
        "error": ("danger", "Error"),
    }
    if status not in status_map:
        raise ValueError("status must be 'pending', 'running', 'success', or 'error'")

    badge_status, badge_label = status_map[status]
    header_parts: list[Any] = [
        Span(tool_name, cls="font-monospace fw-semibold"),
        StatusBadge(badge_label, status=badge_status),
    ]
    if duration:
        header_parts.append(Span(duration, cls="text-body-secondary small ms-auto"))

    sections: list[Any] = []
    if arguments is not None:
        sections.append(
            Div(
                Span("Arguments", cls="small fw-semibold text-body-secondary d-block mb-1"),
                Pre(
                    _format_payload(arguments),
                    cls="bg-body-tertiary p-2 rounded small mb-2 overflow-auto",
                ),
            )
        )
    if result is not None:
        sections.append(
            Div(
                Span("Result", cls="small fw-semibold text-body-secondary d-block mb-1"),
                Pre(
                    _format_payload(result),
                    cls="bg-body-tertiary p-2 rounded small mb-0 overflow-auto",
                ),
            )
        )

    from fasthtml.common import Details

    details_attrs: dict[str, Any] = {"cls": "w-100"}
    if expanded:
        details_attrs["open"] = True

    body = Details(
        Summary(
            *header_parts,
            cls="d-flex align-items-center gap-2 list-unstyled cursor-pointer",
        ),
        Div(*sections, cls="mt-2") if sections else "",
        **details_attrs,
    )

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-tool-call-card card p-3", user_cls),
        "data_fs_tool_status": status,
    }
    attrs.update(convert_attrs(kwargs))
    return Div(body, **attrs)


@register(category="display")
@beta
def AgentTrace(
    *steps: Any,
    title: str | None = "Agent Trace",
    total_duration: str | None = None,
    **kwargs: Any,
) -> Div:
    """Render a chronological trace of agent reasoning and tool calls."""
    header_parts: list[Any] = []
    if title:
        header_parts.append(H4(title, cls="h6 mb-0"))
    if total_duration:
        header_parts.append(Span(total_duration, cls="badge text-bg-secondary ms-auto"))

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-agent-trace d-flex flex-column gap-2", user_cls),
    }
    attrs.update(convert_attrs(kwargs))

    children: list[Any] = []
    if header_parts:
        children.append(Div(*header_parts, cls="d-flex align-items-center gap-2 mb-1"))
    children.extend(steps)
    return Div(*children, **attrs)


@register(category="display")
@beta
def ReasoningTimeline(
    *steps: Any,
    title: str | None = None,
    **kwargs: Any,
) -> Div:
    """Render structured planning or reasoning steps for AI/agent workflows."""
    rendered_steps: list[Any] = []
    for idx, step in enumerate(steps, 1):
        if isinstance(step, Mapping):
            step_title = str(step.get("title", f"Step {idx}"))
            detail = step.get("detail")
            status = str(step.get("status", "done"))
            badge_status: Literal["success", "danger", "info"] = (
                "success"
                if status in {"done", "success", "complete"}
                else "danger" if status == "error" else "info"
            )
            rendered_steps.append(
                Div(
                    Div(
                        Span(f"{idx}.", cls="text-body-secondary fw-semibold"),
                        Span(step_title, cls="fw-semibold"),
                        StatusBadge(status.title(), status=badge_status, cls="ms-auto"),
                        cls="d-flex align-items-center gap-2",
                    ),
                    Div(detail, cls="small text-body-secondary mt-1") if detail else None,
                    cls="faststrap-reasoning-step border-start border-2 ps-3 py-1",
                )
            )
        else:
            rendered_steps.append(
                Div(step, cls="faststrap-reasoning-step border-start border-2 ps-3 py-1")
            )

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-reasoning-timeline d-flex flex-column gap-2", user_cls),
    }
    attrs.update(convert_attrs(kwargs))
    children: list[Any] = []
    if title:
        children.append(H4(title, cls="h6 mb-1"))
    children.extend(rendered_steps)
    return Div(*children, **attrs)


@register(category="display")
@beta
def EvalResultCard(
    name: str,
    score: float | str,
    *,
    passed: bool | None = None,
    baseline: str | None = None,
    threshold: str | None = None,
    notes: str | None = None,
    metrics: Mapping[str, Any] | None = None,
    **kwargs: Any,
) -> Div:
    """Render an evaluation score card with pass/fail status and baseline comparison."""
    score_str = f"{score:.1%}" if isinstance(score, float) and 0 <= score <= 1 else str(score)

    header_parts: list[Any] = [Span(name, cls="fw-semibold")]
    if passed is True:
        header_parts.append(StatusBadge("Pass", status="success"))
    elif passed is False:
        header_parts.append(StatusBadge("Fail", status="danger"))

    meta_parts: list[Any] = []
    if baseline:
        meta_parts.append(Span(f"Baseline: {baseline}", cls="small text-body-secondary"))
    if threshold:
        meta_parts.append(Span(f"Threshold: {threshold}", cls="small text-body-secondary"))

    extra_rows: Sequence[Any] = []
    if metrics:
        extra_rows = [
            Div(
                Span(str(k), cls="text-body-secondary small"),
                Span(str(v), cls="fw-semibold small faststrap-numeric"),
                cls="d-flex justify-content-between border-top pt-1 mt-1",
            )
            for k, v in metrics.items()
        ]

    body = [
        Div(*header_parts, cls="d-flex align-items-center justify-content-between gap-2 mb-2"),
        Div(score_str, cls="fs-3 fw-bold faststrap-numeric mb-1"),
        Div(*meta_parts, cls="d-flex flex-wrap gap-3 mb-2") if meta_parts else None,
        Div(notes, cls="small text-body-secondary") if notes else None,
        *extra_rows,
    ]
    user_cls = kwargs.pop("cls", "")
    return Card(
        *[node for node in body if node is not None],
        cls=merge_classes("faststrap-eval-result-card", user_cls),
        **kwargs,
    )
