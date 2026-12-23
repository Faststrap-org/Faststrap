"""Offline and network-resilience UI primitives for M2 Offline PWA workflows."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any, Literal

from fasthtml.common import A, Button, Div, Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...core.types import VariantType
from ...utils.attrs import convert_attrs
from ...utils.icons import Icon
from ..display.collections import ListItem, ListView
from ..display.empty_state import EmptyState

SyncStatus = Literal["synced", "syncing", "offline", "error"]


@register(category="feedback", requires_faststrap_runtime=True)
@beta
def OfflineBanner(
    *children: Any,
    message: str = "You are currently offline. Changes will sync when reconnected.",
    variant: VariantType = "warning",
    icon: str | None = "wifi-off",
    show: bool = False,
    dismissible: bool = False,
    **kwargs: Any,
) -> Div:
    """Render an offline status banner that reacts to browser online/offline events."""
    user_cls = kwargs.pop("cls", "")
    body: list[Any] = []
    if icon:
        body.append(Icon(icon, aria_hidden="true", cls="flex-shrink-0"))
    content_nodes = list(children) if children else [message]
    body.append(Div(*content_nodes, cls="flex-grow-1 min-w-0"))
    if dismissible:
        body.append(
            Button(
                type="button",
                cls="btn-close flex-shrink-0",
                data_bs_dismiss="alert",
                aria_label="Dismiss offline notice",
            )
        )

    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-offline-banner alert d-flex align-items-center gap-2 mb-0",
            f"alert-{variant}",
            "" if show else "d-none",
            user_cls,
        ),
        "role": "status",
        "aria_live": "polite",
        "data_fs_offline_banner": "true",
    }
    attrs.update(convert_attrs(kwargs))
    return Div(*body, **attrs)


@register(category="feedback")
@beta
def SyncQueueBadge(
    count: int = 0,
    *,
    label: str = "pending",
    variant: VariantType = "warning",
    pill: bool = True,
    show_zero: bool = False,
    **kwargs: Any,
) -> Span:
    """Render a badge showing the number of queued offline mutations."""
    if count < 0:
        raise ValueError("count must be >= 0")

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-sync-queue-badge badge",
            f"text-bg-{variant}",
            "rounded-pill" if pill else "",
            "d-none" if (count == 0 and not show_zero) else "",
            user_cls,
        ),
        "data_fs_sync_badge": "true",
        "data_fs_sync_count": str(count),
        "aria_label": f"{count} {label}",
    }
    attrs.update(convert_attrs(kwargs))
    return Span(f"{count} {label}", **attrs)


@register(category="feedback")
@beta
def SyncStatusIndicator(
    status: SyncStatus = "synced",
    *,
    label: str | None = None,
    last_synced: str | None = None,
    **kwargs: Any,
) -> Span:
    """Render a compact sync-state indicator for offline-capable apps."""
    status_map: dict[SyncStatus, tuple[str, str, str]] = {
        "synced": ("success", "check-circle-fill", "Synced"),
        "syncing": ("primary", "arrow-repeat", "Syncing"),
        "offline": ("warning", "wifi-off", "Offline"),
        "error": ("danger", "exclamation-triangle-fill", "Sync error"),
    }
    if status not in status_map:
        raise ValueError("status must be 'synced', 'syncing', 'offline', or 'error'")

    variant, icon_name, default_label = status_map[status]
    display_label = label or default_label
    user_cls = kwargs.pop("cls", "")

    parts: list[Any] = [
        Icon(
            icon_name,
            aria_hidden="true",
            cls="fx-spin" if status == "syncing" else "",
        ),
        Span(display_label),
    ]
    if last_synced:
        parts.append(Span(f"· {last_synced}", cls="opacity-75 small"))

    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-sync-status badge d-inline-flex align-items-center gap-1 rounded-pill",
            f"text-bg-{variant}",
            user_cls,
        ),
        "role": "status",
        "aria_live": "polite",
        "data_fs_sync_status": status,
    }
    attrs.update(convert_attrs(kwargs))
    return Span(*parts, **attrs)


@register(category="feedback")
@beta
def PendingChangesList(
    items: Iterable[Any] = (),
    *,
    title: str = "Pending Changes",
    empty_text: str = "All changes synced.",
    on_retry_all: str | None = None,
    hx_target: str | None = None,
    **kwargs: Any,
) -> Div:
    """Render queued offline mutations with optional retry actions."""
    item_list = list(items)
    rows: list[Any] = []
    for entry in item_list:
        if isinstance(entry, Mapping):
            item_title = entry.get("title", entry.get("action", "Pending mutation"))
            subtitle = entry.get("subtitle", entry.get("detail"))
            meta = entry.get("timestamp", entry.get("status"))
            retry_href = entry.get("retry_href")
            trailing = (
                A("Retry", href=retry_href, cls="btn btn-sm btn-outline-primary")
                if retry_href
                else None
            )
            rows.append(
                ListItem(
                    title=item_title,
                    subtitle=subtitle,
                    meta=meta,
                    trailing=trailing,
                    density="compact",
                )
            )
        else:
            rows.append(entry)

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-pending-changes card", user_cls),
    }
    attrs.update(convert_attrs(kwargs))

    header_parts: list[Any] = [Span(title, cls="fw-semibold")]
    if on_retry_all and rows:
        btn_attrs: dict[str, Any] = {
            "type": "button",
            "cls": "btn btn-sm btn-primary",
            "hx_post": on_retry_all,
        }
        if hx_target:
            btn_attrs["hx_target"] = hx_target
        header_parts.append(Button("Retry all", **btn_attrs))

    header = Div(
        *header_parts,
        cls="card-header d-flex align-items-center justify-content-between py-2 px-3",
    )
    body = ListView(
        *rows,
        flush=True,
        empty=EmptyState(title=empty_text, centered=True),
        label=title,
    )
    return Div(header, body, **attrs)
