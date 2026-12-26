"""HTMX Server Response Helpers.

Utilities for setting HTMX response headers and creating common response patterns.
These helpers eliminate boilerplate for HTMX server-side interactions.
"""

from __future__ import annotations

import json
import re
from typing import Any

from fasthtml.common import Div
from starlette.responses import Response

from ..components.feedback.modern_toast import ModernToast
from ..components.feedback.toast import Toast
from ..core._stability import beta

_HTMX_EVENT_NAME_RE = re.compile(r"^[a-zA-Z0-9_:.-]+$")


def _validate_hx_event_name(event: str) -> str:
    if not _HTMX_EVENT_NAME_RE.fullmatch(event):
        raise ValueError(f"Invalid HTMX event name: {event!r}")
    return event


def hx_redirect(url: str, status_code: int = 204) -> Response:
    """Return a response that triggers a client-side redirect via HTMX.

    Args:
        url: URL to redirect to
        status_code: HTTP status code (default: 204)

    Returns:
        Response with HX-Redirect header

    Examples:
        After successful form submission:
        >>> @app.post("/login")
        >>> def login(req):
        >>>     # ... authenticate user ...
        >>>     return hx_redirect("/dashboard")

        Custom 2xx status:
        >>> return hx_redirect("/success", status_code=200)

    Note:
        This triggers a full page redirect on the client side.
        HTMX processes `HX-Redirect` on 2xx responses; 3xx browser redirects
        bypass HTMX header handling.
        For partial page updates, use regular HTMX responses.
    """
    return Response(
        content="",
        status_code=status_code,
        headers={"HX-Redirect": url},
    )


def hx_refresh(status_code: int = 200) -> Response:
    """Return a response that triggers a full page refresh via HTMX.

    Args:
        status_code: HTTP status code (default: 200)

    Returns:
        Response with HX-Refresh header

    Examples:
        After data mutation that affects multiple parts of the page:
        >>> @app.post("/update-settings")
        >>> def update_settings(req):
        >>>     # ... update settings ...
        >>>     return hx_refresh()

    Note:
        Use sparingly. Prefer targeted updates with hx-target when possible.
    """
    return Response(
        content="",
        status_code=status_code,
        headers={"HX-Refresh": "true"},
    )


def hx_trigger(
    event: str | dict[str, Any],
    detail: Any | None = None,
    status_code: int = 200,
    content: str = "",
) -> Response:
    """Return a response that triggers a client-side event via HTMX.

    Args:
        event: Event name or dict of events with details
        detail: Event detail data (only used if event is a string)
        status_code: HTTP status code (default: 200)
        content: Optional response content

    Returns:
        Response with HX-Trigger header

    Examples:
        Simple event:
        >>> return hx_trigger("itemUpdated")

        Event with detail:
        >>> return hx_trigger("itemUpdated", detail={"id": 123})

        Multiple events:
        >>> return hx_trigger({
        ...     "itemUpdated": {"id": 123},
        ...     "showNotification": {"message": "Saved!"}
        ... })

    Note:
        Client-side JavaScript can listen for these events:
        ```javascript
        document.body.addEventListener("itemUpdated", function(evt){
            console.log(evt.detail);
        });
        ```
    """
    if isinstance(event, str):
        event = _validate_hx_event_name(event)
        if detail is not None:
            trigger_value = json.dumps({event: detail})
        else:
            trigger_value = event
    else:
        for event_name in event:
            _validate_hx_event_name(event_name)
        trigger_value = json.dumps(event)

    return Response(
        content=content,
        status_code=status_code,
        headers={"HX-Trigger": trigger_value},
    )


def hx_reswap(strategy: str, status_code: int = 200, content: str = "") -> Response:
    """Return a response that changes the swap strategy via HTMX.

    Args:
        strategy: Swap strategy (innerHTML, outerHTML, beforebegin, afterbegin, etc.)
        status_code: HTTP status code (default: 200)
        content: Response content

    Returns:
        Response with HX-Reswap header

    Examples:
        Change swap strategy dynamically:
        >>> @app.get("/widget")
        >>> def widget(req):
        >>>     if req.query_params.get("replace"):
        >>>         return hx_reswap("outerHTML", content="<div>New widget</div>")
        >>>     return hx_reswap("innerHTML", content="Widget content")

    Note:
        Valid strategies: innerHTML, outerHTML, beforebegin, afterbegin,
        beforeend, afterend, delete, none
    """
    return Response(
        content=content,
        status_code=status_code,
        headers={"HX-Reswap": strategy},
    )


def hx_retarget(selector: str, status_code: int = 200, content: str = "") -> Response:
    """Return a response that changes the target element via HTMX.

    Args:
        selector: CSS selector for new target
        status_code: HTTP status code (default: 200)
        content: Response content

    Returns:
        Response with HX-Retarget header

    Examples:
        Dynamically change target based on condition:
        >>> @app.post("/save")
        >>> def save(req):
        >>>     if error:
        >>>         return hx_retarget("#error-panel", content=Alert("Error!"))
        >>>     return hx_retarget("#success-panel", content=Alert("Saved!"))

    Note:
        This overrides the hx-target attribute specified in the request.
    """
    return Response(
        content=content,
        status_code=status_code,
        headers={"HX-Retarget": selector},
    )


def toast_response(
    content: Any,
    message: str,
    variant: str = "success",
    toast_id: str = "toast-container",
    modern: bool = False,
    **toast_kwargs: Any,
) -> Any:
    """Return content with an out-of-band toast notification.

    This is a killer feature: return your normal HTMX response PLUS a toast
    notification that appears in a separate part of the page.

    Args:
        content: Main response content (HTML)
        message: Toast message text
        variant: Toast variant (success, danger, warning, info)
        toast_id: ID of the toast container element
        **toast_kwargs: Additional Toast component kwargs

    Returns:
        Tuple of (content, toast with hx-swap-oob)

    Examples:
        Success notification after save:
        >>> @app.post("/save")
        >>> def save(req):
        >>>     # ... save logic ...
        >>>     return toast_response(
        >>>         content=Card("Record updated!"),
        >>>         message="Changes saved successfully",
        >>>         variant="success"
        >>>     )

        Error notification:
        >>> return toast_response(
        >>>     content=Form(...),  # Re-render form
        >>>     message="Validation failed",
        >>>     variant="danger"
        >>> )

    Note:
        Your page must have a toast container element:
        ```python
        ToastContainer(id="toast-container")
        ```

        The toast will be swapped into this container using HTMX's
        out-of-band swap feature (hx-swap-oob).
    """

    # Create toast wrapped in an OOB container so HTMX afterbegin inserts the full toast element
    if modern:
        title = toast_kwargs.pop("title", variant.title())
        toast = ModernToast(
            title,
            message,
            intent=toast_kwargs.pop("intent", "error" if variant == "danger" else variant),
            **toast_kwargs,
        )
    else:
        toast = Toast(
            message,
            variant=variant,  # type: ignore
            **toast_kwargs,
        )
    oob_toast = Div(toast, hx_swap_oob=f"afterbegin:#{toast_id}")

    # Return both content and OOB toast
    # HTMX will swap content into target AND toast into container
    if isinstance(content, (list, tuple)):
        return (*content, oob_toast)
    return (content, oob_toast)


@beta
def multi_response(
    content: Any = "",
    *oob_items: Any,
    toast: Any | str | None = None,
    toast_variant: str = "success",
    toast_id: str = "toast-container",
    **toast_kwargs: Any,
) -> tuple[Any, ...]:
    """Return primary content alongside multiple out-of-band (OOB) swapped elements.

    Enables updating multiple distinct regions of the page from a single HTMX handler
    without requiring separate network round-trips.

    Args:
        content: Main response content (swapped into the caller's hx-target).
        *oob_items: Additional elements that include `hx_swap_oob` attribute.
        toast: Optional toast notification (string message or Toast instance).
        toast_variant: Toast variant if message string is provided (success, danger, etc.).
        toast_id: Target container ID for the toast (default: "toast-container").
        **toast_kwargs: Additional kwargs passed to Toast when `toast` is a string.

    Returns:
        Tuple of (content, *oob_items, [toast]) suitable for FastHTML rendering.

    Examples:
        Update a counter and a table row while showing a confirmation toast:
        >>> @app.post("/items/add")
        >>> def add_item(req):
        >>>     return multi_response(
        >>>         Tr(Td("New Item"), Td("$20")),
        >>>         Span("5", id="cart-counter", hx_swap_oob="true"),
        >>>         toast="Item added to cart!",
        >>>         toast_variant="success"
        >>>     )
    """
    items: list[Any] = []
    if isinstance(content, (list, tuple)):
        items.extend(content)
    elif content != "" and content is not None:
        items.append(content)

    for item in oob_items:
        if item is not None:
            items.append(item)

    if toast is not None:
        if isinstance(toast, str):
            t = Toast(
                toast,
                variant=toast_variant,  # type: ignore
                **toast_kwargs,
            )
            items.append(Div(t, hx_swap_oob=f"afterbegin:#{toast_id}"))
        else:
            items.append(toast)

    return tuple(items)
