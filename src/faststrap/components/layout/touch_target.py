"""TouchTarget layout utility ensuring WCAG-compliant 44x44px hit areas."""

from __future__ import annotations

from typing import Any

from fasthtml.common import Div

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


@register(category="layout")
@beta
def TouchTarget(
    *children: Any,
    min_size: int = 44,
    inline: bool = True,
    **kwargs: Any,
) -> Div:
    """Wrap an interactive element to enforce a minimum ``44px × 44px`` touch target.

    Args:
        *children: Child element(s) to center inside the minimum hit area.
        min_size: Minimum width and height in pixels (default ``44``).
        inline: Use ``d-inline-flex`` (True) or block ``d-flex`` (False).
        **kwargs: Additional HTML attributes for the wrapper.
    """
    if min_size < 24:
        raise ValueError("min_size must be >= 24")

    user_cls = kwargs.pop("cls", "")
    user_style = kwargs.pop("style", "")
    base_style = f"min-width: {min_size}px; min-height: {min_size}px;"
    if isinstance(user_style, dict):
        user_style = convert_attrs({"style": user_style}).get("style", "")
    merged_style = f"{base_style} {user_style}".strip() if user_style else base_style

    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-touch-target align-items-center justify-content-center",
            "d-inline-flex" if inline else "d-flex",
            user_cls,
        ),
        "style": f"--faststrap-touch-target-size: {min_size}px; {merged_style}",
    }
    attrs.update(convert_attrs(kwargs))
    return Div(*children, **attrs)
