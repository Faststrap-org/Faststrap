"""Bootstrap Carousel component for image/content sliders."""

import hashlib
import json
from typing import Any

from fasthtml.common import Button, Div, Span

from ...core.base import merge_classes
from ...core.registry import register
from ...core.theme import UNSET, resolve_defaults
from ...utils.attrs import convert_attrs

_CAROUSEL_ID_COUNTS: dict[str, int] = {}


def _unique_carousel_id(base_id: str) -> str:
    count = _CAROUSEL_ID_COUNTS.get(base_id, 0) + 1
    _CAROUSEL_ID_COUNTS[base_id] = count
    if count == 1:
        return base_id
    return f"{base_id}-{count}"


def _stable_carousel_id(
    items: tuple[Any, ...],
    *,
    controls: bool,
    indicators: bool,
    interval: int | bool,
    fade: bool,
    dark: bool,
) -> str:
    signature = [{"type": item.__class__.__name__} for item in items]
    digest = hashlib.sha1(
        json.dumps(
            {
                "items": signature,
                "controls": controls,
                "indicators": indicators,
                "interval": interval,
                "fade": fade,
                "dark": dark,
            },
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()[:8]
    return f"carousel-{digest}-auto"


@register(category="display", requires_js=True)
def Carousel(
    *items: Any,
    carousel_id: str | None = None,
    controls: bool | None = UNSET,
    indicators: bool | None = UNSET,
    interval: int | None = UNSET,
    keyboard: bool | None = UNSET,
    pause: bool | str | None = UNSET,
    ride: bool | str | None = UNSET,
    wrap: bool | None = UNSET,
    fade: bool | None = UNSET,
    dark: bool | None = UNSET,
    **kwargs: Any,
) -> Div:
    """Bootstrap Carousel for image/content sliders.

    Args:
        *items: CarouselItem components
        carousel_id: Unique ID for carousel (auto-generated if not provided)
        controls: Show previous/next controls
        indicators: Show slide indicators
        interval: Auto-play interval in milliseconds (5000 = 5s, False = no auto-play)
        keyboard: Enable keyboard navigation
        pause: Pause on hover ("hover" or False)
        ride: Auto-start carousel ("carousel" or False)
        wrap: Enable continuous loop
        fade: Use fade transition instead of slide
        dark: Use dark variant for controls/indicators
        **kwargs: Additional HTML attributes

    Returns:
        FastHTML Div element with carousel structure

    Examples:
        Basic carousel:
        >>> Carousel(
        ...     CarouselItem(Img(src="1.jpg"), caption="First slide"),
        ...     CarouselItem(Img(src="2.jpg"), caption="Second slide"),
        ...     controls=True,
        ...     indicators=True
        ... )

        Auto-playing carousel:
        >>> Carousel(
        ...     CarouselItem(Img(src="1.jpg")),
        ...     CarouselItem(Img(src="2.jpg")),
        ...     interval=3000,  # 3 seconds
        ...     ride="carousel"
        ... )

    See Also:
        Bootstrap docs: https://getbootstrap.com/docs/5.3/components/carousel/
    """
    # Resolve defaults
    cfg = resolve_defaults(
        "Carousel",
        controls=controls,
        indicators=indicators,
        interval=interval,
        keyboard=keyboard,
        pause=pause,
        ride=ride,
        wrap=wrap,
        fade=fade,
        dark=dark,
    )

    c_controls = cfg.get("controls", False)
    c_indicators = cfg.get("indicators", False)
    c_interval = cfg.get("interval", 5000)
    c_keyboard = cfg.get("keyboard", True)
    c_pause = cfg.get("pause", "hover")
    c_ride = cfg.get("ride", False)
    c_wrap = cfg.get("wrap", True)
    c_fade = cfg.get("fade", False)
    c_dark = cfg.get("dark", False)

    # Generate ID if not provided
    if carousel_id is None:
        base_id = _stable_carousel_id(
            items,
            controls=c_controls,
            indicators=c_indicators,
            interval=c_interval,
            fade=c_fade,
            dark=c_dark,
        )
        carousel_id = _unique_carousel_id(base_id)

    # Build classes
    classes = ["carousel", "slide"]

    if c_fade:
        classes.append("carousel-fade")

    if c_dark:
        classes.append("carousel-dark")

    # Merge with user classes
    user_cls = kwargs.pop("cls", "")
    all_classes = merge_classes(" ".join(classes), user_cls)

    # Build data attributes for Bootstrap carousel
    data_attrs: dict[str, Any] = {
        "data_bs_ride": c_ride if c_ride else None,
    }

    if c_interval is not False:
        data_attrs["data_bs_interval"] = str(c_interval)
    else:
        data_attrs["data_bs_interval"] = "false"

    if not c_keyboard:
        data_attrs["data_bs_keyboard"] = "false"

    if c_pause is False:
        data_attrs["data_bs_pause"] = "false"
    elif c_pause:
        data_attrs["data_bs_pause"] = c_pause

    if not c_wrap:
        data_attrs["data_bs_wrap"] = "false"

    # Filter None values
    data_attrs = {k: v for k, v in data_attrs.items() if v is not None}

    # Align indicators with an explicitly active slide and make the first
    # generated CarouselItem active when the caller supplied none. Clone
    # elements before changing attributes to avoid mutating caller trees.
    carousel_items = list(items)

    def item_classes(item: Any) -> set[str]:
        attrs = getattr(item, "attrs", {}) or {}
        return set(str(attrs.get("class", attrs.get("cls", ""))).split())

    active_indexes = [
        index
        for index, item in enumerate(carousel_items)
        if getattr(item, "tag", getattr(item, "name", None)) == "div"
        and "active" in item_classes(item)
        and "carousel-item" in item_classes(item)
    ]
    if not active_indexes and carousel_items:
        first = carousel_items[0]
        if getattr(
            first, "tag", getattr(first, "name", None)
        ) == "div" and "carousel-item" in item_classes(first):
            cloned_attrs = {
                key: value for key, value in dict(first.attrs).items() if key != "class"
            }
            cloned_attrs["cls"] = merge_classes(" ".join(item_classes(first)), "active")
            carousel_items[0] = Div(*first.children, **cloned_attrs)
            active_indexes = [0]
    active_index = active_indexes[0] if active_indexes else 0

    # Build carousel parts
    carousel_parts = []

    # Indicators
    if c_indicators:
        indicators_list = [
            Button(
                type="button",
                data_bs_target=f"#{carousel_id}",
                data_bs_slide_to=str(i),
                cls="active" if i == active_index else "",
                aria_current="true" if i == active_index else None,
                aria_label=f"Slide {i + 1}",
            )
            for i in range(len(carousel_items))
        ]
        carousel_parts.append(Div(*indicators_list, cls="carousel-indicators"))

    # Inner (slides)
    carousel_parts.append(Div(*carousel_items, cls="carousel-inner"))

    # Controls
    if c_controls:
        # Previous button
        carousel_parts.append(
            Button(
                Span(cls="carousel-control-prev-icon", aria_hidden="true"),
                Span("Previous", cls="visually-hidden"),
                cls="carousel-control-prev",
                type="button",
                data_bs_target=f"#{carousel_id}",
                data_bs_slide="prev",
            )
        )

        # Next button
        carousel_parts.append(
            Button(
                Span(cls="carousel-control-next-icon", aria_hidden="true"),
                Span("Next", cls="visually-hidden"),
                cls="carousel-control-next",
                type="button",
                data_bs_target=f"#{carousel_id}",
                data_bs_slide="next",
            )
        )

    # Build final attributes
    attrs: dict[str, Any] = {
        "id": carousel_id,
        "cls": all_classes,
    }
    attrs.update(data_attrs)
    attrs.update(convert_attrs(kwargs))

    return Div(*carousel_parts, **attrs)


@register(category="display", requires_js=True)
def CarouselItem(
    *content: Any,
    caption: str | None = None,
    caption_title: str | None = None,
    active: bool = False,
    interval: int | None = None,
    **kwargs: Any,
) -> Div:
    """Individual carousel slide item.

    Args:
        *content: Slide content (typically an Img element)
        caption: Caption text below image
        caption_title: Caption title (shown above caption text)
        active: Mark as active slide (first slide should be active)
        interval: Override carousel interval for this slide
        **kwargs: Additional HTML attributes

    Returns:
        FastHTML Div element with carousel-item structure

    Examples:
        Image with caption:
        >>> CarouselItem(
        ...     Img(src="slide1.jpg", cls="d-block w-100"),
        ...     caption_title="First Slide",
        ...     caption="This is the first slide",
        ...     active=True
        ... )

        Custom interval:
        >>> CarouselItem(
        ...     Img(src="slide2.jpg", cls="d-block w-100"),
        ...     interval=10000  # Show for 10 seconds
        ... )

    See Also:
        Bootstrap docs: https://getbootstrap.com/docs/5.3/components/carousel/
    """
    # Build classes
    classes = ["carousel-item"]

    if active:
        classes.append("active")

    # Merge with user classes
    user_cls = kwargs.pop("cls", "")
    all_classes = merge_classes(" ".join(classes), user_cls)

    # Build item parts
    item_parts = list(content)

    # Add caption if provided
    if caption or caption_title:
        caption_parts = []
        if caption_title:
            caption_parts.append(Div(caption_title, cls="h5"))
        if caption:
            caption_parts.append(Div(caption, cls="p"))

        item_parts.append(Div(*caption_parts, cls="carousel-caption d-none d-md-block"))

    # Build attributes
    attrs: dict[str, Any] = {"cls": all_classes}

    if interval is not None:
        attrs["data_bs_interval"] = str(interval)

    attrs.update(convert_attrs(kwargs))

    return Div(*item_parts, **attrs)
