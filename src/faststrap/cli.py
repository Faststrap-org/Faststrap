"""Faststrap CLI."""

from __future__ import annotations

import argparse
import ast
import importlib
import importlib.metadata
import os
import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_KNOWN_COMPONENT_PITFALLS: dict[tuple[str, str], str] = {
    ("Col", "cols"): "Col has no 'cols'; use span=/sm=/md=/lg=/xl= on Col or cols= on Row.",
    ("Col", "cols_sm"): "Col has no 'cols_sm'; use Col(sm=...) or Row(cols_sm=...).",
    ("Col", "cols_md"): "Col has no 'cols_md'; use Col(md=...) or Row(cols_md=...).",
    ("Col", "cols_lg"): "Col has no 'cols_lg'; use Col(lg=...) or Row(cols_lg=...).",
    ("Col", "cols_xl"): "Col has no 'cols_xl'; use Col(xl=...) or Row(cols_xl=...).",
    ("Col", "cols_xxl"): "Col has no 'cols_xxl'; use Col(xxl=...) or Row(cols_xxl=...).",
    ("Row", "g"): "Row has no 'g'; use cls='g-3' for gutters.",
    ("Row", "gx"): "Row has no 'gx'; use cls='gx-3'.",
    ("Row", "gy"): "Row has no 'gy'; use cls='gy-3'.",
    ("Stack", "vertical"): "Stack is always vertical; use Cluster for a horizontal row.",
    ("DataTable", "page_size"): "DataTable has no 'page_size'; use per_page= with pagination=True.",
    ("DataTable", "df"): "DataTable takes data as its first positional argument, not df=.",
    ("Center", "text"): "Center has no 'text'; use text_center=.",
    ("Toast", "duration"): "Toast uses delay= (ms) and autohide=, not duration=.",
    ("AutoRefresh", "interval_ms"): "AutoRefresh uses interval= (ms), not interval_ms=.",
    ("Feature", "desc"): "Feature uses description=, not desc=.",
    ("ChartJS", "chart_type"): "ChartJS uses type=, not chart_type=.",
    ("RingLoader", "text"): "RingLoader uses label=, not text=.",
    ("PulseLoader", "text"): "PulseLoader uses label=, not text=.",
    ("DotsLoader", "text"): "DotsLoader uses label=, not text=.",
    ("LiveValidationField", "endpoint"): "LiveValidationField uses validate_url=, not endpoint=.",
    (
        "ConfirmDialog",
        "trigger",
    ): "ConfirmDialog has no trigger=; open it via data_bs_toggle/data_bs_target.",
    ("Input", "type"): "Input uses input_type= rather than type=.",
}


@dataclass
class DoctorIssue:
    level: str
    code: str
    message: str


@dataclass
class ExportResult:
    output_dir: Path
    pages: int
    assets: int


def _iter_python_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*.py"):
        if ".venv" in path.parts or "site-packages" in path.parts:
            continue
        yield path


def check_import_source(root: Path) -> list[DoctorIssue]:
    issues: list[DoctorIssue] = []
    mod = importlib.import_module("faststrap")
    mod_path = Path(mod.__file__ or "").resolve()
    if "site-packages" in mod_path.parts and (root / "src" / "faststrap").exists():
        issues.append(
            DoctorIssue(
                level="warn",
                code="import-source",
                message=f"Imported faststrap from site-packages: {mod_path}",
            )
        )
    return issues


def check_static_mount_conflicts(root: Path) -> list[DoctorIssue]:
    issues: list[DoctorIssue] = []
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        if "mount_assets(" not in text:
            continue
        if 'url_path="/static"' in text and "allow_override=True" not in text:
            issues.append(
                DoctorIssue(
                    level="warn",
                    code="static-conflict",
                    message=f"Potential /static conflict in {file}",
                )
            )
    return issues


def check_toast_container(root: Path) -> list[DoctorIssue]:
    issues: list[DoctorIssue] = []
    has_toast_response = False
    has_container = False
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        if "toast_response(" in text:
            has_toast_response = True
        if "ToastContainer(" in text:
            has_container = True
    if has_toast_response and not has_container:
        issues.append(
            DoctorIssue(
                level="warn",
                code="missing-toast-container",
                message="Found toast_response usage but no ToastContainer found in project files.",
            )
        )
    return issues


def check_common_preset_misuse(root: Path) -> list[DoctorIssue]:
    issues: list[DoctorIssue] = []
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        if "ActiveSearch(" in text and "target=" not in text:
            issues.append(
                DoctorIssue(
                    level="warn",
                    code="preset-target",
                    message=f"ActiveSearch call may be missing target in {file}",
                )
            )
    return issues


def _is_serverless_env() -> bool:
    return bool(
        os.getenv("VERCEL") == "1"
        or os.getenv("AWS_LAMBDA_FUNCTION_NAME")
        or os.getenv("K_SERVICE")
    )


def _parse_min_fasthtml_version(root: Path) -> str | None:
    pyproject = root / "pyproject.toml"
    if not pyproject.exists():
        return None
    text = pyproject.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"python-fasthtml>=([0-9][0-9A-Za-z.\-]*)", text)
    return match.group(1) if match else None


def _version_key(version: str) -> tuple[int, ...]:
    parts = []
    for token in re.split(r"[.\-+]", version):
        if token.isdigit():
            parts.append(int(token))
        else:
            break
    return tuple(parts)


def check_fasthtml_version(root: Path) -> list[DoctorIssue]:
    issues: list[DoctorIssue] = []
    min_required = _parse_min_fasthtml_version(root)
    if not min_required:
        return issues

    try:
        installed = importlib.metadata.version("python-fasthtml")
    except importlib.metadata.PackageNotFoundError:
        issues.append(
            DoctorIssue(
                level="warn",
                code="fasthtml-missing",
                message="python-fasthtml is not installed in this environment.",
            )
        )
        return issues

    if _version_key(installed) < _version_key(min_required):
        issues.append(
            DoctorIssue(
                level="warn",
                code="fasthtml-version",
                message=(
                    f"python-fasthtml {installed} is below required minimum {min_required}. "
                    "Upgrade dependency to avoid runtime issues."
                ),
            )
        )
    return issues


def check_add_bootstrap_called(root: Path) -> list[DoctorIssue]:
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        if "add_bootstrap(" in text:
            return []
    return [
        DoctorIssue(
            level="warn",
            code="add-bootstrap-missing",
            message=(
                "No add_bootstrap(...) call found in project files. "
                "Bootstrap/Faststrap assets may not be injected."
            ),
        )
    ]


def check_serverless_cdn(root: Path) -> list[DoctorIssue]:
    if not _is_serverless_env():
        return []
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        if "add_bootstrap(" in text and "use_cdn=True" in text:
            return []
    return [
        DoctorIssue(
            level="warn",
            code="serverless-cdn",
            message=(
                "Serverless environment detected but no use_cdn=True found. "
                "Use add_bootstrap(app, use_cdn=True) on Vercel/Lambda/Cloud Run."
            ),
        )
    ]


def check_serve_in_serverless(root: Path) -> list[DoctorIssue]:
    if not _is_serverless_env():
        return []
    issues: list[DoctorIssue] = []
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        if "serve(" in text:
            issues.append(
                DoctorIssue(
                    level="warn",
                    code="serverless-serve",
                    message=(
                        f"serve() call found in {file}. Remove serve() in serverless "
                        "deployments and expose the ASGI app object directly."
                    ),
                )
            )
    return issues


def _collect_faststrap_imports(tree: ast.AST) -> tuple[dict[str, str], dict[str, str]]:
    """Map imported Faststrap callables and module aliases in an AST."""
    local_names: dict[str, str] = {}
    mod_aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("faststrap"):
            for alias in node.names:
                if alias.name != "*":
                    local_names[alias.asname or alias.name] = alias.name
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("faststrap"):
                    mod_aliases[alias.asname or alias.name.split(".")[0]] = alias.name
    return local_names, mod_aliases


def _resolve_call_name(
    func: ast.AST, local_names: dict[str, str], mod_aliases: dict[str, str]
) -> str | None:
    if isinstance(func, ast.Name):
        return local_names.get(func.id)
    if isinstance(func, ast.Attribute):
        base = func.value
        while isinstance(base, ast.Attribute):
            base = base.value
        if isinstance(base, ast.Name) and base.id in mod_aliases:
            return func.attr
    return None


def check_component_signatures(root: Path) -> list[DoctorIssue]:
    """Detect common silent-attribute mistakes and structural Faststrap pitfalls via AST."""
    issues: list[DoctorIssue] = []
    for file in _iter_python_files(root):
        text = file.read_text(encoding="utf-8", errors="ignore")
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue

        local_names, mod_aliases = _collect_faststrap_imports(tree)
        if not local_names and not mod_aliases:
            continue

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        sub_name = _resolve_call_name(sub.func, local_names, mod_aliases)
                        if sub_name == "add_bootstrap":
                            issues.append(
                                DoctorIssue(
                                    level="warn",
                                    code="add-bootstrap-in-function",
                                    message=(
                                        f"{file}:{sub.lineno}: call add_bootstrap() once at "
                                        "module startup, not inside a function or handler."
                                    ),
                                )
                            )

            if not isinstance(node, ast.Call):
                continue
            comp_name = _resolve_call_name(node.func, local_names, mod_aliases)
            if not comp_name:
                continue

            if (
                comp_name == "FormGroup"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                issues.append(
                    DoctorIssue(
                        level="warn",
                        code="formgroup-arg-order",
                        message=(
                            f"{file}:{node.lineno}: FormGroup()'s first argument is the "
                            "input control, not the label string (use label='...')."
                        ),
                    )
                )

            if comp_name == "add_bootstrap":
                for kw in node.keywords:
                    if (
                        kw.arg == "components"
                        and isinstance(kw.value, (ast.List, ast.Tuple))
                        and any(
                            isinstance(el, ast.Constant) and isinstance(el.value, str)
                            for el in kw.value.elts
                        )
                    ):
                        issues.append(
                            DoctorIssue(
                                level="warn",
                                code="add-bootstrap-components-str",
                                message=(
                                    f"{file}:{node.lineno}: add_bootstrap(components=...) "
                                    "expects component callables, not string paths."
                                ),
                            )
                        )

            for kw in node.keywords:
                if not kw.arg:
                    continue
                hint = _KNOWN_COMPONENT_PITFALLS.get((comp_name, kw.arg))
                if hint:
                    issues.append(
                        DoctorIssue(
                            level="warn",
                            code="component-kwarg-pitfall",
                            message=f"{file}:{node.lineno}: {comp_name}({kw.arg}=...): {hint}",
                        )
                    )
    return issues


def run_doctor(path: str = ".") -> int:
    root = Path(path).resolve()
    all_issues = [
        *check_fasthtml_version(root),
        *check_import_source(root),
        *check_add_bootstrap_called(root),
        *check_serverless_cdn(root),
        *check_serve_in_serverless(root),
        *check_static_mount_conflicts(root),
        *check_toast_container(root),
        *check_common_preset_misuse(root),
        *check_component_signatures(root),
    ]
    if not all_issues:
        print("faststrap doctor: OK")
        return 0

    print("faststrap doctor: issues found")
    for issue in all_issues:
        print(f"[{issue.level}] {issue.code}: {issue.message}")
    return 1


def _load_app(app_arg: str) -> Any:
    """Load a FastHTML app from a module string like 'main:app'."""
    if ":" not in app_arg:
        raise ValueError(
            "App must be specified as 'module:app_variable'. "
            "Example: 'main:app' or 'myproject.app:app'."
        )
    module_path, attr = app_arg.split(":", 1)
    try:
        module = importlib.import_module(module_path)
    except ImportError as exc:
        raise ImportError(f"Cannot import module '{module_path}': {exc}") from exc
    app = getattr(module, attr, None)
    if app is None:
        raise AttributeError(f"Module '{module_path}' has no attribute '{attr}'.")
    return app


def run_export(
    app_arg: str,
    output_dir: str,
    *,
    static_url: str = "/static",
    exclude_paths: list[str] | None = None,
    no_js: bool = False,
) -> int:
    """Export a FastHTML app as static files."""
    try:
        app = _load_app(app_arg)
    except (ImportError, AttributeError, ValueError) as exc:
        print(f"Error loading app: {exc}", file=sys.stderr)
        return 1

    try:
        from .static_export import export_static
    except ImportError:
        print(
            "Static export is not available in this Faststrap installation.",
            file=sys.stderr,
        )
        return 1

    try:
        export_dir, pages, assets_count = export_static(
            app,
            output_dir,
            static_url=static_url,
            exclude_paths=exclude_paths,
            include_js=not no_js,
        )
    except Exception as exc:
        print(f"Export failed: {exc}", file=sys.stderr)
        return 1

    print(f"Exported {pages} pages and {assets_count} assets to {export_dir}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="faststrap", description="Faststrap CLI")
    subparsers = parser.add_subparsers(dest="command")

    doctor = subparsers.add_parser("doctor", help="Run Faststrap diagnostics")
    doctor.add_argument("--path", default=os.getcwd(), help="Project path to scan")

    export = subparsers.add_parser("export", help="Export app as static files")
    export.add_argument("app", help="App to export (format: module:app_variable)")
    export.add_argument("output", help="Output directory")
    export.add_argument(
        "--static-url",
        default="/static",
        help="Static URL path (default: /static)",
    )
    export.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Path prefix to exclude (can be repeated)",
    )
    export.add_argument(
        "--no-js",
        action="store_true",
        help="Exclude JavaScript assets",
    )

    args = parser.parse_args()

    if args.command == "doctor":
        return run_doctor(path=args.path)

    if args.command == "export":
        return run_export(
            args.app,
            args.output,
            static_url=args.static_url,
            exclude_paths=args.exclude or None,
            no_js=args.no_js,
        )

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
