"""Tag/Chip component for interactive labels and filters."""

from __future__ import annotations

from typing import Any, Literal

from fasthtml.common import Button, Div, Span
from fasthtml.core import FT

from ...core._stability import beta, stable
from ...core.base import merge_classes
from ...core.registry import register
from ...core.types import VariantType
from ...utils.attrs import convert_attrs
from ...utils.icons import Icon


@register(category="display", requires_faststrap_runtime=True)
@stable
def Tag(
    children: str | tuple,
    *,
    variant: VariantType = "secondary",
    size: Literal["sm", "md"] = "md",
    removable: bool = False,
    icon: str | None = None,
    on_remove: str | None = None,
    **kwargs: Any,
) -> Span:
    """Render a tag/chip component.

    Different from Badge: Tags are interactive, often removable, and used for
    filtering/labeling. Badge is purely informational.

    Args:
        children: Tag text content
        variant: Bootstrap color variant
        size: Tag size (sm or md)
        removable: Show a close/remove button
        icon: Optional leading icon name (Remix Icon)
        on_remove: HTMX attribute for removal (e.g. hx-delete="/tags/1")
        **kwargs: Additional HTML attributes (cls, id, hx-*, data-*, etc.)

    Returns:
        FastHTML Span element with tag/chip styling
    """
    user_cls = kwargs.pop("cls", "")

    classes = ["badge", "d-inline-flex", "align-items-center", "gap-1"]

    # Variant
    if variant:
        classes.append(f"text-bg-{variant}")

    # Size
    if size == "sm":
        classes.append("badge-sm")
    else:
        classes.extend(["px-2", "py-1"])

    # Interactive styling
    classes.append("user-select-none")

    attrs: dict[str, Any] = {
        "cls": merge_classes(" ".join(classes), user_cls),
        "data_fs_tag": "true",
    }
    attrs.update(convert_attrs(kwargs))

    parts: list[Any] = []

    # Leading icon
    if icon:
        parts.append(
            Span(
                Icon(icon, cls="align-middle", aria_hidden="true"),
                style="font-size: 0.85em;",
            )
        )

    # Label text
    parts.append(Span(children, cls="align-middle"))

    # Remove button
    if removable:
        light_surface = variant in {"light", "warning", "info"}
        remove_cls = "btn-close ms-1" if light_surface else "btn-close btn-close-white ms-1"
        remove_style = (
            "font-size: 0.65em;"
            if light_surface
            else "font-size: 0.65em; filter: brightness(0) invert(1);"
        )
        remove_attrs: dict[str, Any] = {
            "type": "button",
            "cls": remove_cls,
            "aria_label": "Remove",
            "style": remove_style,
        }
        if on_remove:
            # Parse the on_remove string as HTMX attributes
            # e.g. "hx-delete='/tags/1'" or "hx-trigger='click' hx-delete='/tags/1'"
            htmx_pairs = _parse_htmx_attrs(on_remove)
            remove_attrs.update(htmx_pairs)
        parts.append(Button(**remove_attrs))

    return Span(*parts, **attrs)


@register(category="display")
@beta
def Chip(
    children: str | tuple,
    *,
    variant: VariantType = "secondary",
    size: Literal["sm", "md", "lg"] = "md",
    selected: bool = False,
    removable: bool = False,
    icon: str | None = None,
    on_remove: str | None = None,
    value: str | None = None,
    href: str | None = None,
    **kwargs: Any,
) -> FT:
    """Render a selectable/removable chip for filters and compact metadata."""
    tag_size = "md" if size == "lg" else size
    chip = Tag(
        children,
        variant=variant,
        size=tag_size,
        removable=removable,
        icon=icon,
        on_remove=on_remove,
        **kwargs,
    )
    explicit_type = "type" in chip.attrs
    has_htmx_action = any(
        str(key).lower().replace("_", "-").startswith("hx-") for key in chip.attrs
    )
    if removable and (href is not None or explicit_type or has_htmx_action):
        raise ValueError("removable chips cannot also be links or action controls")
    if href is not None:
        if explicit_type and str(chip.attrs.get("type", "")).lower() in {
            "button",
            "submit",
            "reset",
        }:
            raise ValueError("link chips cannot also specify a button type")
        chip.tag = "a"
        chip.attrs["href"] = href
    elif explicit_type or has_htmx_action or (selected and not removable):
        chip.tag = "button"
        chip.attrs.setdefault("type", "button")
    chip_attrs = chip.attrs
    chip_attrs["data-fs-chip"] = "true"
    current_cls = chip_attrs.get("class", chip_attrs.get("cls", ""))
    if size == "lg":
        current_cls = merge_classes(current_cls, "chip-lg px-3 py-2 fs-6")
    if selected:
        current_cls = merge_classes(current_cls, "chip-selected")
        if chip.tag == "button":
            chip_attrs["aria-pressed"] = "true"
        elif chip.tag == "a":
            chip_attrs["aria-current"] = "true"
    chip_attrs["class"] = current_cls
    if "cls" in chip_attrs:
        del chip_attrs["cls"]
    if value is not None:
        chip_attrs["data-fs-value"] = value
    return chip


@register(category="display")
@beta
def ChipGroup(
    *chips: Any,
    selected: int | None = None,
    label: str | None = None,
    gap: int | str = 2,
    wrap: bool = True,
    **kwargs: Any,
) -> Div:
    """Group chips into a wrapping filter or metadata control row."""
    chip_list = list(chips)
    if selected is not None and not 0 <= selected < len(chip_list):
        raise ValueError("selected must refer to an existing chip index")
    for index, chip in enumerate(chip_list):
        if selected is None or not hasattr(chip, "attrs"):
            continue
        chip_attrs = chip.attrs
        current_cls = chip_attrs.get("class", chip_attrs.get("cls", ""))
        current_cls = " ".join(
            token for token in str(current_cls).split() if token != "chip-selected"
        )
        is_selected = index == selected
        if is_selected:
            current_cls = merge_classes(current_cls, "chip-selected")
        tag = getattr(chip, "tag", "")
        removable = any(
            getattr(child, "tag", "") == "button" for child in getattr(chip, "children", ())
        )
        if tag == "a":
            chip_attrs.pop("aria-pressed", None)
            if is_selected:
                chip_attrs["aria-current"] = "true"
            else:
                chip_attrs.pop("aria-current", None)
        elif tag == "button" or (not removable and tag == "span"):
            if tag == "span" and not removable:
                chip.tag = "button"
                chip_attrs.setdefault("type", "button")
            chip_attrs.pop("aria-current", None)
            chip_attrs["aria-pressed"] = "true" if is_selected else "false"
        else:
            chip_attrs.pop("aria-pressed", None)
            chip_attrs.pop("aria-current", None)
        chip_attrs["class"] = current_cls
        if "cls" in chip_attrs:
            del chip_attrs["cls"]

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-chip-group d-flex align-items-center",
            "flex-wrap" if wrap else "flex-nowrap",
            f"gap-{gap}",
            user_cls,
        ),
        "role": "group",
    }
    if label:
        attrs["aria_label"] = label
    attrs.update(convert_attrs(kwargs))
    return Div(*chip_list, **attrs)


def _parse_htmx_attrs(attr_string: str) -> dict[str, str]:
    """Parse HTMX attribute string into a dict.

    Accepts format like "hx-delete='/tags/1'" or "hx-trigger='click' hx-delete='/tags/1'"
    """
    result: dict[str, str] = {}
    if not attr_string:
        return result

    # Simple parser for hx-*='value' or hx-*="value" pairs
    import re

    pattern = r"(hx-[\w-]+)\s*=\s*(?:'([^']*)'|\"([^\"]*)\")"
    for match in re.finditer(pattern, attr_string):
        key = match.group(1)
        value = match.group(2) if match.group(2) is not None else match.group(3)
        # Convert hx_delete -> hx-delete for FastHTML
        attr_name = key.replace("_", "-")
        result[attr_name] = value

    return result
