"""Install Prompt component for PWA installation guidance."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from fasthtml.common import Button, Div, P, Small, Strong

from ...core.registry import register
from ...utils.icons import Icon
from ..feedback.toast import Toast, ToastContainer


@register(category="feedback", requires_js=True, requires_faststrap_runtime=True)
def InstallPrompt(
    title: str = "Install App",
    description: str = "Add this app to your home screen for the best experience.",
    ios_text: str = "Tap the Share button below and select 'Add to Home Screen'.",
    android_text: str = "Tap 'Install' to add to your home screen.",
    delay: int = 3000,
    **kwargs: Any,
) -> Div:
    """
    A smart component that prompts users to install the PWA.

    It uses client-side logic to:
    1. Check if app is not in standalone mode
    2. Detect platform (iOS vs Android/Desktop)
    3. Show appropriate instructions via a Toast
    """

    # Create the Toast content structure
    toast_id = f"pwa-install-toast-{uuid4().hex}"

    # We use a custom ToastContainer logic here because we want it fixed
    # But we can leverage the existing Toast component structure

    # The actual UI is hidden initially and triggered by the script
    toast_html = Toast(
        Div(
            P(description, cls="mb-2"),
            # iOS Instruction (hidden by default, shown by JS)
            Div(
                Small(Icon("share"), cls="me-1"),
                Small(ios_text),
                cls="d-none ios-instruction text-body-secondary",
            ),
            # Android/Generic Install Button (hidden by default)
            Button(
                android_text,
                cls="btn btn-sm btn-primary w-100 mt-2 d-none android-instruction",
            ),
        ),
        title=Div(Strong(title), cls="me-auto"),
        id=toast_id,
        autohide=False,  # We want it to stay until dismissed
        **kwargs,
    )

    # Wrapper with ID for targeting
    container = Div(
        ToastContainer(toast_html, position="bottom-center", cls="p-3 mb-5"),
        id="faststrap-pwa-prompt",
    )

    return Div(
        container,
        data_fs_install_prompt="true",
        data_fs_install_toast_id=toast_id,
        data_fs_install_delay=max(0, int(delay)),
    )
