"""Optional GSAP motion integration.

The integration is CDN-first and opt-in. Core Faststrap keeps using `Fx` for
zero-JS effects; this module is for projects that explicitly want richer motion.
"""

from __future__ import annotations

import json
import math
import warnings
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

from fasthtml.common import Div, Script
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles

from ..core._stability import experimental
from ..core.assets import resolve_static_url
from ..core.base import merge_classes
from ..utils.attrs import convert_attrs
from ..utils.static_management import get_static_path

GSAP_VERSION = "3.15.1"
GSAP_CDN_URL = f"https://cdn.jsdelivr.net/npm/gsap@{GSAP_VERSION}/dist/gsap.min.js"
FASTSTRAP_GSAP_JS_FILE = "js/faststrap-gsap.js"

GsapMethod = Literal["from", "to", "fromTo", "set"]
GsapMobileMode = Literal["full", "simple", "off"]
GsapTrigger = Literal["load", "hover", "click", "focus", "in-view"]
GsapControlAction = Literal[
    "play", "pause", "resume", "reverse", "restart", "seek", "progress", "timeScale"
]
VALID_GSAP_METHODS = {"from", "to", "fromTo", "set"}
VALID_MOBILE_MODES = {"full", "simple", "off"}
VALID_TRIGGERS = {"load", "hover", "click", "focus", "in-view"}
VALID_CONTROL_ACTIONS = {
    "play",
    "pause",
    "resume",
    "reverse",
    "restart",
    "seek",
    "progress",
    "timeScale",
}

# Canonical plugin registry (GSAP 3.15.1 dist filenames)
GSAP_PLUGINS: dict[str, str] = {
    "ScrollTrigger": "ScrollTrigger.min.js",
    "ScrollToPlugin": "ScrollToPlugin.min.js",
    "SplitText": "SplitText.min.js",
    "ScrambleTextPlugin": "ScrambleTextPlugin.min.js",
    "TextPlugin": "TextPlugin.min.js",
    "DrawSVGPlugin": "DrawSVGPlugin.min.js",
    "MorphSVGPlugin": "MorphSVGPlugin.min.js",
    "MotionPathPlugin": "MotionPathPlugin.min.js",
    "CustomEase": "CustomEase.min.js",
    "CustomBounce": "CustomBounce.min.js",
    "CustomWiggle": "CustomWiggle.min.js",
    "EasePack": "EasePack.min.js",
    "Flip": "Flip.min.js",
    "Draggable": "Draggable.min.js",
    "InertiaPlugin": "InertiaPlugin.min.js",
    "Observer": "Observer.min.js",
    "ScrollSmoother": "ScrollSmoother.min.js",
    "Physics2DPlugin": "Physics2DPlugin.min.js",
    "PhysicsPropsPlugin": "PhysicsPropsPlugin.min.js",
    "GSDevTools": "GSDevTools.min.js",
    "MotionPathHelper": "MotionPathHelper.min.js",
}

_EXCLUDED_PLUGINS: dict[str, str] = {
    "CSSRulePlugin": "CSSRulePlugin is excluded; use CSS variables and normal properties instead.",
    "EaselPlugin": "EaselPlugin is excluded from Faststrap Motion.",
    "PixiPlugin": "PixiPlugin is deferred to a future Pixi integration stage.",
}

GsapPreset = Literal[
    "fade",
    "fade-up",
    "fade-down",
    "slide-left",
    "slide-right",
    "scale",
    "pop",
]
MotionPreset = GsapPreset

VALID_GSAP_PRESETS = {
    "fade",
    "fade-up",
    "fade-down",
    "slide-left",
    "slide-right",
    "scale",
    "pop",
}


def _validate_preset(preset: str) -> None:
    if preset not in VALID_GSAP_PRESETS:
        allowed = ", ".join(sorted(VALID_GSAP_PRESETS))
        msg = f"Unknown GSAP preset {preset!r}. Expected one of: {allowed}."
        raise ValueError(msg)


def _validate_method(method: str) -> None:
    if method not in VALID_GSAP_METHODS:
        allowed = ", ".join(sorted(VALID_GSAP_METHODS))
        raise ValueError(f"Unknown GSAP method {method!r}. Expected one of: {allowed}.")


def _validate_mobile(mobile: GsapMobileMode | bool | None) -> str | None:
    if mobile is None:
        return None
    if isinstance(mobile, bool):
        return "full" if mobile else "off"
    if mobile not in VALID_MOBILE_MODES:
        allowed = ", ".join(sorted(VALID_MOBILE_MODES))
        raise ValueError(f"Unknown GSAP mobile mode {mobile!r}. Expected one of: {allowed}.")
    return mobile


def _validate_duration_delay(duration: float | None, delay: float | None) -> None:
    if duration is not None and duration < 0:
        raise ValueError("GSAP duration must be >= 0.")
    if delay is not None and delay < 0:
        raise ValueError("GSAP delay must be >= 0.")


def _validate_trigger(trigger: str) -> str:
    if trigger not in VALID_TRIGGERS:
        allowed = ", ".join(sorted(VALID_TRIGGERS))
        raise ValueError(f"Unknown GSAP trigger {trigger!r}. Expected one of: {allowed}.")
    return trigger


def _normalize_plugins(plugins: Sequence[str] | None) -> tuple[str, ...]:
    if not plugins:
        return ()
    seen: list[str] = []
    for raw in plugins:
        name = raw.strip()
        if name in _EXCLUDED_PLUGINS:
            raise ValueError(_EXCLUDED_PLUGINS[name])
        if name not in GSAP_PLUGINS:
            allowed = ", ".join(sorted(GSAP_PLUGINS))
            raise ValueError(f"Unknown GSAP plugin {name!r}. Expected one of: {allowed}.")
        if name not in seen:
            seen.append(name)
    return tuple(seen)


def _plugin_url(plugin: str, *, version: str, asset_base: str | None) -> str:
    filename = GSAP_PLUGINS[plugin]
    if asset_base:
        return f"{asset_base.rstrip('/')}/{filename}"
    return f"https://cdn.jsdelivr.net/npm/gsap@{version}/dist/{filename}"


def gsap_assets(
    *,
    version: str = GSAP_VERSION,
    cdn_url: str | None = None,
    include_init: bool = True,
    defer: bool = True,
    plugins: Sequence[str] = (),
    asset_base: str | None = None,
    static_url: str = "/static",
) -> tuple[Any, ...]:
    """Return external script tags required by the Faststrap GSAP integration."""
    normalized_plugins = _normalize_plugins(plugins)
    if cdn_url:
        source = cdn_url
    elif asset_base:
        source = f"{asset_base.rstrip('/')}/gsap.min.js"
    else:
        source = f"https://cdn.jsdelivr.net/npm/gsap@{version}/dist/gsap.min.js"

    assets: list[Any] = [Script(src=source, defer=defer)]
    for plugin in normalized_plugins:
        assets.append(
            Script(
                src=_plugin_url(plugin, version=version, asset_base=asset_base),
                defer=defer,
            )
        )
    if include_init:
        assets.append(Script(src=f"{static_url.rstrip('/')}/{FASTSTRAP_GSAP_JS_FILE}", defer=defer))
    return tuple(assets)


def add_gsap(
    app: Any,
    *,
    version: str = GSAP_VERSION,
    cdn_url: str | None = None,
    include_init: bool = True,
    defer: bool = True,
    plugins: Sequence[str] = (),
    asset_base: str | None = None,
    static_url: str = "/static",
) -> None:
    """Attach GSAP assets to a FastHTML app once (merging new plugins with a warning).

    Use this only in projects that intentionally opt into richer client-side
    motion. Core Faststrap components do not depend on GSAP.
    """
    normalized_plugins = _normalize_plugins(plugins)
    resolved_static = static_url
    if include_init:
        if hasattr(app, "_faststrap_static_url"):
            resolved_static = app._faststrap_static_url
        else:
            resolved_static = resolve_static_url(app, static_url)
            app.routes.insert(
                0,
                Mount(
                    resolved_static,
                    StaticFiles(directory=str(get_static_path())),
                    name="faststrap_gsap_static",
                ),
            )
            app._faststrap_static_url = resolved_static

    new_cfg = {
        "version": version,
        "cdn_url": cdn_url,
        "include_init": include_init,
        "defer": defer,
        "asset_base": asset_base,
        "static_url": resolved_static,
    }

    if getattr(app, "_faststrap_gsap_loaded", False):
        prev_cfg: dict[str, Any] = getattr(app, "_faststrap_gsap_config", {})
        prev_plugins: tuple[str, ...] = getattr(app, "_faststrap_gsap_plugins", ())
        extra_plugins = tuple(p for p in normalized_plugins if p not in prev_plugins)
        cfg_changed = any(prev_cfg.get(k) != v for k, v in new_cfg.items())

        if not extra_plugins and not cfg_changed:
            return

        warnings.warn(
            "add_gsap() called again with different options; merging new plugins into app headers.",
            RuntimeWarning,
            stacklevel=2,
        )
        headers = app.hdrs
        runtime_src = f"{resolved_static.rstrip('/')}/{FASTSTRAP_GSAP_JS_FILE}"

        def insert_before_runtime(asset: Any) -> None:
            runtime_index = next(
                (
                    index
                    for index, header in enumerate(headers)
                    if getattr(header, "attrs", {}).get("src") == runtime_src
                ),
                len(headers),
            )
            headers.insert(runtime_index, asset)

        if extra_plugins:
            for plugin in extra_plugins:
                insert_before_runtime(
                    Script(
                        src=_plugin_url(
                            plugin,
                            version=prev_cfg.get("version", version),
                            asset_base=prev_cfg.get("asset_base", asset_base),
                        ),
                        defer=prev_cfg.get("defer", defer),
                    )
                )
            app._faststrap_gsap_plugins = prev_plugins + extra_plugins
        if include_init and not prev_cfg.get("include_init", False):
            insert_before_runtime(Script(src=runtime_src, defer=prev_cfg.get("defer", defer)))
            prev_cfg["include_init"] = True
            app._faststrap_gsap_config = prev_cfg
        return

    app.hdrs.extend(
        gsap_assets(
            version=version,
            cdn_url=cdn_url,
            include_init=include_init,
            defer=defer,
            plugins=normalized_plugins,
            asset_base=asset_base,
            static_url=resolved_static,
        )
    )
    app._faststrap_gsap_loaded = True
    app._faststrap_gsap_config = new_cfg
    app._faststrap_gsap_plugins = normalized_plugins


class Gsap:
    """Python-friendly GSAP motion presets for Faststrap components."""

    fade = "fade"
    fade_up = "fade-up"
    fade_down = "fade-down"
    slide_left = "slide-left"
    slide_right = "slide-right"
    scale = "scale"
    pop = "pop"

    @staticmethod
    def attrs(
        preset: GsapPreset = "fade-up",
        *,
        duration: float | None = None,
        delay: float | None = None,
        ease: str | None = None,
        stagger: float | dict[str, Any] | None = None,
        method: GsapMethod = "from",
        vars: dict[str, Any] | None = None,
        to_vars: dict[str, Any] | None = None,
        keyframes: list[dict[str, Any]] | dict[str, Any] | None = None,
        repeat: int | None = None,
        yoyo: bool | None = None,
        mobile: GsapMobileMode | bool | None = None,
        timeline_id: str | None = None,
        trigger: GsapTrigger = "load",
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return data attributes consumed by the Faststrap GSAP runtime."""
        _validate_preset(preset)
        _validate_method(method)
        _validate_duration_delay(duration, delay)
        resolved_mobile = _validate_mobile(mobile)
        resolved_trigger = _validate_trigger(trigger)

        attrs: dict[str, Any] = {"data_fs_gsap": preset}

        if resolved_trigger != "load":
            attrs["data_fs_gsap_trigger"] = resolved_trigger

        if method != "from":
            attrs["data_fs_gsap_method"] = method
        if duration is not None:
            attrs["data_fs_gsap_duration"] = str(duration)
        if delay is not None:
            attrs["data_fs_gsap_delay"] = str(delay)
        if ease is not None:
            attrs["data_fs_gsap_ease"] = ease
        if stagger is not None:
            if isinstance(stagger, dict):
                attrs["data_fs_gsap_stagger"] = json.dumps(stagger, separators=(",", ":"))
            else:
                attrs["data_fs_gsap_stagger"] = str(stagger)
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        if timeline_id is not None:
            attrs["data_fs_gsap_id"] = timeline_id

        merged_vars: dict[str, Any] = dict(vars) if vars else {}
        if keyframes is not None:
            merged_vars["keyframes"] = keyframes
        if repeat is not None:
            merged_vars["repeat"] = repeat
        if yoyo is not None:
            merged_vars["yoyo"] = yoyo
        if merged_vars:
            attrs["data_fs_gsap_vars"] = json.dumps(merged_vars, separators=(",", ":"))
        if to_vars is not None:
            attrs["data_fs_gsap_to_vars"] = json.dumps(to_vars, separators=(",", ":"))

        attrs.update(kwargs)
        return convert_attrs(attrs)

    reveal = attrs
    reveal_attrs = attrs

    @staticmethod
    def fade_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a fade reveal."""
        return Gsap.attrs("fade", **kwargs)

    @staticmethod
    def fade_up_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a fade-up reveal."""
        return Gsap.attrs("fade-up", **kwargs)

    @staticmethod
    def fade_down_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a fade-down reveal."""
        return Gsap.attrs("fade-down", **kwargs)

    @staticmethod
    def slide_left_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a slide-left reveal."""
        return Gsap.attrs("slide-left", **kwargs)

    @staticmethod
    def slide_right_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a slide-right reveal."""
        return Gsap.attrs("slide-right", **kwargs)

    @staticmethod
    def scale_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a scale reveal."""
        return Gsap.attrs("scale", **kwargs)

    @staticmethod
    def pop_attrs(**kwargs: Any) -> dict[str, Any]:
        """Return attributes for a pop reveal."""
        return Gsap.attrs("pop", **kwargs)

    @staticmethod
    def stagger_attrs(
        preset: GsapPreset = "fade-up",
        *,
        stagger: float = 0.08,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for revealing a container's children in sequence."""
        return Gsap.attrs(preset, stagger=stagger, **kwargs)

    @staticmethod
    @experimental
    def effect(
        name: str,
        *,
        options: dict[str, Any] | None = None,
        plugins: Sequence[str] = (),
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Bind an element to a custom JS effect registered via ``FaststrapGsap.register()``."""
        if not name or not name.strip():
            raise ValueError("Effect name must be a non-empty string.")
        resolved_mobile = _validate_mobile(mobile)
        attrs: dict[str, Any] = {"data_fs_gsap_effect": name.strip()}
        if options is not None:
            attrs["data_fs_gsap_options"] = json.dumps(options, separators=(",", ":"))
        if plugins:
            attrs["data_fs_gsap_plugins"] = ",".join(_normalize_plugins(plugins))
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def custom_ease(name: str, path: str, **kwargs: Any) -> dict[str, Any]:
        """Declare a CustomEase curve to be registered by the browser runtime."""
        if not name.strip() or not path.strip():
            raise ValueError("CustomEase requires non-empty name and path.")
        payload = json.dumps({"name": name.strip(), "path": path.strip()}, separators=(",", ":"))
        return convert_attrs(
            {"data_fs_gsap_custom_ease": payload, "data_fs_gsap_plugins": "CustomEase", **kwargs}
        )

    @staticmethod
    @experimental
    def control_attrs(
        timeline_id: str,
        action: GsapControlAction = "play",
        *,
        value: float | str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Bind a Python-rendered button/control to a named timeline via ``FaststrapGsap.get()``."""
        if not timeline_id or not timeline_id.strip():
            raise ValueError("timeline_id must be a non-empty string.")
        if action not in VALID_CONTROL_ACTIONS:
            allowed = ", ".join(sorted(VALID_CONTROL_ACTIONS))
            raise ValueError(f"Unknown timeline action {action!r}. Expected one of: {allowed}.")
        attrs: dict[str, Any] = {
            "data_fs_gsap_control": action,
            "data_fs_gsap_target": timeline_id.strip(),
        }
        if value is not None:
            attrs["data_fs_gsap_control_value"] = str(value)
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def on_scroll(
        preset: GsapPreset = "fade-up",
        *,
        start: str = "top 85%",
        end: str | None = None,
        scrub: bool | float = False,
        pin: bool | str = False,
        once: bool = True,
        toggle_actions: str = "play none none none",
        markers: bool = False,
        container_animation: str | None = None,
        mobile: GsapMobileMode | bool | None = None,
        duration: float | None = None,
        delay: float | None = None,
        ease: str | None = None,
        vars: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for a ScrollTrigger-driven reveal or scrubbed tween."""
        scroll_cfg = Scroll(
            start=start,
            end=end,
            scrub=scrub,
            pin=pin,
            once=once,
            toggle_actions=toggle_actions,
            markers=markers,
            container_animation=container_animation,
        ).to_dict()
        attrs = Gsap.attrs(
            preset,
            duration=duration,
            delay=delay,
            ease=ease,
            vars=vars,
            mobile=mobile,
            **kwargs,
        )
        attrs["data-fs-gsap-scroll"] = json.dumps(scroll_cfg, separators=(",", ":"))
        attrs["data-fs-gsap-plugins"] = "ScrollTrigger"
        return attrs

    @staticmethod
    @experimental
    def scroll_batch(
        selector: str = "> *",
        *,
        preset: GsapPreset = "fade-up",
        start: str = "top 85%",
        interval: float = 0.1,
        batch_max: int | None = None,
        stagger: float = 0.08,
        once: bool = True,
        duration: float = 0.45,
        ease: str = "power2.out",
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``ScrollTrigger.batch()`` on large grids/lists."""
        _validate_preset(preset)
        _validate_duration_delay(duration, None)
        if not selector.strip():
            raise ValueError("scroll_batch selector must be non-empty.")
        if interval <= 0:
            raise ValueError("scroll_batch interval must be > 0.")
        if batch_max is not None and batch_max < 1:
            raise ValueError("scroll_batch batch_max must be >= 1.")
        resolved_mobile = _validate_mobile(mobile)
        batch_cfg: dict[str, Any] = {
            "selector": selector.strip(),
            "preset": preset,
            "start": start,
            "interval": interval,
            "stagger": stagger,
            "once": once,
            "duration": duration,
            "ease": ease,
        }
        if batch_max is not None:
            batch_cfg["batchMax"] = batch_max
        attrs: dict[str, Any] = {
            "data_fs_gsap_batch": json.dumps(batch_cfg, separators=(",", ":")),
            "data_fs_gsap_plugins": "ScrollTrigger",
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def scroll_to(
        target: str | int,
        *,
        duration: float = 0.8,
        offset_y: int = 0,
        ease: str = "power2.inOut",
        auto_kill: bool = True,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for smooth scrolling to a selector or Y offset via ``ScrollToPlugin``."""
        _validate_duration_delay(duration, None)
        payload = {
            "target": target,
            "duration": duration,
            "offsetY": offset_y,
            "ease": ease,
            "autoKill": auto_kill,
        }
        attrs: dict[str, Any] = {
            "data_fs_gsap_scroll_to": json.dumps(payload, separators=(",", ":")),
            "data_fs_gsap_plugins": "ScrollToPlugin",
        }
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def split_attrs(
        by: str = "words",
        *,
        preset: GsapPreset = "fade-up",
        stagger: float = 0.06,
        duration: float = 0.5,
        delay: float | None = None,
        ease: str = "power2.out",
        mask: bool | str = False,
        auto_split: bool = True,
        scroll: Scroll | None = None,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``SplitText`` reveals with ``autoSplit``/``onSplit`` support."""
        _validate_preset(preset)
        _validate_duration_delay(duration, delay)
        parts = [p.strip() for p in by.split(",") if p.strip()]
        valid_parts = {"chars", "words", "lines"}
        if not parts or any(p not in valid_parts for p in parts):
            raise ValueError(
                "split_attrs(by=...) expects 'chars', 'words', 'lines', or a comma-separated combination."
            )
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "type": ",".join(parts),
            "preset": preset,
            "stagger": stagger,
            "duration": duration,
            "ease": ease,
            "mask": mask,
            "autoSplit": auto_split,
        }
        if delay is not None:
            spec["delay"] = delay
        if scroll is not None:
            spec["scrollTrigger"] = scroll.to_dict()
        plugins = ["SplitText"]
        if scroll is not None:
            plugins.append("ScrollTrigger")
        attrs: dict[str, Any] = {
            "data_fs_gsap_split": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": ",".join(plugins),
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def scramble_text(
        text: str | None = None,
        *,
        chars: str = "upperAndLowerCase",
        speed: float = 0.6,
        duration: float = 0.9,
        reveal_delay: float = 0.1,
        delay: float | None = None,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``ScrambleTextPlugin`` decoding text reveals (``textContent`` only)."""
        _validate_duration_delay(duration, delay)
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "chars": chars,
            "speed": speed,
            "duration": duration,
            "revealDelay": reveal_delay,
        }
        if text is not None:
            spec["text"] = text
        if delay is not None:
            spec["delay"] = delay
        attrs: dict[str, Any] = {
            "data_fs_gsap_scramble": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": "ScrambleTextPlugin",
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def type_text(
        text: str,
        *,
        duration: float = 1.0,
        delimiter: str = "",
        speed: float | None = None,
        delay: float | None = None,
        scroll: Scroll | None = None,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for textContent typing; optional speed is characters per second."""
        _validate_duration_delay(duration, delay)
        if speed is not None and (not math.isfinite(speed) or speed <= 0):
            raise ValueError("type_text speed must be a finite number greater than 0.")
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "text": text,
            "duration": duration,
            "delimiter": delimiter,
        }
        if speed is not None:
            spec["speed"] = speed
        if delay is not None:
            spec["delay"] = delay
        if scroll is not None:
            spec["scrollTrigger"] = scroll.to_dict()
        attrs: dict[str, Any] = {
            "data_fs_gsap_text": json.dumps(spec, separators=(",", ":")),
        }
        if scroll is not None:
            attrs["data_fs_gsap_plugins"] = "ScrollTrigger"
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def draw_svg(
        from_value: str = "0%",
        to_value: str = "100%",
        *,
        duration: float = 1.0,
        delay: float | None = None,
        ease: str = "power2.inOut",
        stagger: float | None = None,
        scroll: Scroll | None = None,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``DrawSVGPlugin`` stroke drawing."""
        _validate_duration_delay(duration, delay)
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "from": from_value,
            "to": to_value,
            "duration": duration,
            "ease": ease,
        }
        if delay is not None:
            spec["delay"] = delay
        if stagger is not None:
            spec["stagger"] = stagger
        if scroll is not None:
            spec["scrollTrigger"] = scroll.to_dict()
        plugins = ["DrawSVGPlugin"]
        if scroll is not None:
            plugins.append("ScrollTrigger")
        attrs: dict[str, Any] = {
            "data_fs_gsap_draw": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": ",".join(plugins),
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def morph_svg(
        target_shape: str,
        *,
        duration: float = 0.8,
        delay: float | None = None,
        ease: str = "power2.inOut",
        shape_index: int | str | None = None,
        scroll: Scroll | None = None,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``MorphSVGPlugin`` shape morphing."""
        if not target_shape.strip():
            raise ValueError("morph_svg target_shape must be non-empty.")
        _validate_duration_delay(duration, delay)
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "shape": target_shape.strip(),
            "duration": duration,
            "ease": ease,
        }
        if delay is not None:
            spec["delay"] = delay
        if shape_index is not None:
            spec["shapeIndex"] = shape_index
        if scroll is not None:
            spec["scrollTrigger"] = scroll.to_dict()
        plugins = ["MorphSVGPlugin"]
        if scroll is not None:
            plugins.append("ScrollTrigger")
        attrs: dict[str, Any] = {
            "data_fs_gsap_morph": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": ",".join(plugins),
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def motion_path(
        path: str | list[dict[str, float]],
        *,
        align: str | None = None,
        align_origin: list[float] | None = None,
        auto_rotate: bool | float = False,
        start: float = 0.0,
        end: float = 1.0,
        duration: float = 2.0,
        repeat: int = 0,
        yoyo: bool = False,
        ease: str = "none",
        scroll: Scroll | None = None,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``MotionPathPlugin`` curve animation."""
        _validate_duration_delay(duration, None)
        resolved_mobile = _validate_mobile(mobile)
        mp: dict[str, Any] = {"path": path, "autoRotate": auto_rotate, "start": start, "end": end}
        if align is not None:
            mp["align"] = align
        if align_origin is not None:
            mp["alignOrigin"] = align_origin
        spec: dict[str, Any] = {
            "motionPath": mp,
            "duration": duration,
            "repeat": repeat,
            "yoyo": yoyo,
            "ease": ease,
        }
        if scroll is not None:
            spec["scrollTrigger"] = scroll.to_dict()
        plugins = ["MotionPathPlugin"]
        if scroll is not None:
            plugins.append("ScrollTrigger")
        attrs: dict[str, Any] = {
            "data_fs_gsap_motion_path": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": ",".join(plugins),
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def flip(
        targets: str = "> *",
        *,
        duration: float = 0.5,
        ease: str = "power2.inOut",
        stagger: float = 0.04,
        scale: bool = True,
        absolute: bool = False,
        fade: bool = True,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``Flip`` layout transitions across DOM updates/HTMX swaps."""
        _validate_duration_delay(duration, None)
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "targets": targets,
            "duration": duration,
            "ease": ease,
            "stagger": stagger,
            "scale": scale,
            "absolute": absolute,
            "fade": fade,
        }
        attrs: dict[str, Any] = {
            "data_fs_gsap_flip": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": "Flip",
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def draggable(
        drag_type: str = "x,y",
        *,
        bounds: str | dict[str, float] | None = None,
        inertia: bool = False,
        edge_resistance: float = 0.65,
        snap: dict[str, Any] | list[float] | None = None,
        trigger: str | None = None,
        keyboard_step: int = 24,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``Draggable`` (with keyboard Arrow-key fallback ``Q-03``)."""
        if not 0 <= edge_resistance <= 1:
            raise ValueError("draggable edge_resistance must be between 0 and 1.")
        if keyboard_step <= 0:
            raise ValueError("draggable keyboard_step must be > 0.")
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "type": drag_type,
            "inertia": inertia,
            "edgeResistance": edge_resistance,
            "keyboardStep": keyboard_step,
        }
        if bounds is not None:
            spec["bounds"] = bounds
        if snap is not None:
            spec["snap"] = snap
        if trigger is not None:
            spec["trigger"] = trigger
        plugins = ["Draggable"]
        if inertia:
            plugins.append("InertiaPlugin")
        attrs: dict[str, Any] = {
            "data_fs_gsap_draggable": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": ",".join(plugins),
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def observer(
        observe_type: str = "wheel,touch,pointer",
        *,
        on_up_event: str | None = None,
        on_down_event: str | None = None,
        on_left_event: str | None = None,
        on_right_event: str | None = None,
        tolerance: int = 10,
        prevent_default: bool = False,
        mobile: GsapMobileMode | bool | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for ``Observer`` gesture detection dispatching safe DOM events."""
        if tolerance < 0:
            raise ValueError("observer tolerance must be >= 0.")
        resolved_mobile = _validate_mobile(mobile)
        spec: dict[str, Any] = {
            "type": observe_type,
            "tolerance": tolerance,
            "preventDefault": prevent_default,
        }
        if on_up_event:
            spec["onUpEvent"] = on_up_event
        if on_down_event:
            spec["onDownEvent"] = on_down_event
        if on_left_event:
            spec["onLeftEvent"] = on_left_event
        if on_right_event:
            spec["onRightEvent"] = on_right_event
        attrs: dict[str, Any] = {
            "data_fs_gsap_observer": json.dumps(spec, separators=(",", ":")),
            "data_fs_gsap_plugins": "Observer",
        }
        if resolved_mobile is not None:
            attrs["data_fs_gsap_mobile"] = resolved_mobile
        attrs.update(kwargs)
        return convert_attrs(attrs)

    @staticmethod
    @experimental
    def magnetic(
        strength: float = 0.35,
        *,
        duration: float = 0.35,
        ease: str = "power3.out",
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for pointer-only ``quickTo()`` magnetic hover interaction."""
        _validate_duration_delay(duration, None)
        spec = {"strength": strength, "duration": duration, "ease": ease}
        return convert_attrs(
            {"data_fs_gsap_magnetic": json.dumps(spec, separators=(",", ":")), **kwargs}
        )

    @staticmethod
    @experimental
    def scroll_smoother(
        *,
        smooth: float = 1.2,
        effects: bool = True,
        content: str = "#smooth-content",
        wrapper: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Return attributes for opt-in ``ScrollSmoother`` (native scroll remains default)."""
        if smooth < 0:
            raise ValueError("scroll_smoother smooth must be >= 0.")
        spec: dict[str, Any] = {"smooth": smooth, "effects": effects, "content": content}
        if wrapper is not None:
            spec["wrapper"] = wrapper
        return convert_attrs(
            {
                "data_fs_gsap_smoother": json.dumps(spec, separators=(",", ":")),
                "data_fs_gsap_plugins": "ScrollTrigger,ScrollSmoother",
                **kwargs,
            }
        )

    @staticmethod
    @experimental
    def quick_setter(
        prop: str = "x",
        *,
        unit: str = "px",
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Bind a high-frequency ``gsap.quickSetter()`` attribute for pointer/scroll updates."""
        if not prop or not prop.strip():
            raise ValueError("quick_setter prop must be non-empty.")
        spec = {"prop": prop.strip(), "unit": unit}
        return convert_attrs(
            {"data_fs_gsap_quick_setter": json.dumps(spec, separators=(",", ":")), **kwargs}
        )

    @staticmethod
    @experimental
    def on_hover(preset: GsapPreset = "pop", **kwargs: Any) -> dict[str, Any]:
        """Trigger a GSAP preset on pointer hover."""
        return Gsap.attrs(preset, trigger="hover", **kwargs)

    @staticmethod
    @experimental
    def on_click(preset: GsapPreset = "pop", **kwargs: Any) -> dict[str, Any]:
        """Trigger a GSAP preset on click."""
        return Gsap.attrs(preset, trigger="click", **kwargs)

    @staticmethod
    @experimental
    def on_focus(preset: GsapPreset = "pop", **kwargs: Any) -> dict[str, Any]:
        """Trigger a GSAP preset on focus."""
        return Gsap.attrs(preset, trigger="focus", **kwargs)

    @staticmethod
    @experimental
    def merge(*attr_dicts: dict[str, Any]) -> dict[str, Any]:
        """Deterministically merge multiple GSAP/HTML attribute dicts onto one element."""
        primary_keys = {
            "data-fs-gsap",
            "data-fs-gsap-timeline",
            "data-fs-gsap-batch",
            "data-fs-gsap-split",
            "data-fs-gsap-scramble",
            "data-fs-gsap-text",
            "data-fs-gsap-draw",
            "data-fs-gsap-morph",
            "data-fs-gsap-motion-path",
            "data-fs-gsap-flip",
            "data-fs-gsap-draggable",
            "data-fs-gsap-observer",
            "data-fs-gsap-smoother",
            "data-fs-gsap-effect",
            "data-fs-gsap-quick-setter",
        }
        merged: dict[str, Any] = {}
        seen_plugins: list[str] = []
        primary_declaration: str | None = None

        for d in attr_dicts:
            for key, val in d.items():
                if key in primary_keys:
                    if primary_declaration is not None and key != primary_declaration:
                        raise ValueError(
                            "Conflicting GSAP declarations "
                            f"{primary_declaration!r} and {key!r} on the same element."
                        )
                    if key in merged:
                        raise ValueError(
                            f"Conflicting GSAP declarations for {key!r} on the same element."
                        )
                    primary_declaration = key
                if key == "data-fs-gsap-plugins":
                    for p in str(val).split(","):
                        p = p.strip()
                        if p and p not in seen_plugins:
                            seen_plugins.append(p)
                elif key in {"cls", "class"} and key in merged:
                    merged[key] = merge_classes(str(merged[key]), str(val))
                else:
                    merged[key] = val

        if seen_plugins:
            merged["data-fs-gsap-plugins"] = ",".join(seen_plugins)
        return merged


@experimental
@dataclass
class Scroll:
    """ScrollTrigger configuration for ``GsapTimeline`` or ``Gsap.on_scroll()``."""

    trigger: str | None = None
    start: str = "top 85%"
    end: str | None = None
    scrub: bool | float = False
    pin: bool | str = False
    snap: float | list[float] | dict[str, Any] | None = None
    toggle_actions: str = "play none none none"
    once: bool = False
    markers: bool = False
    pin_spacing: bool = True
    horizontal: bool = False
    container_animation: str | None = None
    scroller: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "start": self.start,
            "scrub": self.scrub,
            "pin": self.pin,
            "toggleActions": self.toggle_actions,
            "once": self.once,
            "markers": self.markers,
            "pinSpacing": self.pin_spacing,
        }
        if self.trigger is not None:
            payload["trigger"] = self.trigger
        if self.end is not None:
            payload["end"] = self.end
        if self.snap is not None:
            payload["snap"] = self.snap
        if self.horizontal:
            payload["horizontal"] = True
        if self.container_animation is not None:
            payload["containerAnimation"] = self.container_animation
        if self.scroller is not None:
            payload["scroller"] = self.scroller
        return payload


@experimental
@dataclass
class Step:
    """Single sequenced animation step inside a ``GsapTimeline``."""

    target: str
    preset: GsapPreset | None = None
    method: GsapMethod = "from"
    vars: dict[str, Any] | None = None
    to_vars: dict[str, Any] | None = None
    keyframes: list[dict[str, Any]] | dict[str, Any] | None = None
    duration: float | None = None
    delay: float | None = None
    ease: str | None = None
    stagger: float | dict[str, Any] | None = None
    at: str | float | None = None
    label: str | None = None
    scope: Literal["component", "global"] = "component"

    def __post_init__(self) -> None:
        if not self.target or not self.target.strip():
            raise ValueError("Step target selector must be a non-empty string.")
        if self.preset is not None:
            _validate_preset(self.preset)
        _validate_method(self.method)
        _validate_duration_delay(self.duration, self.delay)
        if self.scope not in {"component", "global"}:
            raise ValueError("Step scope must be 'component' or 'global'.")

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "type": "step",
            "target": self.target,
            "method": self.method,
            "scope": self.scope,
        }
        if self.preset is not None:
            payload["preset"] = self.preset
        if self.vars is not None:
            payload["vars"] = self.vars
        if self.to_vars is not None:
            payload["toVars"] = self.to_vars
        if self.keyframes is not None:
            payload["keyframes"] = self.keyframes
        if self.duration is not None:
            payload["duration"] = self.duration
        if self.delay is not None:
            payload["delay"] = self.delay
        if self.ease is not None:
            payload["ease"] = self.ease
        if self.stagger is not None:
            payload["stagger"] = self.stagger
        if self.at is not None:
            payload["at"] = self.at
        if self.label is not None:
            payload["label"] = self.label
        return payload


@experimental
@dataclass
class Label:
    """Named position marker inside a ``GsapTimeline``."""

    name: str
    at: str | float | None = None

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Label name must be a non-empty string.")

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"type": "label", "name": self.name.strip()}
        if self.at is not None:
            payload["at"] = self.at
        return payload


@experimental
@dataclass
class NestedTimeline:
    """Nested child timeline placed inside a parent ``GsapTimeline``."""

    steps: Sequence[Step | Label | NestedTimeline] = field(default_factory=tuple)
    defaults: dict[str, Any] | None = None
    repeat: int = 0
    yoyo: bool = False
    at: str | float | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "type": "timeline",
            "steps": [item.to_dict() for item in self.steps],
            "repeat": self.repeat,
            "yoyo": self.yoyo,
        }
        if self.defaults is not None:
            payload["defaults"] = self.defaults
        if self.at is not None:
            payload["at"] = self.at
        return payload


@experimental
def GsapTimeline(
    *children: Any,
    steps: Sequence[Step | Label | NestedTimeline],
    timeline_id: str | None = None,
    defaults: dict[str, Any] | None = None,
    repeat: int = 0,
    repeat_delay: float | None = None,
    yoyo: bool = False,
    paused: bool = False,
    reversed: bool = False,
    time_scale: float | None = None,
    scroll: Scroll | None = None,
    mobile: GsapMobileMode | bool | None = None,
    dev_tools: bool = False,
    on_complete_event: str | None = None,
    **kwargs: Any,
) -> Div:
    """Render a container with a first-class sequenced GSAP timeline.

    Selectors in each ``Step`` resolve inside this container by default (``A-04``).
    """
    if not steps:
        raise ValueError("GsapTimeline requires at least one Step, Label, or NestedTimeline.")
    resolved_mobile = _validate_mobile(mobile)
    config: dict[str, Any] = {
        "steps": [item.to_dict() for item in steps],
        "repeat": repeat,
        "yoyo": yoyo,
        "paused": paused,
        "reversed": reversed,
    }
    if defaults is not None:
        config["defaults"] = defaults
    if repeat_delay is not None:
        config["repeatDelay"] = repeat_delay
    if time_scale is not None:
        config["timeScale"] = time_scale
    if on_complete_event:
        config["onCompleteEvent"] = on_complete_event
    if scroll is not None:
        config["scrollTrigger"] = scroll.to_dict()

    user_cls = kwargs.pop("cls", "")
    attrs: dict[str, Any] = {
        "cls": merge_classes("faststrap-gsap-timeline", user_cls),
        "data_fs_gsap_timeline": "true",
        "data_fs_gsap_config": json.dumps(config, separators=(",", ":")),
    }
    if timeline_id:
        attrs["data_fs_gsap_id"] = timeline_id
    if resolved_mobile is not None:
        attrs["data_fs_gsap_mobile"] = resolved_mobile
    plugins: list[str] = []
    if scroll is not None:
        plugins.append("ScrollTrigger")
    if dev_tools:
        attrs["data_fs_gsap_devtools"] = "true"
        plugins.append("GSDevTools")
    if plugins:
        attrs["data_fs_gsap_plugins"] = ",".join(plugins)
    attrs.update(kwargs)
    return Div(*children, **convert_attrs(attrs))


def GsapReveal(
    *children: Any,
    preset: GsapPreset = "fade-up",
    duration: float | None = None,
    delay: float | None = None,
    ease: str | None = None,
    stagger: float | None = None,
    **kwargs: Any,
) -> Div:
    """Wrap children in a motion-enabled container."""
    user_cls = kwargs.pop("cls", "")
    attrs = Gsap.attrs(
        preset,
        duration=duration,
        delay=delay,
        ease=ease,
        stagger=stagger,
        **kwargs,
    )
    attrs["cls"] = merge_classes("faststrap-gsap-reveal", user_cls)
    return Div(*children, **attrs)


Motion = GsapReveal
