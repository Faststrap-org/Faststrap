"""Tests for Toast components."""

import pytest
from fasthtml.common import to_xml

from faststrap.components.feedback import SimpleToast, Toast, ToastContainer


def test_toast_basic():
    """Toast renders with basic content."""
    toast = Toast("Test message")
    html = to_xml(toast)

    assert "Test message" in html
    assert "toast" in html
    assert "toast-body" in html
    assert 'role="status"' in html


def test_toast_with_title():
    """Toast can have a title header."""
    toast = Toast("Message", title="Notification")
    html = to_xml(toast)

    assert "Notification" in html
    assert "Message" in html
    assert "toast-header" in html
    assert "btn-close" in html


def test_toast_variants():
    """Toast supports color variants."""
    variants = ["primary", "success", "danger", "warning", "info"]

    for variant in variants:
        toast = Toast("Test", variant=variant)
        html = to_xml(toast)
        assert f"text-bg-{variant}" in html


def test_toast_autohide_default():
    """Toast autohides by default."""
    toast = Toast("Message")
    html = to_xml(toast)

    assert 'data-bs-autohide="true"' in html
    assert 'data-bs-delay="5000"' in html


def test_toast_no_autohide():
    """Toast can disable autohide."""
    toast = Toast("Persistent", autohide=False)
    html = to_xml(toast)

    assert 'data-bs-autohide="false"' in html


def test_toast_custom_delay():
    """Toast accepts custom delay."""
    toast = Toast("Quick", delay=2000)
    html = to_xml(toast)

    assert 'data-bs-delay="2000"' in html


def test_toast_animation():
    """Toast has animation enabled by default."""
    toast = Toast("Animated")
    html = to_xml(toast)

    assert 'data-bs-animation="true"' in html


def test_toast_aria_attributes():
    """Toast differentiates polite status updates from assertive alerts."""
    polite_html = to_xml(Toast("Accessible"))
    assert 'role="status"' in polite_html
    assert 'aria-live="polite"' in polite_html
    assert 'aria-atomic="true"' in polite_html

    danger_html = to_xml(Toast("Failed", variant="danger"))
    assert 'role="alert"' in danger_html
    assert 'aria-live="assertive"' in danger_html


def test_toast_dismissible_without_title():
    """Toast without title still renders a close button unless dismissible=False."""
    html = to_xml(Toast("Saved!", variant="success"))
    assert "btn-close" in html
    assert "btn-close-white" in html

    no_close = to_xml(Toast("Saved!", dismissible=False))
    assert "btn-close" not in no_close


def test_simple_toast_preserves_style_and_reduced_motion_class():
    """SimpleToast keeps z-index and animation when user passes custom style."""
    html = to_xml(SimpleToast("Saved", duration=3000, style="color: red;"))
    assert "faststrap-simple-toast" in html
    assert "z-index: 9999" in html
    assert "toastFadeOut" in html
    assert "color: red" in html


def test_toast_custom_classes():
    """Toast merges custom classes."""
    toast = Toast("Custom", cls="mb-3 shadow-lg")
    html = to_xml(toast)

    assert "toast" in html
    assert "mb-3" in html
    assert "shadow-lg" in html


def test_toast_container_basic():
    """ToastContainer renders correctly."""
    container = ToastContainer(Toast("Toast 1"), Toast("Toast 2"))
    html = to_xml(container)

    assert "toast-container" in html
    assert "position-fixed" in html
    assert "Toast 1" in html
    assert "Toast 2" in html
    assert 'id="toast-container"' in html


def test_toast_container_positions():
    """ToastContainer supports all positions."""
    positions = [
        "top-start",
        "top-center",
        "top-end",
        "middle-start",
        "middle-center",
        "middle-end",
        "bottom-start",
        "bottom-center",
        "bottom-end",
    ]

    for position in positions:
        container = ToastContainer(Toast("Test"), position=position)
        html = to_xml(container)
        assert "toast-container" in html
        # Should have position classes like "top-0", "start-0", etc.
        assert (
            "top-0" in html
            or "bottom-0" in html
            or "start-0" in html
            or "end-0" in html
            or "start-50" in html
        )


def test_toast_data_attributes():
    """Toast handles data attributes correctly."""
    toast = Toast("Data", data_id="123", data_type="notification")
    html = to_xml(toast)

    assert 'data-id="123"' in html
    assert 'data-type="notification"' in html


def test_simple_toast_basic():
    """SimpleToast renders basic alert-style toast."""
    toast = SimpleToast("Saved successfully")
    html = to_xml(toast)

    assert "Saved successfully" in html
    assert "alert" in html
    assert 'role="alert"' in html


def test_simple_toast_with_title():
    """SimpleToast supports title."""
    toast = SimpleToast("Body", title="Notice")
    html = to_xml(toast)

    assert "Notice" in html
    assert "Body" in html


def test_simple_toast_position():
    """SimpleToast supports fixed positioning."""
    toast = SimpleToast("Body", position="bottom-center")
    html = to_xml(toast)

    assert "position-fixed" in html
    assert "bottom-0" in html
    assert "start-50" in html


def test_simple_toast_custom_duration():
    """SimpleToast supports custom auto-hide animation duration."""
    toast = SimpleToast("Body", duration=3000)
    html = to_xml(toast)

    assert "toastFadeOut 0.5s ease-in-out 3.0s forwards" in html


def test_simple_toast_bootstrap_position_alias():
    """SimpleToast accepts Bootstrap-style position aliases."""
    toast = SimpleToast("Body", position="top-end")
    html = to_xml(toast)

    assert "top-0" in html
    assert "end-0" in html


def test_toast_container_rejects_conflicting_id():
    """ToastContainer should reject conflicting id and container_id values."""
    with pytest.raises(ValueError):
        ToastContainer(Toast("A"), container_id="x", id="y")


def test_toast_close_button_visible_on_dark_variants():
    """Dark text-bg fills get the white close glyph."""
    dark = to_xml(Toast("Message", title="Header", variant="dark"))
    assert "btn-close-white" in dark

    light = to_xml(Toast("Message", title="Header"))
    assert "btn-close-white" not in light


def test_toast_container_auto_ids_are_unique():
    """Two container_id=None containers get distinct ids."""
    import re

    first = to_xml(ToastContainer(container_id=None))
    second = to_xml(ToastContainer(container_id=None))
    id_a = re.search(r'id="(toast-container-[0-9a-f]+)"', first).group(1)
    id_b = re.search(r'id="(toast-container-[0-9a-f]+)"', second).group(1)
    assert id_a != id_b


def test_simple_toast_legacy_seconds_duration_warns_and_converts():
    """duration <= 50 is treated as seconds for backward compatibility."""
    with pytest.warns(DeprecationWarning, match="seconds"):
        html = to_xml(SimpleToast("Body", duration=2))
    assert "toastFadeOut 0.5s ease-in-out 2.0s forwards" in html


def test_toast_response_standard_and_modern():
    """toast_response supports both Bootstrap Toast and opt-in ModernToast OOB swaps."""
    from fasthtml.common import Div

    from faststrap.presets import toast_response

    content, standard_toast = toast_response(Div("Updated"), "Saved!", variant="success")
    std_html = to_xml(standard_toast)
    assert 'hx-swap-oob="afterbegin:#toast-container"' in std_html
    assert "text-bg-success" in std_html
    assert "Saved!" in std_html
    assert not std_html.lstrip().startswith('<div role="status"')

    content2, modern_toast = toast_response(
        Div("Updated"),
        "Saved!",
        variant="danger",
        modern=True,
        title="Error",
        dedupe_key="save-err",
    )
    mod_html = to_xml(modern_toast)
    assert 'hx-swap-oob="afterbegin:#toast-container"' in mod_html
    assert "faststrap-modern-toast" in mod_html
    assert 'data-fs-intent="error"' in mod_html
    assert 'data-fs-dedupe-key="save-err"' in mod_html
