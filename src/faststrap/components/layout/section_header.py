"""Section-level header component."""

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
def SectionHeader(
    title: str,
    *,
    subtitle: str | None = None,
    eyebrow: str | None = None,
    badge: Any | None = None,
    actions: Any | list[Any] | tuple[Any, ...] | None = None,
    size: str = "md",
    **kwargs: Any,
) -> Div:
    """Render a section title area with optional subtitle and actions.

    Lighter-weight sibling of `PageHeader` for within-section headings.

    Args:
        title: Section title text.
        subtitle: Optional muted description below the title.
        eyebrow: Optional small uppercase label above the title.
        badge: Optional badge element to show beside the title.
        actions: Optional action buttons or components to show on the right.
        size: Heading size — `sm` renders an `h3`, `md` renders an `h2`.
        **kwargs: Additional HTML attributes (cls, id, etc.).

    Returns:
        FastHTML Div element with section header styling.
    """
    user_cls = kwargs.pop("cls", "")

    size_map = {
        "sm": "h3",
        "md": "h2",
    }
    heading_tag = size_map.get(size, "h2")
    heading_cls = "mb-1" if size == "sm" else "mb-2"

    header = render_header(
        title,
        heading_tag=heading_tag,
        heading_cls=heading_cls,
        root_cls=merge_classes(
            "d-flex flex-column flex-lg-row align-items-lg-center justify-content-between gap-2 mb-3",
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
