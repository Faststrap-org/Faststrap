"""App-shell Sidebar layout primitive distinct from SidebarNavbar."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from fasthtml.common import Aside, Div, Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


@register(category="navigation")
@beta
def Sidebar(
    *items: Any,
    content: Any | None = None,
    header: Any | None = None,
    footer: Any | None = None,
    width: str = "16rem",
    breakpoint: str = "lg",
    sticky: bool = True,
    sidebar_cls: str = "",
    content_cls: str = "",
    **kwargs: Any,
) -> Div:
    """Render an app-shell sidebar paired with a scrollable main content region.

    Unlike ``SidebarNavbar`` (a standalone vertical navigation bar), ``Sidebar``
    provides a two-region application shell container with a fixed/responsive
    sidebar column and a flexible main content area.

    Args:
        *items: Navigation links or blocks rendered inside the sidebar body.
        content: Main content rendered alongside the sidebar.
        header: Optional brand/title block at the top of the sidebar.
        footer: Optional footer block pinned to the bottom of the sidebar.
        width: CSS width for the sidebar at ``breakpoint`` and above.
        breakpoint: Bootstrap responsive breakpoint (`sm`, `md`, `lg`, `xl`, `xxl`).
        sticky: Whether the sidebar sticks to the viewport top on desktop.
        sidebar_cls: Extra CSS classes for the sidebar ``<aside>`` element.
        content_cls: Extra CSS classes for the main content wrapper.
        **kwargs: Additional HTML attributes for the outer shell ``<div>``.
    """
    valid_bps = {"sm", "md", "lg", "xl", "xxl"}
    if breakpoint not in valid_bps:
        raise ValueError(f"breakpoint must be one of {sorted(valid_bps)}")

    aside_parts: list[Any] = []
    if header is not None:
        aside_parts.append(
            Div(
                Span(header, cls="fw-semibold") if isinstance(header, str) else header,
                cls="faststrap-sidebar-header pb-3 mb-3 border-bottom",
            )
        )
    aside_parts.append(Div(*items, cls="faststrap-sidebar-nav flex-grow-1 overflow-auto"))
    if footer is not None:
        aside_parts.append(Div(footer, cls="faststrap-sidebar-footer pt-3 mt-3 border-top"))

    aside_classes = merge_classes(
        "faststrap-sidebar-aside d-flex flex-column bg-body-tertiary border-end p-3 flex-shrink-0",
        f"sticky-{breakpoint}-top" if sticky else "",
        sidebar_cls,
    )
    aside_style = f"width: 100%; max-width: {width};" + (" max-height: 100vh;" if sticky else "")

    main_nodes: list[Any] = []
    if content is not None:
        if isinstance(content, Iterable) and not isinstance(content, (str, bytes, dict)):
            main_nodes.extend(content)
        else:
            main_nodes.append(content)

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            f"faststrap-sidebar-shell d-flex flex-column flex-{breakpoint}-row",
            user_cls,
        ),
    }
    attrs.update(convert_attrs(kwargs))

    return Div(
        Aside(*aside_parts, cls=aside_classes, style=aside_style, aria_label="Sidebar navigation"),
        Div(
            *main_nodes,
            cls=merge_classes("faststrap-sidebar-main flex-grow-1 min-w-0", content_cls),
        ),
        **attrs,
    )
