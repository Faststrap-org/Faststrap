"""Structured entity list component with icon/avatar, status, and action slots."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from fasthtml.common import Div

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs
from ...utils.icons import Icon
from .collections import ListItem, ListView
from .empty_state import EmptyState
from .status_badge import StatusBadge


@register(category="display")
@beta
def ResourceList(
    items: Iterable[Any] = (),
    *,
    empty_text: str = "No resources found.",
    flush: bool = False,
    label: str = "Resources",
    **kwargs: Any,
) -> Div:
    """Render a structured entity/resource list with icon, status badge, and actions.

    Each mapping entry may specify ``title`` (or ``name``), ``subtitle`` (or
    ``description``), ``icon``, ``leading``, ``status``, ``status_label``,
    ``meta``, ``trailing`` (or ``actions``), and ``href``.

    Args:
        items: Sequence of resource dicts or pre-built FastHTML elements.
        empty_text: Message displayed when ``items`` is empty.
        flush: Render flush list-group borders.
        label: Accessible ``aria-label`` for the list.
        **kwargs: Additional HTML attributes for the outer wrapper.
    """
    rendered: list[Any] = []
    for entry in items:
        if isinstance(entry, Mapping):
            title = entry.get("title", entry.get("name", "Untitled"))
            subtitle = entry.get("subtitle", entry.get("description"))
            href = entry.get("href")
            meta = entry.get("meta")
            leading = entry.get("leading")
            if leading is None and entry.get("icon"):
                leading = Icon(
                    str(entry["icon"]), cls="fs-5 text-body-secondary", aria_hidden="true"
                )

            status = entry.get("status")
            status_label = entry.get("status_label")
            if status_label is None and status:
                status_label = str(status).title()
            trailing = entry.get("trailing", entry.get("actions"))
            if status and trailing is not None:
                status_badge = StatusBadge(
                    str(status_label),
                    status=status,
                )
                trailing = Div(status_badge, trailing, cls="d-flex align-items-center gap-2")
            elif status:
                trailing = StatusBadge(
                    str(status_label),
                    status=status,
                )

            rendered.append(
                ListItem(
                    title=title,
                    subtitle=subtitle,
                    leading=leading,
                    meta=meta,
                    trailing=trailing,
                    href=href,
                )
            )
        else:
            rendered.append(entry)

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-resource-list", user_cls),
    }
    attrs.update(convert_attrs(kwargs))

    return Div(
        ListView(
            *rendered,
            flush=flush,
            empty=EmptyState(title=empty_text, centered=True),
            label=label,
        ),
        **attrs,
    )
