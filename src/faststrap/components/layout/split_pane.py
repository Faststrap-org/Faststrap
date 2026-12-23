"""SplitPane resizable two-pane layout component."""

from __future__ import annotations

import re
from typing import Any
from uuid import uuid4

from fasthtml.common import Button, Div

from ...core._stability import experimental
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


def _normalize_breakpoint(bp: str | None) -> str | None:
    if bp is None:
        return None
    valid = {"sm", "md", "lg", "xl", "xxl"}
    if bp not in valid:
        raise ValueError(f"Invalid breakpoint: {bp!r}. Expected one of {sorted(valid)}.")
    return bp


def _ratio_value(value: str, name: str) -> float:
    try:
        parsed = float(value.strip().removesuffix("%"))
    except (AttributeError, ValueError) as exc:
        raise ValueError(f"{name} must be a percentage") from exc
    if not 0 <= parsed <= 100:
        raise ValueError(f"{name} must be between 0% and 100%")
    return parsed


def _length_value(value: str, name: str) -> str:
    if not re.fullmatch(r"(?:\d+(?:\.\d+)?)(?:px|%)", value.strip()):
        raise ValueError(f"{name} must be a px or % length")
    return value.strip()


@register(category="layout", requires_faststrap_runtime=True)
@experimental
def SplitPane(
    left: Any,
    right: Any,
    *,
    initial_ratio: str = "30/70",
    collapsible: bool = False,
    collapsed: bool = False,
    divider_width: str = "4px",
    min_left: str = "200px",
    max_left: str = "50%",
    stack_on: str | None = "md",
    **kwargs: Any,
) -> Div:
    """Two-pane resizable layout for master/detail, editors, and dashboards.

    Minimal JavaScript for drag-to-resize. Stacks vertically on mobile.

    Args:
        left: Left/master pane content.
        right: Right/detail pane content.
        initial_ratio: CSS ``grid-template-columns`` or flex ratio string
            for the initial pane widths. Use ``"30/70"`` for 30/70 split.
        collapsible: Show a collapse toggle for the left pane.
        collapsed: Start with the left pane collapsed.
        divider_width: Width of the draggable divider.
        min_left: Minimum width for the left pane.
        max_left: Maximum width for the left pane.
        stack_on: Bootstrap breakpoint at which panes stack vertically.
            Pass ``None`` to disable stacking.
        **kwargs: Additional HTML attributes for the wrapper.

    Returns:
        FastHTML ``Div`` element with resizable split-pane layout.
    """
    stack_on = _normalize_breakpoint(stack_on)
    ratio_parts = initial_ratio.split("/")
    if len(ratio_parts) != 2:
        raise ValueError("initial_ratio must use the '30/70' percentage format")
    left_ratio = _ratio_value(ratio_parts[0], "initial_ratio left value")
    right_ratio = _ratio_value(ratio_parts[1], "initial_ratio right value")
    if left_ratio <= 0 or right_ratio <= 0 or abs(left_ratio + right_ratio - 100) > 0.01:
        raise ValueError("initial_ratio values must be positive and sum to 100")
    min_left = _length_value(min_left, "min_left")
    max_left = _length_value(max_left, "max_left")
    divider_width = _length_value(divider_width, "divider_width")

    user_cls = kwargs.pop("cls", "")
    classes = ["faststrap-split-pane"]
    if stack_on:
        classes.append(f"flex-{stack_on}-row")
        classes.append("flex-column")
        classes.append("faststrap-split-pane-stack")
    else:
        classes.append("d-flex")
        classes.append("flex-row")

    attrs: dict[str, Any] = {
        "cls": merge_classes(" ".join(classes), user_cls),
        "data_fs_split_min_left": min_left,
        "data_fs_split_max_left": max_left,
        "data_fs_split_divider_width": divider_width,
    }
    attrs["data_fs_split_ratio"] = f"{left_ratio:g}/{right_ratio:g}"
    attrs["data_fs_split_stack_on"] = stack_on or "none"
    if collapsible:
        attrs["data_fs_split_collapsible"] = "true"
    if collapsed:
        attrs["data_fs_split_collapsed"] = "true"
    attrs.update(convert_attrs(kwargs))

    left_style: dict[str, str] = {}
    right_style: dict[str, str] = {}
    left_style["flex"] = f"0 0 {left_ratio:g}%"
    right_style["flex"] = f"1 1 {right_ratio:g}%"

    left_cls = merge_classes("faststrap-split-pane-left", "")
    right_cls = merge_classes("faststrap-split-pane-right", "")
    left_id = f"split-left-{uuid4().hex}"

    left_children: list[Any] = []
    if collapsible:
        left_children.append(
            Button(
                "Expand pane" if collapsed else "Collapse pane",
                type="button",
                variant="secondary",
                outline=True,
                size="sm",
                cls="faststrap-split-pane-toggle mb-2",
                aria_controls=left_id,
                aria_expanded="false" if collapsed else "true",
                data_fs_split_toggle="true",
            )
        )
    left_children.append(Div(left, cls="faststrap-split-pane-left-content"))
    left_attrs: dict[str, Any] = {"cls": left_cls, "id": left_id}
    if left_style:
        left_attrs["style"] = left_style

    right_attrs: dict[str, Any] = {"cls": right_cls}
    if right_style:
        right_attrs["style"] = right_style

    divider = Div(
        "",
        cls="faststrap-split-pane-divider",
        role="separator",
        tabindex="0",
        aria_orientation="vertical",
        aria_label="Resize panes",
        data_fs_split_divider="true",
    )

    children = [
        Div(*left_children, **left_attrs),
        divider,
        Div(right, **right_attrs),
    ]

    return Div(*children, **attrs)
