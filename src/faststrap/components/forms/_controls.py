"""Helpers for associating form labels and feedback with real controls."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

_CONTROL_TAGS = {"input", "select", "textarea"}


def clone_with_control(element: Any) -> tuple[Any, Any | None]:
    """Clone a FastHTML tree and return its first form control, if any.

    FastHTML nodes are mutable. Cloning keeps wrapper helpers from changing a
    caller-owned tree while still allowing attributes to be applied to the
    actual control rather than a presentation wrapper.
    """
    cloned = deepcopy(element)
    found: list[Any] = []

    def visit(node: Any) -> None:
        if found or not hasattr(node, "attrs"):
            return
        if str(getattr(node, "tag", "")).lower() in _CONTROL_TAGS:
            found.append(node)
            return
        for child in getattr(node, "children", ()) or ():
            if isinstance(child, (tuple, list)):
                for nested in child:
                    visit(nested)
                    if found:
                        return
            else:
                visit(child)
                if found:
                    return

    visit(cloned)
    return cloned, found[0] if found else None


def add_description(control: Any, description_id: str) -> None:
    """Append a description ID without removing caller-provided references."""
    if control is None or not hasattr(control, "attrs"):
        return
    attrs = control.attrs
    raw = attrs.get("aria-describedby", attrs.get("aria_describedby", ""))
    ids = str(raw).split() if raw else []
    if description_id not in ids:
        ids.append(description_id)
    attrs.pop("aria_describedby", None)
    attrs["aria-describedby"] = " ".join(ids)


def add_classes(element: Any, *classes: str) -> None:
    """Add CSS classes to an already-constructed FastHTML element."""
    if element is None or not hasattr(element, "attrs"):
        return
    attrs = element.attrs
    existing = str(attrs.get("class") or attrs.get("cls") or "").strip()
    merged = existing
    for cls_name in classes:
        if cls_name:
            for token in str(cls_name).split():
                if token and token not in merged.split():
                    merged = f"{merged} {token}".strip()
    attrs.pop("cls", None)
    if merged:
        attrs["class"] = merged
