"""Modern toast surfaces for polished feedback."""

from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import Any, Literal, TypedDict

from fasthtml.common import Button as FTButton
from fasthtml.common import Div, P, Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...core.theme import UNSET, resolve_defaults
from ...core.visual import RadiusToken, ShadowToken, radius_class, shadow_class
from ...utils.attrs import convert_attrs
from ...utils.icons import Icon

ToastStyle = Literal["solid", "soft", "glass", "minimal"]
ToastIntent = Literal["success", "error", "warning", "info", "loading"]
ToastAnimation = Literal["slide", "fade", "zoom", "none"]
ToastCloseReason = Literal["auto", "manual", "escape", "swipe"]


class ToastAction(TypedDict, total=False):
    label: str
    onClick: str
    style: Literal["primary", "secondary", "destructive", "outline"]
    loading: bool


@dataclass
class ToastPlacement:
    position: Literal[
        "top-left",
        "top-center",
        "top-right",
        "bottom-left",
        "bottom-center",
        "bottom-right",
        "top-start",
        "top-end",
        "bottom-start",
        "bottom-end",
        "middle-start",
        "middle-center",
        "middle-end",
    ] = "bottom-right"
    offset: int = 16
    gutter: int = 8


TOAST_ICONS: dict[str, str] = {
    "primary": "info-circle",
    "secondary": "circle",
    "success": "check-circle",
    "danger": "x-circle",
    "warning": "exclamation-triangle",
    "info": "info-circle",
    "light": "bell",
    "dark": "bell",
    "link": "bell",
    "error": "x-circle",
    "loading": "arrow-clockwise",
}

_VARIANT_TO_INTENT = {
    "primary": "info",
    "secondary": "info",
    "success": "success",
    "danger": "error",
    "warning": "warning",
    "info": "info",
    "light": "info",
    "dark": "info",
    "link": "info",
}

# Map semantic intents to valid Bootstrap color utilities: Bootstrap has no
# `error`/`loading` color names, so raw `border-error`/`text-loading` would
# silently no-op. `data-fs-intent` still carries the semantic value for theming.
_INTENT_TO_BOOTSTRAP_COLOR: dict[str, str] = {
    "success": "success",
    "warning": "warning",
    "info": "info",
    "error": "danger",
    "loading": "primary",
}

# ToastAction style literals mapped to real Bootstrap button classes; raw
# `btn-*` strings are passed through untouched for custom styling.
_ACTION_STYLE_CLASSES: dict[str, str] = {
    "primary": "btn-primary",
    "secondary": "btn-secondary",
    "destructive": "btn-danger",
    "outline": "btn-outline-secondary",
    "link": "btn-link",
}


_POSITION_ALIASES = {
    "top-right": "top-end",
    "top-left": "top-start",
    "bottom-right": "bottom-end",
    "bottom-left": "bottom-start",
}


def _browser_event_name(value: Any, *, parameter: str) -> str | None:
    """Return a safe browser event name without embedding executable JS."""
    if value is None:
        return None
    if isinstance(value, str) and value.strip():
        return value.strip()
    warnings.warn(
        f"ModernToast({parameter}=...) accepts a browser event name string; "
        "Python callables cannot run in the browser and were ignored.",
        RuntimeWarning,
        stacklevel=3,
    )
    return None


@register(category="feedback")
@beta
def ModernToast(
    title: str,
    message: str | None = None,
    *,
    intent: ToastIntent | str | None = UNSET,
    visual_style: ToastStyle = "glass",
    placement: ToastPlacement | None = None,
    duration: int | Literal["infinite"] | None = UNSET,
    icon: str | None = None,
    action: ToastAction | Any | None = None,
    cancel: ToastAction | Any | None = None,
    dismissible: bool = True,
    pause_on_hover: bool = True,
    animation: ToastAnimation = "slide",
    variant: str | None = UNSET,
    position: str | None = UNSET,
    style: str | None = UNSET,
    on_dismiss: Any | None = None,
    dedupe_key: str | None = None,
    show_progress: bool = False,
    radius: RadiusToken | str | None = None,
    shadow: ShadowToken | str | None = None,
    title_cls: str = "",
    message_cls: str = "",
    close_button_cls: str = "",
    **kwargs: Any,
) -> Div:
    """Render an opinionated modern toast surface.

    Args:
        title: Primary toast heading.
        message: Optional supporting body text.
        intent: Semantic intent driving color and live-region role.
        visual_style: Surface treatment (``solid``, ``soft``, ``glass``,
            ``minimal``).
        placement: Positioned placement (position/offset/gutter).
        duration: Auto-dismiss delay in ms, or ``"infinite"`` to disable.
        icon: Bootstrap icon name override.
        action: Optional action button spec or custom element.
        cancel: Optional cancel button spec or custom element.
        dismissible: Render a close button.
        pause_on_hover: Pause the auto-dismiss timer while hovered/focused.
        animation: Enter/exit animation style.
        radius: Radius token overriding the default ``rounded-4``
            (e.g. ``md`` for a calmer surface in dense dashboards).
        shadow: Shadow token overriding the default ``shadow-lg``.
        title_cls: Extra classes for the title line.
        message_cls: Extra classes for the message paragraph.
        close_button_cls: Extra classes for the dismiss button.
        on_dismiss: Optional browser event name dispatched when the toast is
            dismissed. The runtime always dispatches
            ``faststrap:toast-dismiss``; this adds a named event as well.
        **kwargs: Additional HTML attributes (``cls``, ``css_vars``, hx-*, ...).
    """
    resolved_intent = intent
    if variant is not UNSET and variant is not None:
        warnings.warn(
            "ModernToast(variant=...) is deprecated; use intent=... instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        resolved_intent = _VARIANT_TO_INTENT.get(variant, intent)

    resolved_position = "bottom-right"
    if placement is not None:
        resolved_position = placement.position
    elif position is not UNSET and position is not None:
        warnings.warn(
            "ModernToast(position=...) is deprecated; use placement=ToastPlacement(position=...) instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        resolved_position = _POSITION_ALIASES.get(position, position)

    resolved_style: str = visual_style
    if style is not UNSET and style is not None:
        warnings.warn(
            "ModernToast(style=...) is deprecated; use visual_style=... instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        resolved_style = style

    # Global defaults support (set_component_defaults("ModernToast", ...))
    cfg = resolve_defaults("ModernToast", intent=resolved_intent, duration=duration)
    resolved_intent = str(cfg.get("intent") or "info")
    c_bootstrap_color = _INTENT_TO_BOOTSTRAP_COLOR.get(resolved_intent, resolved_intent)
    resolved_duration = cfg.get("duration")
    if resolved_duration is None:
        resolved_duration = 4000

    duration_ms = 0 if resolved_duration == "infinite" else int(resolved_duration)

    user_cls = kwargs.pop("cls", "")
    resolved_icon = icon if icon is not None else TOAST_ICONS.get(resolved_intent)
    base_radius_cls = radius_class(radius) or "rounded-4"
    base_shadow_cls = shadow_class(shadow) or "shadow-lg"
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-modern-toast d-flex gap-3 border p-3 position-relative overflow-hidden",
            base_radius_cls,
            base_shadow_cls,
            f"faststrap-modern-toast-{resolved_style}",
            f"border-{c_bootstrap_color}",
            user_cls,
        ),
        "role": "status" if resolved_intent not in {"danger", "warning", "error"} else "alert",
        "aria_live": (
            "assertive" if resolved_intent in {"danger", "warning", "error"} else "polite"
        ),
        "aria_atomic": "true",
        "data_fs_modern_toast": "true",
        "data_fs_intent": resolved_intent,
        "data_fs_position": resolved_position,
        "data_fs_duration": str(duration_ms),
        "data_fs_animation": animation,
        "data_fs_pause_on_hover": "true" if pause_on_hover else "false",
    }
    if dedupe_key:
        attrs["data_fs_dedupe_key"] = dedupe_key
    if show_progress and duration_ms > 0:
        attrs["data_fs_progress"] = "true"
        attrs["style"] = f"--fs-toast-duration: {duration_ms}ms;"
    if dismissible:
        attrs["data_fs_dismiss"] = "true"
    dismiss_event = _browser_event_name(on_dismiss, parameter="on_dismiss")
    if dismiss_event:
        attrs["data_fs_dismiss_event"] = dismiss_event
    attrs.update(convert_attrs(kwargs))

    parts: list[Any] = []
    if resolved_icon:
        parts.append(
            Span(
                Icon(resolved_icon, cls=f"text-{c_bootstrap_color}", aria_hidden="true"),
                cls="fs-5 lh-1 mt-1",
            )
        )

    body_parts: list[Any] = [Span(title, cls=merge_classes("fw-semibold d-block", title_cls))]
    if message:
        body_parts.append(P(message, cls=merge_classes("small text-muted mb-0", message_cls)))
    if action:
        if isinstance(action, dict):
            action_label = action.get("label", "")
            action_style = _ACTION_STYLE_CLASSES.get(
                action.get("style", "link"), action.get("style", "link")
            )
            action_cls = merge_classes(
                "btn", action_style, "disabled" if action.get("loading") else None
            )
            action_event = _browser_event_name(action.get("onClick"), parameter="action['onClick']")
            action_attrs: dict[str, Any] = {
                "type": "button",
                "cls": action_cls,
                "aria_label": action_label,
            }
            if action_event:
                action_attrs["data_fs_action_event"] = action_event
            action_btn = FTButton(
                action_label,
                **action_attrs,
            )
            body_parts.append(Div(action_btn, cls="mt-2"))
        else:
            body_parts.append(Div(action, cls="mt-2"))
    if cancel:
        if isinstance(cancel, dict):
            cancel_label = cancel.get("label", "")
            cancel_style = _ACTION_STYLE_CLASSES.get(
                cancel.get("style", "link"), cancel.get("style", "link")
            )
            cancel_cls = merge_classes(
                "btn", cancel_style, "disabled" if cancel.get("loading") else None
            )
            cancel_event = _browser_event_name(cancel.get("onClick"), parameter="cancel['onClick']")
            cancel_attrs: dict[str, Any] = {
                "type": "button",
                "cls": cancel_cls,
                "aria_label": cancel_label,
            }
            if cancel_event:
                cancel_attrs["data_fs_action_event"] = cancel_event
            cancel_btn = FTButton(
                cancel_label,
                **cancel_attrs,
            )
            body_parts.append(Div(cancel_btn, cls="mt-2"))
        else:
            body_parts.append(Div(cancel, cls="mt-2"))
    parts.append(Div(*body_parts, cls="flex-grow-1 min-w-0"))

    if dismissible:
        parts.append(
            FTButton(
                type="button",
                cls=merge_classes("btn-close", close_button_cls),
                aria_label="Dismiss notification",
                data_fs_dismiss="true",
            )
        )

    if show_progress and duration_ms > 0:
        parts.append(
            Div(
                cls=f"faststrap-modern-toast-progress bg-{c_bootstrap_color}",
                aria_hidden="true",
            )
        )

    return Div(*parts, **attrs)


@register(category="feedback")
@beta
def ModernToastStack(
    *toasts: Any,
    placement: ToastPlacement | None = None,
    gap: int = 8,
    max_visible: int = 5,
    position: str | None = UNSET,
    **kwargs: Any,
) -> Div:
    """Render a positioned stack of ModernToast components.

    Args:
        *toasts: Toast children.
        placement: Stack position/offset/gutter.
        gap: Bootstrap gap utility suffix; used when ``placement.gutter`` is
            left at its default (the default ``8`` preserves the historical
            2rem spacing).
        max_visible: Toasts visible at once; extras queue (hidden) until
            others dismiss.
        position: Deprecated; use ``placement`` instead.
        **kwargs: Additional HTML attributes.
    """
    if position is not UNSET and position is not None:
        warnings.warn(
            "ModernToastStack(position=...) is deprecated; use placement=ToastPlacement(position=...) instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        normalized = _POSITION_ALIASES.get(position, position)
        placement = ToastPlacement(position=normalized)  # type: ignore[arg-type]

    resolved_placement = placement or ToastPlacement()
    user_cls = kwargs.pop("cls", "")
    position_classes = {
        "top-start": "top-0 start-0",
        "top-center": "top-0 start-50 translate-middle-x",
        "top-end": "top-0 end-0",
        "top-left": "top-0 start-0",
        "top-right": "top-0 end-0",
        "bottom-start": "bottom-0 start-0",
        "bottom-center": "bottom-0 start-50 translate-middle-x",
        "bottom-end": "bottom-0 end-0",
        "bottom-left": "bottom-0 start-0",
        "bottom-right": "bottom-0 end-0",
        "middle-start": "top-50 start-0 translate-middle-y",
        "middle-center": "top-50 start-50 translate-middle",
        "middle-end": "top-50 end-0 translate-middle-y",
    }
    offset_style = f"--fs-toast-offset: {resolved_placement.offset}px;"
    gap_cls = f"gap-{gap}" if 0 <= gap <= 5 else "gap-2"
    if resolved_placement.gutter != 8:
        # An explicit gutter (px) takes precedence over the gap utility.
        gap_cls = ""
        offset_style += f" gap: {resolved_placement.gutter * 0.25}rem;"
    attrs: dict[str, Any] = {
        "cls": merge_classes(
            "faststrap-modern-toast-stack position-fixed d-grid",
            gap_cls,
            position_classes.get(resolved_placement.position, position_classes["bottom-right"]),
            user_cls,
        ),
        "data_fs_modern_toast_stack": "true",
        "data_fs_position": resolved_placement.position,
        "data_fs_max_visible": str(max_visible),
        "data_fs_gutter": str(resolved_placement.gutter),
        "style": "z-index: var(--fs-toast-z-index, var(--fs-layer-notification, 1080)); "
        f"padding: var(--fs-toast-offset, 16px); {offset_style}",
    }
    attrs.update(convert_attrs(kwargs))
    return Div(*toasts, **attrs)
