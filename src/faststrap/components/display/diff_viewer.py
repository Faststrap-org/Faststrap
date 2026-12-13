"""Zero-dependency code and text DiffViewer component."""

from __future__ import annotations

import difflib
from collections.abc import Sequence
from typing import Any, Literal

from fasthtml.common import H4, Div, Pre, Span

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


@register(category="display")
@beta
def DiffViewer(
    old_text: str = "",
    new_text: str = "",
    *,
    unified_diff: str | Sequence[str] | None = None,
    title: str | None = None,
    old_label: str = "before",
    new_label: str = "after",
    context_lines: int = 3,
    max_height: str = "24rem",
    **kwargs: Any,
) -> Div:
    """Render an auto-escaped unified diff viewer for code edits and agent traces.

    Pass either ``old_text`` + ``new_text`` (diffed via stdlib ``difflib``) or a
    pre-computed ``unified_diff`` string/sequence.
    """
    if unified_diff is not None:
        diff_lines = (
            list(unified_diff.splitlines())
            if isinstance(unified_diff, str)
            else [str(line).rstrip("\r\n") for line in unified_diff]
        )
    else:
        diff_lines = list(
            difflib.unified_diff(
                old_text.splitlines(),
                new_text.splitlines(),
                fromfile=old_label,
                tofile=new_label,
                n=context_lines,
                lineterm="",
            )
        )

    line_nodes: list[Any] = []
    if not diff_lines:
        line_nodes.append(Div("No differences.", cls="text-body-secondary small fst-italic p-3"))
    else:
        for idx, line in enumerate(diff_lines, 1):
            kind: Literal["add", "del", "hunk", "ctx"] = "ctx"
            row_cls = "faststrap-diff-line px-2"
            if line.startswith(("+++", "---")):
                kind = "hunk"
                row_cls = (
                    "faststrap-diff-line faststrap-diff-meta px-2 text-body-secondary fw-semibold"
                )
            elif line.startswith("@@"):
                kind = "hunk"
                row_cls = (
                    "faststrap-diff-line faststrap-diff-hunk px-2 bg-info-subtle text-info-emphasis"
                )
            elif line.startswith("+"):
                kind = "add"
                row_cls = "faststrap-diff-line faststrap-diff-add px-2 bg-success-subtle text-success-emphasis"
            elif line.startswith("-"):
                kind = "del"
                row_cls = "faststrap-diff-line faststrap-diff-del px-2 bg-danger-subtle text-danger-emphasis"

            line_nodes.append(
                Div(
                    Span(f"{idx:>4} ", cls="text-body-secondary user-select-none me-2 opacity-75"),
                    Span(line),
                    cls=row_cls,
                    data_fs_diff_kind=kind,
                )
            )

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-diff-viewer card overflow-hidden", user_cls),
    }
    attrs.update(convert_attrs(kwargs))

    children: list[Any] = []
    if title:
        children.append(Div(H4(title, cls="h6 mb-0"), cls="card-header py-2 px-3"))
    children.append(
        Pre(
            *line_nodes,
            cls="faststrap-diff-body mb-0 py-2 font-monospace small overflow-auto text-nowrap",
            style=f"max-height: {max_height};",
        )
    )
    return Div(*children, **attrs)
