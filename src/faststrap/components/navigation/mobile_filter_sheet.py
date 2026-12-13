"""MobileFilterSheet: Sheet + trigger Button + active filter count badge."""

from __future__ import annotations

from typing import Any

from fasthtml.common import Div, Span

from ...core._ids import uniquify_id
from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...core.types import VariantType
from ...utils.attrs import convert_attrs
from ...utils.icons import Icon
from ..forms.button import Button


@register(category="navigation")
@beta
def MobileFilterSheet(
    *content: Any,
    sheet_id: str | None = None,
    title: str = "Filters",
    trigger_label: str = "Filters",
    active_count: int = 0,
    trigger_variant: VariantType = "secondary",
    trigger_outline: bool = True,
    height: str = "75vh",
    **kwargs: Any,
) -> Div:
    """Render a mobile-friendly filter trigger button paired with a bottom ``Sheet``.

    Args:
        *content: Filter form or controls rendered inside the sheet body.
        sheet_id: Optional offcanvas ID (auto-generated deterministically if omitted).
        title: Sheet header title.
        trigger_label: Label for the trigger button.
        active_count: Number of active filters displayed as a badge on the trigger.
        trigger_variant: Bootstrap color variant for the trigger button.
        trigger_outline: Whether to use an outline button style.
        height: Sheet height (default ``75vh``).
        **kwargs: Additional HTML attributes for the outer wrapper.
    """
    if active_count < 0:
        raise ValueError("active_count must be >= 0")

    resolved_id = sheet_id or uniquify_id("mobile-filter-sheet")
    trigger_children: list[Any] = [
        Icon("funnel", aria_hidden="true", cls="me-1"),
        Span(trigger_label),
    ]
    if active_count > 0:
        trigger_children.append(
            Span(
                str(active_count),
                cls="badge text-bg-primary rounded-pill ms-2",
                aria_label=f"{active_count} active filters",
            )
        )

    trigger = Button(
        *trigger_children,
        variant=trigger_variant,
        outline=trigger_outline,
        size="sm",
        data_bs_toggle="offcanvas",
        data_bs_target=f"#{resolved_id}",
        aria_controls=resolved_id,
    )

    from ..display.sheet import Sheet

    sheet = Sheet(
        *content,
        sheet_id=resolved_id,
        title=title,
        height=height,
    )

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-mobile-filter-sheet d-inline-block", user_cls),
    }
    attrs.update(convert_attrs(kwargs))
    return Div(trigger, sheet, **attrs)
