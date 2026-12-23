"""Zero-dependency clipboard copy button component."""

from __future__ import annotations

from typing import Any

from fasthtml.common import Button as FTButton
from fasthtml.common import Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...core.types import SizeType, VariantType
from ...utils.attrs import convert_attrs
from ...utils.icons import Icon


@register(category="forms", requires_faststrap_runtime=True)
@beta
def CopyButton(
    text: str | None = None,
    *,
    target: str | None = None,
    label: str = "Copy",
    copied_label: str = "Copied!",
    icon: str | None = "clipboard",
    variant: VariantType = "secondary",
    outline: bool = True,
    size: SizeType | None = "sm",
    timeout_ms: int = 1800,
    **kwargs: Any,
) -> FTButton:
    """Render a clipboard copy button wired via ``faststrap-init.js``.

    Supply either literal ``text`` to copy or a CSS selector ``target`` whose
    ``textContent`` (or ``value``) will be copied.
    """
    if text is None and not target:
        raise ValueError("CopyButton requires either `text` or `target`")

    size_cls = f"btn-{size}" if size in {"sm", "lg"} else ""
    user_cls = kwargs.pop("cls", "")

    children: list[Any] = []
    if icon:
        children.append(Icon(icon, aria_hidden="true"))
    children.append(Span(label, data_fs_copy_label="true"))

    btn_variant = f"btn-outline-{variant}" if outline else f"btn-{variant}"
    attrs: dict[str, Any] = {
        "type": "button",
        "cls": merge_classes(
            "faststrap-copy-button btn d-inline-flex align-items-center gap-1",
            btn_variant,
            size_cls,
            user_cls,
        ),
        "data_fs_copy": "true",
        "data_fs_copy_copied_label": copied_label,
        "data_fs_copy_timeout": str(max(300, timeout_ms)),
        "aria_label": kwargs.pop("aria_label", label),
    }
    if text is not None:
        attrs["data_fs_copy_text"] = text
    if target is not None:
        attrs["data_fs_copy_target"] = target

    attrs.update(convert_attrs(kwargs))
    return FTButton(*children, **attrs)
