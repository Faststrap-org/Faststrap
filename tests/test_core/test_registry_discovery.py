"""Tests for component discovery helpers."""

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


def test_list_components_and_get_component_remain_available() -> None:
    assert "Button" in list_components(category="forms")
    assert get_component("Button") is Button


def test_register_is_available_from_top_level_for_custom_component_docs() -> None:
    assert callable(register)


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
