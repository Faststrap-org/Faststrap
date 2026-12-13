"""Verification gate tests for Milestone 1 & 2 components (#4, #5, and additions)."""

from __future__ import annotations

import pytest
from fasthtml.common import A, Button, Div, to_xml

from faststrap import (
    BulkActionBar,
    CopyButton,
    DiffViewer,
    Input,
    MobileFilterSheet,
    PdfEmbed,
    PdfViewer,
    ResourceList,
    ResponsiveVisibility,
    Sidebar,
    TouchTarget,
    list_components,
)


def test_milestone1_registry_and_exports() -> None:
    registered = set(list_components())
    for name in (
        "Sidebar",
        "PdfViewer",
        "ResourceList",
        "CopyButton",
        "DiffViewer",
        "BulkActionBar",
        "MobileFilterSheet",
        "TouchTarget",
        "ResponsiveVisibility",
    ):
        assert name in registered
    assert PdfEmbed is PdfViewer


def test_sidebar_renders_shell_and_validates_breakpoint() -> None:
    html = to_xml(
        Sidebar(
            A("Overview", href="/"),
            header="Faststrap Admin",
            footer="v0.10.2",
            content=Div("Main Body", id="main-content"),
            breakpoint="md",
        )
    )
    assert "faststrap-sidebar-shell" in html
    assert "flex-md-row" in html
    assert "Faststrap Admin" in html
    assert "Main Body" in html

    with pytest.raises(ValueError, match="breakpoint"):
        Sidebar(A("x", href="/"), breakpoint="huge")


def test_pdf_viewer_renders_iframe_and_download_fallback() -> None:
    html = to_xml(PdfViewer("/assets/report.pdf", title="Q4 Report", height="500px"))
    assert 'src="/assets/report.pdf"' in html
    assert 'title="Q4 Report"' in html
    assert "height: 500px;" in html
    assert "Download PDF" in html

    with pytest.raises(ValueError, match="non-empty"):
        PdfViewer("   ")


def test_resource_list_renders_items_and_empty_state() -> None:
    html = to_xml(
        ResourceList(
            [
                {
                    "title": "model-v2.pt",
                    "subtitle": "142 MB checkpoint",
                    "icon": "box",
                    "status": "success",
                    "meta": "2m ago",
                    "trailing": A("Open", href="/models/2"),
                }
            ]
        )
    )
    assert "model-v2.pt" in html
    assert "142 MB checkpoint" in html
    assert "bi-box" in html
    assert "Success" in html

    empty_html = to_xml(ResourceList([], empty_text="Nothing uploaded yet."))
    assert "Nothing uploaded yet." in empty_html


def test_copy_button_and_diff_viewer() -> None:
    copy_html = to_xml(CopyButton(text="pip install faststrap", copied_label="Done!"))
    assert 'data-fs-copy="true"' in copy_html
    assert 'data-fs-copy-text="pip install faststrap"' in copy_html
    assert 'data-fs-copy-copied-label="Done!"' in copy_html

    with pytest.raises(ValueError, match="requires either"):
        CopyButton()

    diff_html = to_xml(DiffViewer("a = 1\nb = 2\n", "a = 1\nb = 3\n", title="Patch"))
    assert "Patch" in diff_html
    assert "faststrap-diff-add" in diff_html
    assert "faststrap-diff-del" in diff_html
    assert "+b = 3" in diff_html


def test_bulk_action_bar_visibility_and_clear_action() -> None:
    hidden_html = to_xml(BulkActionBar(Button("Delete"), count=0))
    assert "d-none" in hidden_html

    shown_html = to_xml(
        BulkActionBar(
            Button("Archive"),
            count=3,
            clear_hx_post="/items/clear",
            hx_target="#items",
        )
    )
    assert "3 selected" in shown_html
    assert "d-none" not in shown_html
    assert 'hx-post="/items/clear"' in shown_html
    assert "Archive" in shown_html

    with pytest.raises(ValueError, match=">= 0"):
        BulkActionBar(count=-1)


def test_mobile_filter_sheet_touch_target_and_responsive_visibility() -> None:
    mfs_html = to_xml(
        MobileFilterSheet(
            Input("q", label="Search"),
            sheet_id="filters-sheet",
            active_count=2,
        )
    )
    assert 'data-bs-target="#filters-sheet"' in mfs_html
    assert 'id="filters-sheet"' in mfs_html
    assert "2 active filters" in mfs_html

    tt_html = to_xml(TouchTarget(A("Edit", href="/edit"), min_size=48))
    assert "min-width: 48px; min-height: 48px;" in tt_html
    with pytest.raises(ValueError, match=">= 24"):
        TouchTarget(A("x", href="/"), min_size=16)

    show_html = to_xml(ResponsiveVisibility("Desktop", show_on="md", display="flex"))
    assert "d-none d-md-flex" in show_html
    hide_html = to_xml(ResponsiveVisibility("Mobile", hide_on="lg"))
    assert "d-block d-lg-none" in hide_html
    with pytest.raises(ValueError, match="either"):
        ResponsiveVisibility("x", show_on="md", hide_on="lg")
