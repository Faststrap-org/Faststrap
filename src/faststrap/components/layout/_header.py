"""Shared rendering for page and section heading compositions."""

from __future__ import annotations

from typing import Any

from fasthtml.common import Div, P, Span, ft


def render_header(
    title: Any,
    *,
    heading_tag: str,
    heading_cls: str,
    root_cls: str,
    eyebrow: str | None,
    subtitle: str | None,
    badge: Any | None,
    actions: Any | list[Any] | tuple[Any, ...] | None,
) -> Div:
    """Render the shared title, supporting copy, badge, and action slots."""
    title_children: list[Any] = []
    if eyebrow:
        title_children.append(Span(eyebrow, cls="text-uppercase text-muted small fw-semibold"))

    heading_children: list[Any] = [title]
    if badge is not None:
        heading_children.append(Span(badge, cls="ms-2 align-middle"))
    title_children.append(ft(heading_tag, *heading_children, cls=heading_cls))

    if subtitle:
        title_children.append(P(subtitle, cls="text-muted mb-0"))

    children: list[Any] = [Div(*title_children)]
    if actions is not None:
        action_children = list(actions) if isinstance(actions, (list, tuple)) else [actions]
        children.append(Div(*action_children, cls="d-flex flex-wrap gap-2 align-items-center"))

    return Div(*children, cls=root_cls)
