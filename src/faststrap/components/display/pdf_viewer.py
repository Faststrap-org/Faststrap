"""Zero-dependency PDF viewer / embed display component."""

from __future__ import annotations

from typing import Any

from fasthtml.common import A, Div, Iframe, P

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


@register(category="display")
@beta
def PdfViewer(
    src: str,
    *,
    title: str = "PDF Document",
    height: str = "600px",
    download_label: str = "Download PDF",
    show_download: bool = True,
    fallback_text: str = "Your browser cannot display this PDF inline.",
    **kwargs: Any,
) -> Div:
    """Render a zero-dependency responsive PDF embed with an accessible download fallback.

    Args:
        src: URL or asset path to the PDF file.
        title: Accessible iframe title attribute.
        height: CSS height for the embedded viewer.
        download_label: Label for the fallback/header download link.
        show_download: Render a visible download bar alongside the embed.
        fallback_text: Text rendered inside the iframe fallback.
        **kwargs: Additional HTML attributes for the outer wrapper.
    """
    if not src or not src.strip():
        raise ValueError("src must be a non-empty URL or path")

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-pdf-viewer card overflow-hidden", user_cls),
    }
    attrs.update(convert_attrs(kwargs))

    parts: list[Any] = []
    if show_download:
        parts.append(
            Div(
                Div(title, cls="fw-semibold small text-truncate"),
                A(
                    download_label,
                    href=src,
                    download=True,
                    cls="btn btn-sm btn-outline-primary flex-shrink-0",
                ),
                cls="card-header d-flex align-items-center justify-content-between gap-2 py-2 px-3",
            )
        )

    parts.append(
        Div(
            Iframe(
                P(
                    fallback_text,
                    " ",
                    A(download_label, href=src, download=True),
                ),
                src=src,
                title=title,
                cls="w-100 border-0 d-block",
                style=f"height: {height};",
                loading="lazy",
            ),
            cls="faststrap-pdf-frame bg-body-tertiary",
        )
    )
    return Div(*parts, **attrs)


PdfEmbed = PdfViewer
