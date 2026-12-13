"""ResponsiveVisibility layout helper over Bootstrap display utilities."""

from __future__ import annotations

from typing import Any, Literal

from fasthtml.common import Div

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs

_VALID_BPS = {"sm", "md", "lg", "xl", "xxl"}
_VALID_DISPLAY = {"block", "flex", "inline", "inline-block", "grid"}


@register(category="layout")
@beta
def ResponsiveVisibility(
    *children: Any,
    show_on: str | None = None,
    hide_on: str | None = None,
    display: Literal["block", "flex", "inline", "inline-block", "grid"] = "block",
    **kwargs: Any,
) -> Div:
    """Show or hide content at a Bootstrap responsive breakpoint.

    Args:
        *children: Content wrapped inside the visibility container.
        show_on: Show at ``show_on`` and above (hidden below it), e.g. ``"md"``.
        hide_on: Hide at ``hide_on`` and above (visible below it), e.g. ``"lg"``.
        display: Bootstrap display mode when visible (default ``"block"``).
        **kwargs: Additional HTML attributes for the wrapper.
    """
    if show_on and hide_on:
        raise ValueError("Specify either `show_on` or `hide_on`, not both")
    if show_on is not None and show_on not in _VALID_BPS:
        raise ValueError(f"show_on must be one of {sorted(_VALID_BPS)}")
    if hide_on is not None and hide_on not in _VALID_BPS:
        raise ValueError(f"hide_on must be one of {sorted(_VALID_BPS)}")
    if display not in _VALID_DISPLAY:
        raise ValueError(f"display must be one of {sorted(_VALID_DISPLAY)}")

    vis_cls = ""
    if show_on:
        vis_cls = f"d-none d-{show_on}-{display}"
    elif hide_on:
        vis_cls = f"d-{display} d-{hide_on}-none"

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-responsive-visibility", vis_cls, user_cls),
    }
    attrs.update(convert_attrs(kwargs))
    return Div(*children, **attrs)
