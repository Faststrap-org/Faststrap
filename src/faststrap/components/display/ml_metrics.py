"""Zero-dependency ML diagnostic display components."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Literal

from fasthtml.common import H4, Caption, Div, Span, Table, Tbody, Td, Th, Thead, Tr

from ...core._stability import beta
from ...core.base import merge_classes
from ...core.registry import register
from ...utils.attrs import convert_attrs


@register(category="display")
@beta
def ConfusionMatrix(
    matrix: Sequence[Sequence[int | float]],
    labels: Sequence[str] | None = None,
    *,
    normalize: Literal["none", "true", "pred", "all"] = "none",
    title: str | None = None,
    caption: str | None = None,
    show_counts: bool = True,
    show_totals: bool = False,
    precision: int = 1,
    **kwargs: Any,
) -> Div:
    """Render an accessible, theme-aware confusion matrix heatmap table.

    Args:
        matrix: Square 2D sequence where ``matrix[actual][predicted]`` is a count.
        labels: Optional class labels matching matrix dimensions.
        normalize: Normalization mode: ``"none"``, ``"true"`` (row), ``"pred"`` (col), or ``"all"``.
        title: Optional heading above the matrix.
        caption: Optional table caption for screen readers and context.
        show_counts: Display raw counts alongside normalized percentages when normalized.
        show_totals: Include row total column.
        precision: Decimal places for normalized percentages.
        **kwargs: Additional HTML attributes for the outer wrapper.
    """
    if normalize not in {"none", "true", "pred", "all"}:
        raise ValueError("normalize must be 'none', 'true', 'pred', or 'all'")
    rows = [list(row) for row in matrix]
    if not rows:
        raise ValueError("matrix must not be empty")
    n_classes = len(rows)
    if any(len(row) != n_classes for row in rows):
        raise ValueError("matrix must be square (N x N)")
    if labels is not None and len(labels) != n_classes:
        raise ValueError("labels length must match matrix dimension")

    resolved_labels = (
        [str(label) for label in labels]
        if labels is not None
        else [f"Class {idx}" for idx in range(n_classes)]
    )

    row_sums = [sum(float(v) for v in row) for row in rows]
    col_sums = [sum(float(rows[r][c]) for r in range(n_classes)) for c in range(n_classes)]
    grand_total = sum(row_sums)
    max_raw = max((float(v) for row in rows for v in row), default=0.0)

    header_cells = [
        Th("Actual \\ Predicted", scope="col", cls="faststrap-cm-corner text-body-secondary small")
    ]
    for label in resolved_labels:
        header_cells.append(Th(label, scope="col", cls="text-center"))
    if show_totals:
        header_cells.append(Th("Total", scope="col", cls="text-end text-body-secondary"))

    body_rows: list[Any] = []
    for r_idx, row in enumerate(rows):
        cells: list[Any] = [Th(resolved_labels[r_idx], scope="row", cls="text-nowrap")]
        for c_idx, raw_val in enumerate(row):
            val = float(raw_val)
            if normalize == "true":
                ratio = (val / row_sums[r_idx]) if row_sums[r_idx] > 0 else 0.0
            elif normalize == "pred":
                ratio = (val / col_sums[c_idx]) if col_sums[c_idx] > 0 else 0.0
            elif normalize == "all":
                ratio = (val / grand_total) if grand_total > 0 else 0.0
            else:
                ratio = (val / max_raw) if max_raw > 0 else 0.0

            clamped = max(0.0, min(1.0, ratio))
            alpha = 0.08 + (0.68 * clamped) if val > 0 else 0.02
            text_cls = "text-white" if clamped >= 0.65 and val > 0 else "text-body"

            if normalize == "none":
                display_primary = (
                    f"{int(val):,}" if float(val).is_integer() else f"{val:.{precision}f}"
                )
                cell_content: Any = Span(display_primary, cls="fw-semibold")
            else:
                pct_str = f"{clamped * 100:.{precision}f}%"
                if show_counts:
                    raw_str = f"{int(val):,}" if float(val).is_integer() else f"{val:.{precision}f}"
                    cell_content = (
                        Span(pct_str, cls="fw-semibold d-block"),
                        Span(f"({raw_str})", cls="small opacity-75"),
                    )
                else:
                    cell_content = Span(pct_str, cls="fw-semibold")

            cells.append(
                Td(
                    *(cell_content if isinstance(cell_content, tuple) else (cell_content,)),
                    cls=merge_classes("faststrap-cm-cell text-center faststrap-numeric", text_cls),
                    style=f"background-color: rgba(var(--bs-primary-rgb), {alpha:.3f});",
                )
            )
        if show_totals:
            total_val = row_sums[r_idx]
            total_str = (
                f"{int(total_val):,}"
                if float(total_val).is_integer()
                else f"{total_val:.{precision}f}"
            )
            cells.append(Td(total_str, cls="text-end faststrap-numeric text-body-secondary"))
        body_rows.append(Tr(*cells))

    table_children: list[Any] = []
    if caption:
        table_children.append(Caption(caption, cls="caption-top small text-body-secondary"))
    table_children.extend([Thead(Tr(*header_cells)), Tbody(*body_rows)])

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-confusion-matrix", user_cls),
    }
    attrs.update(convert_attrs(kwargs))

    wrapper_children: list[Any] = []
    if title:
        wrapper_children.append(H4(title, cls="h6 mb-2"))
    wrapper_children.append(
        Div(
            Table(*table_children, cls="table table-bordered align-middle mb-0"),
            cls="table-responsive",
        )
    )
    return Div(*wrapper_children, **attrs)
