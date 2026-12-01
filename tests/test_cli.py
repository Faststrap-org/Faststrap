"""Tests for Faststrap CLI doctor checks."""

import importlib.metadata
from pathlib import Path

from faststrap.cli import (
    check_add_bootstrap_called,
    check_common_preset_misuse,
    check_component_signatures,
    check_fasthtml_version,
    check_serve_in_serverless,
    check_serverless_cdn,
    check_toast_container,
    run_doctor,
    run_export,
)


def test_doctor_missing_toast_container(tmp_path: Path):
    app_file = tmp_path / "app.py"
    app_file.write_text(
        "from faststrap.presets import toast_response\n"
        "def x():\n"
        "    return toast_response(content='ok', message='done')\n",
        encoding="utf-8",
    )
    issues = check_toast_container(tmp_path)
    assert any(issue.code == "missing-toast-container" for issue in issues)


def test_doctor_preset_target_warning(tmp_path: Path):
    app_file = tmp_path / "app.py"
    app_file.write_text(
        "from faststrap.presets import ActiveSearch\nActiveSearch('/x')", encoding="utf-8"
    )
    issues = check_common_preset_misuse(tmp_path)
    assert any(issue.code == "preset-target" for issue in issues)


def test_doctor_fasthtml_version_warns_if_below_min(tmp_path: Path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["python-fasthtml>=0.6.0"]\n', encoding="utf-8"
    )
    monkeypatch.setattr(importlib.metadata, "version", lambda _: "0.5.0")
    issues = check_fasthtml_version(tmp_path)
    assert any(issue.code == "fasthtml-version" for issue in issues)


def test_doctor_fasthtml_version_warns_if_not_installed(tmp_path: Path, monkeypatch):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = ["python-fasthtml>=0.6.0"]\n', encoding="utf-8"
    )

    def _raise(_: str) -> str:
        raise importlib.metadata.PackageNotFoundError

    monkeypatch.setattr(importlib.metadata, "version", _raise)
    issues = check_fasthtml_version(tmp_path)
    assert any(issue.code == "fasthtml-missing" for issue in issues)


def test_doctor_add_bootstrap_detected(tmp_path: Path):
    (tmp_path / "main.py").write_text(
        "from faststrap import add_bootstrap\nadd_bootstrap(app)\n", encoding="utf-8"
    )
    issues = check_add_bootstrap_called(tmp_path)
    assert issues == []


def test_doctor_add_bootstrap_missing_warns(tmp_path: Path):
    (tmp_path / "main.py").write_text("print('hello')\n", encoding="utf-8")
    issues = check_add_bootstrap_called(tmp_path)
    assert any(issue.code == "add-bootstrap-missing" for issue in issues)


def test_doctor_serverless_cdn_warns_when_missing(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    (tmp_path / "main.py").write_text(
        "from faststrap import add_bootstrap\nadd_bootstrap(app)\n", encoding="utf-8"
    )
    issues = check_serverless_cdn(tmp_path)
    assert any(issue.code == "serverless-cdn" for issue in issues)


def test_doctor_serverless_cdn_passes_when_configured(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("K_SERVICE", "svc")
    (tmp_path / "main.py").write_text(
        "from faststrap import add_bootstrap\nadd_bootstrap(app, use_cdn=True)\n",
        encoding="utf-8",
    )
    issues = check_serverless_cdn(tmp_path)
    assert issues == []


def test_doctor_serve_in_serverless_warns(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("AWS_LAMBDA_FUNCTION_NAME", "fn")
    (tmp_path / "main.py").write_text(
        "from fasthtml.common import serve\nserve()\n", encoding="utf-8"
    )
    issues = check_serve_in_serverless(tmp_path)
    assert any(issue.code == "serverless-serve" for issue in issues)


def test_doctor_serve_in_non_serverless_no_warning(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.delenv("K_SERVICE", raising=False)
    monkeypatch.delenv("AWS_LAMBDA_FUNCTION_NAME", raising=False)
    (tmp_path / "main.py").write_text(
        "from fasthtml.common import serve\nserve()\n", encoding="utf-8"
    )
    issues = check_serve_in_serverless(tmp_path)
    assert issues == []


def test_doctor_component_signature_pitfalls(tmp_path: Path):
    (tmp_path / "app.py").write_text(
        "from faststrap import Col, Row, Stack, FormGroup, Input, add_bootstrap\n"
        "def make_app(app):\n"
        "    add_bootstrap(app, components=['/static/custom.css'])\n"
        "layout = Row(Col('a', cols=12), g=3)\n"
        "stack = Stack('a', vertical=False)\n"
        "fg = FormGroup('Email', Input('email'))\n",
        encoding="utf-8",
    )
    issues = check_component_signatures(tmp_path)
    codes = {issue.code for issue in issues}
    assert "component-kwarg-pitfall" in codes
    assert "formgroup-arg-order" in codes
    assert "add-bootstrap-in-function" in codes
    assert "add-bootstrap-components-str" in codes
    assert len(issues) == 6


def test_doctor_component_signatures_clean_code(tmp_path: Path):
    (tmp_path / "app.py").write_text(
        "from faststrap import Col, Row, Cluster, FormGroup, Input, add_bootstrap\n"
        "add_bootstrap(app, mode='auto')\n"
        "layout = Row(Col('a', span=12, md=6), cols=1, cols_md=2, cls='g-3')\n"
        "fg = FormGroup(Input('email', input_type='email'), label='Email')\n",
        encoding="utf-8",
    )
    assert check_component_signatures(tmp_path) == []
    assert run_doctor(str(tmp_path)) == 0


def test_cli_run_export_errors_gracefully(tmp_path: Path):
    assert run_export("invalid_spec", str(tmp_path / "out")) == 1
    assert run_export("nonexistent_mod_xyz:app", str(tmp_path / "out")) == 1
