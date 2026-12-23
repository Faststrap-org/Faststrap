"""Tests for component discovery helpers."""

import pytest

from faststrap import (
    Button,
    find_components,
    get_component,
    get_components_by_pattern,
    list_component_metadata,
    list_components,
    register,
)


def test_find_components_searches_names_and_docs() -> None:
    matches = find_components("button")

    assert "Button" in matches


def test_get_components_by_pattern_returns_callables() -> None:
    components = get_components_by_pattern("button", category="forms")

    assert Button in components


def test_list_component_metadata_includes_names_and_categories() -> None:
    metadata = list_component_metadata(category="forms")

    assert any(record["name"] == "Button" and record["category"] == "forms" for record in metadata)
    button = next(record for record in metadata if record["name"] == "Button")
    assert button["stability"] == "unmarked"


def test_builtin_registry_components_are_exported_from_package_root() -> None:
    import importlib

    import faststrap

    exported_names = set(faststrap.__all__)
    for record in faststrap.list_component_metadata():
        if record["module"].startswith("faststrap."):
            assert record["name"] in exported_names
            assert getattr(faststrap, record["name"]) is record["func"]
            module_parts = record["module"].split(".")
            category_module = ".".join(
                module_parts[:3] if module_parts[1] == "components" else module_parts[:2]
            )
            category = importlib.import_module(category_module)
            assert record["name"] in category.__all__
            assert getattr(category, record["name"]) is record["func"]


def test_registry_exposes_distinct_runtime_and_optional_dependency_metadata() -> None:
    from faststrap import Markdown, Math, Mermaid, Modal, SplitPane

    markdown = next(item for item in list_component_metadata() if item["name"] == "Markdown")
    modal = next(item for item in list_component_metadata() if item["name"] == "Modal")
    assert markdown["func"] is Markdown
    assert markdown["optional_dependencies"] == ("markdown",)
    assert markdown["requires_bootstrap_js"] is False
    assert markdown["requires_faststrap_runtime"] is False
    assert modal["func"] is Modal
    assert modal["requires_bootstrap_js"] is True

    math = next(item for item in list_component_metadata() if item["name"] == "Math")
    mermaid = next(item for item in list_component_metadata() if item["name"] == "Mermaid")
    split_pane = next(item for item in list_component_metadata() if item["name"] == "SplitPane")
    assert math["func"] is Math
    assert math["requires_bootstrap_js"] is False
    assert math["requires_faststrap_runtime"] is True
    assert math["optional_dependencies"] == ("katex",)
    assert mermaid["func"] is Mermaid
    assert mermaid["requires_faststrap_runtime"] is True
    assert mermaid["optional_dependencies"] == ("mermaid-js",)
    assert split_pane["func"] is SplitPane
    assert split_pane["requires_faststrap_runtime"] is True

    runtime_names = {
        "CopyButton",
        "DateRangePicker",
        "InlineEditor",
        "ToggleGroup",
        "TextClamp",
        "Tag",
        "OfflineBanner",
        "SearchableSelect",
        "SplitPane",
        "OTPInputGroup",
        "SSETarget",
        "Math",
        "Mermaid",
        "InstallPrompt",
    }
    runtime_metadata = {
        item["name"]: item["requires_faststrap_runtime"] for item in list_component_metadata()
    }
    assert all(runtime_metadata[name] for name in runtime_names)


def test_list_components_and_get_component_remain_available() -> None:
    assert "Button" in list_components(category="forms")
    assert get_component("Button") is Button


def test_register_is_available_from_top_level_for_custom_component_docs() -> None:
    assert callable(register)


def test_register_duplicate_name_warns_and_replaces_existing_component() -> None:
    @register(name="_TestRegistryCollision")
    def first():
        return "first"

    with pytest.warns(RuntimeWarning, match="Replacing registered Faststrap component"):

        @register(name="_TestRegistryCollision")
        def second():
            return "second"

    assert get_component("_TestRegistryCollision") is second


def test_layouts_are_discovered_and_core_primitives_are_stable() -> None:
    from faststrap import (
        AuthLayout,
        Center,
        Cluster,
        CodeBlock,
        DashboardLayout,
        FormSection,
        JsonViewer,
        KeyValueList,
        LandingLayout,
        PageHeader,
        RecordDetail,
        Stack,
    )

    layout_names = set(list_components(category="layout"))
    assert {"AuthLayout", "DashboardLayout", "LandingLayout"}.issubset(layout_names)

    for comp in (
        AuthLayout,
        DashboardLayout,
        LandingLayout,
        Stack,
        Cluster,
        Center,
        PageHeader,
        KeyValueList,
        RecordDetail,
        CodeBlock,
        JsonViewer,
        FormSection,
    ):
        assert getattr(comp, "__faststrap_stability__", None) == "stable"
