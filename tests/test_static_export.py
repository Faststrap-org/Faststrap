"""Tests for static site export utilities."""

from __future__ import annotations

from pathlib import Path

import pytest
from fasthtml.common import H1, A, Div, FastHTML, Script

from faststrap import add_bootstrap, mount_assets
from faststrap.static_export import _collect_static_files, _rewrite_urls, export_static


def test_rewrite_urls_handles_root_nested_and_external_links() -> None:
    html = (
        '<link href="/static/css/bootstrap.min.css">'
        '<a href="/about">About</a>'
        '<a href="https://example.com">External</a>'
        '<img src="/assets/logo.png">'
    )
    root_out = _rewrite_urls(html, "")
    assert 'href="./static/css/bootstrap.min.css"' in root_out
    assert 'href="./about"' in root_out
    assert 'href="https://example.com"' in root_out
    assert 'src="./assets/logo.png"' in root_out

    nested_out = _rewrite_urls(html, "docs/guide/")
    assert 'href="../../static/css/bootstrap.min.css"' in nested_out
    assert 'href="../../about"' in nested_out
    assert 'src="../../assets/logo.png"' in nested_out


def test_export_static_exports_pages_and_assets(tmp_path: Path) -> None:
    assets_src = tmp_path / "app_assets"
    assets_src.mkdir()
    (assets_src / "site.css").write_text("body { color: #111; }", encoding="utf-8")

    app = FastHTML(htmx4=False)
    add_bootstrap(app, use_cdn=False)
    mount_assets(app, str(assets_src), url_path="/assets")

    @app.get("/")
    def home():
        return Div(H1("Home"), A("Docs", href="/docs"), Script(src="/static/js/faststrap-init.js"))

    @app.get("/docs")
    def docs():
        return Div(H1("Docs"), A("About", href="/about"))

    @app.get("/admin/secret")
    def secret():
        return Div("Secret")

    out_dir = tmp_path / "dist"
    result_dir, pages, asset_count = export_static(
        app,
        out_dir,
        exclude_paths=["/admin"],
        include_js=False,
    )

    assert result_dir == out_dir.resolve()
    assert pages == 2
    assert asset_count > 0
    assert (out_dir / "index.html").exists()
    assert (out_dir / "docs" / "index.html").exists()
    assert not (out_dir / "admin").exists()
    assert (out_dir / "static" / "css" / "bootstrap.min.css").exists()
    assert not (out_dir / "static" / "js" / "bootstrap.bundle.min.js").exists()

    docs_html = (out_dir / "docs" / "index.html").read_text(encoding="utf-8")
    assert 'href="../about"' in docs_html
    assert 'href="../static/css/bootstrap.min.css"' in docs_html


def test_export_static_raises_when_no_get_routes(tmp_path: Path) -> None:
    app = FastHTML(htmx4=False)

    @app.post("/submit")
    def submit():
        return Div("ok")

    with pytest.raises(RuntimeError, match="No GET routes"):
        export_static(app, tmp_path / "dist")


def test_collect_static_files_includes_package_assets() -> None:
    app = FastHTML(htmx4=False)
    files = _collect_static_files(app)
    assert "/static/css/bootstrap.min.css" in files
