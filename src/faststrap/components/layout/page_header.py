"""Reusable page-level header component."""

from __future__ import annotations

from typing import Any

from fasthtml.common import Div

from ...core._stability import stable
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs
from ._header import render_header


@register(category="layout")
@stable
def PageHeader(
    title: str,
    *,
    subtitle: str | None = None,
    eyebrow: str | None = None,
    badge: Any | None = None,
    actions: Any | list[Any] | tuple[Any, ...] | None = None,
    **kwargs: Any,
) -> Div:
    """Render a page title area with optional subtitle and actions."""
    user_cls = kwargs.pop("cls", "")

    header = render_header(
        title,
        heading_tag="h1",
        heading_cls="h2 mb-1",
        root_cls=merge_classes(
            "d-flex flex-column flex-lg-row align-items-lg-center justify-content-between gap-3 mb-4",
            user_cls,
        ),
        eyebrow=eyebrow,
        subtitle=subtitle,
        badge=badge,
        actions=actions,
    )
    attrs: dict[str, Any] = {}
    attrs.update(convert_attrs(kwargs))
    header.attrs.update(attrs)
    return header
