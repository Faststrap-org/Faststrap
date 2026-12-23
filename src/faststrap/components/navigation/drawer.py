"""Bootstrap Offcanvas (Drawer) component for side panels."""

from __future__ import annotations

from typing import Any

from fasthtml.common import H5, Div

from ...core.base import merge_classes
from ...core.registry import register
from ...core.theme import UNSET, resolve_defaults
from ...core.types import PlacementType
from ...utils.attrs import convert_attrs
from ..forms.button import CloseButton


@register(category="navigation", requires_js=True)
def Drawer(
    *children: Any,
    drawer_id: str | None = None,
    title: str | None = None,
    footer: Any | None = None,
    placement: PlacementType | None = UNSET,
    backdrop: bool | None = UNSET,
    scroll: bool | None = UNSET,
    dark: bool | None = UNSET,
    focus_trap: bool | None = UNSET,
    autofocus_selector: str | None = UNSET,
    header_cls: str | None = UNSET,
    body_cls: str | None = UNSET,
    footer_cls: str | None = UNSET,
    title_cls: str | None = UNSET,
    close_cls: str | None = UNSET,
    **kwargs: Any,
) -> Div:
    """Bootstrap Offcanvas (Drawer) component for side panels and menus.

    Args:
        *children: Drawer body content
        drawer_id: Unique ID for the drawer (required for Bootstrap JS)
        title: Drawer header title
        footer: Drawer footer content
        placement: Drawer position (start=left, end=right, top, bottom)
        backdrop: Show backdrop overlay
        scroll: Allow body scroll when drawer is open
        dark: Use dark variant (Bootstrap 5.3+)
        focus_trap: Trap keyboard focus inside the drawer
        autofocus_selector: CSS selector for the element to autofocus
        **kwargs: Additional HTML attributes (cls, hx-*, data-*, etc.)

    Returns:
        FastHTML Div element with offcanvas structure
    """
    # Resolve API defaults
    cfg = resolve_defaults(
        "Drawer",
        placement=placement,
        backdrop=backdrop,
        scroll=scroll,
        dark=dark,
        focus_trap=focus_trap,
        autofocus_selector=autofocus_selector,
        header_cls=header_cls,
        body_cls=body_cls,
        footer_cls=footer_cls,
        title_cls=title_cls,
        close_cls=close_cls,
    )

    c_placement = cfg.get("placement", "start")
    c_backdrop = cfg.get("backdrop", True)
    c_scroll = cfg.get("scroll", False)
    c_dark = cfg.get("dark", False)
    c_focus_trap = cfg.get("focus_trap", False)
    c_autofocus_selector = cfg.get("autofocus_selector")
    c_header_cls = cfg.get("header_cls", "")
    c_body_cls = cfg.get("body_cls", "")
    c_footer_cls = cfg.get("footer_cls", "")
    c_title_cls = cfg.get("title_cls", "")
    c_close_cls = cfg.get("close_cls", "")

    # Ensure drawer id
    if drawer_id is None:
        from uuid import uuid4

        drawer_id = f"drawer-{uuid4().hex}"

    # Build offcanvas classes
    classes = ["offcanvas"]
    if c_placement:
        classes.append(f"offcanvas-{c_placement}")

    if c_dark:
        classes.append("offcanvas-dark")

    # Merge with user classes
    user_cls = kwargs.pop("cls", "")
    all_classes = merge_classes(" ".join(classes), user_cls)

    # Prevent accidental conflict with our explicit id
    kwargs.pop("id", None)

    # Build attributes
    attrs: dict[str, Any] = {
        "cls": all_classes,
        "tabindex": "-1",
    }
    if title:
        attrs["aria_labelledby"] = f"{drawer_id}Label"
    else:
        attrs["aria_label"] = kwargs.pop("aria_label", "Navigation panel")

    # Configure backdrop and scroll
    if not c_backdrop:
        attrs["data_bs_backdrop"] = "false"
    if c_scroll:
        attrs["data_bs_scroll"] = "true"
    if c_focus_trap:
        attrs["data_fs_focus_trap"] = "true"
    if c_autofocus_selector:
        attrs["data_fs_autofocus"] = c_autofocus_selector

    # Convert remaining kwargs
    attrs.update(convert_attrs(kwargs))

    # Build drawer structure
    parts = []

    # Header
    if title:
        header = Div(
            H5(title, cls=merge_classes("offcanvas-title", c_title_cls), id=f"{drawer_id}Label"),
            CloseButton(cls=c_close_cls, data_bs_dismiss="offcanvas"),
            cls=merge_classes("offcanvas-header", c_header_cls),
        )
        parts.append(header)

    # Body
    body = Div(*children, cls=merge_classes("offcanvas-body", c_body_cls))
    parts.append(body)

    # Footer (optional)
    if footer is not None:
        parts.append(Div(footer, cls=merge_classes("offcanvas-footer", c_footer_cls)))

    # Create the drawer with correct attrs including id
    return Div(*parts, id=drawer_id, **attrs)
