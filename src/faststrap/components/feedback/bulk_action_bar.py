"""Sticky contextual BulkActionBar for multi-select tables and lists."""

from __future__ import annotations

from typing import Any

from fasthtml.common import Button as FTButton
from fasthtml.common import Div, Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


@register(category="feedback")
@beta
def BulkActionBar(
    *actions: Any,
    count: int = 0,
    item_label: str = "selected",
    clear_label: str = "Clear",
    clear_hx_get: str | None = None,
    clear_hx_post: str | None = None,
    hx_target: str | None = None,
    sticky: bool = True,
    show_zero: bool = False,
    **kwargs: Any,
) -> Div:
    """Render a contextual bulk-action toolbar for selected table or list rows."""
    if count < 0:
        raise ValueError("count must be >= 0")

    left_parts: list[Any] = [
        Span(f"{count} {item_label}", cls="fw-semibold small", data_fs_bulk_count=str(count)),
    ]
    if clear_hx_get or clear_hx_post:
        clear_attrs: dict[str, Any] = {
            "type": "button",
            "cls": "btn btn-sm btn-link text-decoration-none p-0",
        }
        if clear_hx_get:
            clear_attrs["hx_get"] = clear_hx_get
        if clear_hx_post:
            clear_attrs["hx_post"] = clear_hx_post
        if hx_target:
            clear_attrs["hx_target"] = hx_target
        left_parts.append(FTButton(clear_label, **clear_attrs))

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-bulk-action-bar alert bg-body-tertiary border shadow-sm "
            "d-flex flex-wrap align-items-center justify-content-between gap-2 py-2 px-3",
            "sticky-bottom" if sticky else "",
            "d-none" if (count == 0 and not show_zero) else "",
            user_cls,
        ),
        "role": "region",
        "aria_label": "Bulk actions",
        "data_fs_bulk_bar": "true",
    }
    attrs.update(convert_attrs(kwargs))

    return Div(
        Div(*left_parts, cls="d-flex align-items-center gap-3"),
        Div(*actions, cls="d-flex flex-wrap align-items-center gap-2"),
        **attrs,
    )
