"""Tests for optional GSAP motion integration."""

import pytest
from fasthtml.common import H1, Button, Div, FastHTML, to_xml

from faststrap import (
    GSAP_CDN_URL,
    GSAP_VERSION,
    Gsap,
    GsapReveal,
    GsapTimeline,
    Label,
    Motion,
    NestedTimeline,
    Scroll,
    Step,
    add_gsap,
    gsap_assets,
)


def _hdrs_to_text(app: FastHTML) -> str:
    return "\n".join(str(h) for h in app.hdrs)


def test_gsap_assets_include_cdn_and_external_runtime_script() -> None:
    assets = gsap_assets()
    rendered = "\n".join(str(asset) for asset in assets)

    assert GSAP_VERSION == "3.15.1"
    assert GSAP_CDN_URL in rendered
    assert "/static/js/faststrap-gsap.js" in rendered
    assert "window.FaststrapGsap" not in rendered


def test_gsap_assets_support_plugins_and_asset_base() -> None:
    assets = gsap_assets(
        plugins=("ScrollTrigger", "SplitText", "ScrollTrigger"),
        asset_base="/assets/vendor/gsap",
    )
    rendered = "\n".join(str(asset) for asset in assets)

    assert rendered.count("ScrollTrigger.min.js") == 1
    assert rendered.count("SplitText.min.js") == 1
    assert "/assets/vendor/gsap/gsap.min.js" in rendered
    assert "/assets/vendor/gsap/ScrollTrigger.min.js" in rendered


def test_gsap_assets_support_static_url_and_exact_versioned_plugin_urls() -> None:
    assets = gsap_assets(
        version="3.15.1",
        plugins=("ScrollTrigger", "InertiaPlugin"),
        static_url="/assets",
    )
    rendered = "\n".join(str(asset) for asset in assets)

    assert "https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/gsap.min.js" in rendered
    assert "https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/ScrollTrigger.min.js" in rendered
    assert "https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/InertiaPlugin.min.js" in rendered
    assert "/assets/js/faststrap-gsap.js" in rendered


def test_gsap_assets_reject_unknown_and_excluded_plugins() -> None:
    with pytest.raises(ValueError, match="Unknown GSAP plugin"):
        gsap_assets(plugins=("NotARealPlugin",))

    with pytest.raises(ValueError, match="excluded"):
        gsap_assets(plugins=("CSSRulePlugin",))


def test_add_gsap_appends_assets_once_and_warns_on_mismatch() -> None:
    app = FastHTML()

    add_gsap(app, plugins=("ScrollTrigger",))
    add_gsap(app, plugins=("ScrollTrigger",))

    rendered = _hdrs_to_text(app)
    assert rendered.count("gsap.min.js") == 1
    assert rendered.count("faststrap-gsap.js") == 1
    assert rendered.count("ScrollTrigger.min.js") == 1

    with pytest.warns(RuntimeWarning, match="merging new plugins"):
        add_gsap(app, plugins=("SplitText",))

    updated = _hdrs_to_text(app)
    assert updated.count("ScrollTrigger.min.js") == 1
    assert updated.count("SplitText.min.js") == 1


def test_add_gsap_second_call_keeps_plugins_before_runtime_and_can_add_runtime() -> None:
    app = FastHTML()
    add_gsap(app, include_init=False, plugins=("ScrollTrigger",))

    with pytest.warns(RuntimeWarning, match="merging new plugins"):
        add_gsap(app, include_init=True, plugins=("SplitText",))

    sources = [getattr(header, "attrs", {}).get("src", "") for header in app.hdrs]
    runtime_index = next(i for i, src in enumerate(sources) if src.endswith("faststrap-gsap.js"))
    split_index = next(i for i, src in enumerate(sources) if src.endswith("SplitText.min.js"))
    assert split_index < runtime_index
    assert sources.count("/static/js/faststrap-gsap.js") == 1


def test_gsap_effect_attrs_serialize_options_and_plugins() -> None:
    attrs = Gsap.effect("product-tour", options={"speed": 1.2}, plugins=("ScrollTrigger",))

    assert attrs["data-fs-gsap-effect"] == "product-tour"
    assert attrs["data-fs-gsap-options"] == '{"speed":1.2}'
    assert attrs["data-fs-gsap-plugins"] == "ScrollTrigger"


def test_gsap_attrs_convert_to_html_data_attributes() -> None:
    attrs = Gsap.attrs(
        Gsap.fade_up,
        duration=0.6,
        delay=0.1,
        ease="power3.out",
        stagger=0.05,
        id="hero-card",
    )

    assert attrs["data-fs-gsap"] == "fade-up"
    assert attrs["data-fs-gsap-duration"] == "0.6"
    assert attrs["data-fs-gsap-delay"] == "0.1"
    assert attrs["data-fs-gsap-ease"] == "power3.out"
    assert attrs["data-fs-gsap-stagger"] == "0.05"
    assert attrs["id"] == "hero-card"


def test_gsap_named_preset_helpers_are_pythonic_shortcuts() -> None:
    attrs = Gsap.fade_up_attrs(duration=0.4, delay=0.2, cls="metric-card")

    assert attrs["data-fs-gsap"] == "fade-up"
    assert attrs["data-fs-gsap-duration"] == "0.4"
    assert attrs["data-fs-gsap-delay"] == "0.2"
    assert attrs["cls"] == "metric-card"


def test_gsap_stagger_attrs_default_to_child_sequence() -> None:
    attrs = Gsap.stagger_attrs(Gsap.pop, duration=0.35)

    assert attrs["data-fs-gsap"] == "pop"
    assert attrs["data-fs-gsap-stagger"] == "0.08"
    assert attrs["data-fs-gsap-duration"] == "0.35"


def test_gsap_attrs_reject_unknown_preset() -> None:
    with pytest.raises(ValueError, match="Unknown GSAP preset"):
        Gsap.attrs("spin-around")  # type: ignore[arg-type]


def test_gsap_reveal_wraps_children_with_motion_attributes() -> None:
    html = to_xml(GsapReveal("Hello", preset="pop", cls="mb-3"))

    assert "faststrap-gsap-reveal mb-3" in html
    assert 'data-fs-gsap="pop"' in html
    assert "Hello" in html


def test_motion_alias_matches_gsap_reveal() -> None:
    html = to_xml(Motion("Hello", preset="scale"))

    assert "faststrap-gsap-reveal" in html
    assert 'data-fs-gsap="scale"' in html


def test_gsap_attrs_support_methods_keyframes_stagger_dict_and_mobile() -> None:
    attrs = Gsap.attrs(
        "fade",
        method="fromTo",
        vars={"opacity": 0, "x": -20},
        to_vars={"opacity": 1, "x": 0},
        keyframes=[{"y": 10}, {"y": 0}],
        stagger={"each": 0.05, "from": "center"},
        repeat=1,
        yoyo=True,
        mobile="simple",
        timeline_id="card-tween",
    )

    assert attrs["data-fs-gsap-method"] == "fromTo"
    assert attrs["data-fs-gsap-mobile"] == "simple"
    assert attrs["data-fs-gsap-id"] == "card-tween"
    assert '"from":"center"' in attrs["data-fs-gsap-stagger"]
    assert '"keyframes":[{"y":10},{"y":0}]' in attrs["data-fs-gsap-vars"]
    assert attrs["data-fs-gsap-to-vars"] == '{"opacity":1,"x":0}'


def test_gsap_timeline_step_label_nested_and_controls() -> None:
    tl = GsapTimeline(
        H1("Hero", cls="hero-title"),
        Div("CTA", cls="hero-cta"),
        steps=[
            Label("start"),
            Step(".hero-title", "fade-up", duration=0.6, at="start"),
            NestedTimeline(
                steps=[Step(".hero-cta", "pop", duration=0.3)],
                repeat=1,
                at="<0.2",
            ),
        ],
        timeline_id="hero-tl",
        defaults={"ease": "power3.out"},
        paused=True,
        mobile="off",
        dev_tools=True,
    )
    html = to_xml(tl)
    assert 'data-fs-gsap-timeline="true"' in html
    assert 'data-fs-gsap-id="hero-tl"' in html
    assert 'data-fs-gsap-mobile="off"' in html
    assert 'data-fs-gsap-devtools="true"' in html
    assert '"type":"label"' in html
    assert '"type":"timeline"' in html

    ctrl_html = to_xml(Button("Play", **Gsap.control_attrs("hero-tl", "play")))
    assert 'data-fs-gsap-control="play"' in ctrl_html
    assert 'data-fs-gsap-target="hero-tl"' in ctrl_html

    ease_attrs = Gsap.custom_ease("brand", "M0,0 C0.2,0.8 0.4,1 1,1")
    assert "data-fs-gsap-plugins" in ease_attrs
    assert '"name":"brand"' in ease_attrs["data-fs-gsap-custom-ease"]


def test_gsap_phase2_validation_errors() -> None:
    with pytest.raises(ValueError, match="Unknown GSAP method"):
        Gsap.attrs("fade", method="animate")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Unknown GSAP mobile mode"):
        Gsap.attrs("fade", mobile="tablet")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Unknown timeline action"):
        Gsap.control_attrs("tl", "explode")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="at least one Step"):
        GsapTimeline(steps=[])


def test_gsap_scroll_on_scroll_batch_scroll_to_and_timeline() -> None:
    scroll_attrs = Gsap.on_scroll(
        "fade-up",
        start="top 80%",
        end="+=400",
        scrub=1,
        container_animation="horiz-tl",
    )
    assert scroll_attrs["data-fs-gsap"] == "fade-up"
    assert scroll_attrs["data-fs-gsap-plugins"] == "ScrollTrigger"
    assert '"containerAnimation":"horiz-tl"' in scroll_attrs["data-fs-gsap-scroll"]

    batch_attrs = Gsap.scroll_batch(".card", preset="pop", batch_max=4, stagger=0.06)
    assert batch_attrs["data-fs-gsap-plugins"] == "ScrollTrigger"
    assert '"batchMax":4' in batch_attrs["data-fs-gsap-batch"]

    jump_attrs = Gsap.scroll_to("#features", offset_y=72)
    assert jump_attrs["data-fs-gsap-plugins"] == "ScrollToPlugin"
    assert '"offsetY":72' in jump_attrs["data-fs-gsap-scroll-to"]

    tl_html = to_xml(
        GsapTimeline(
            Div("Panel", cls="panel"),
            steps=[Step(".panel", "fade", duration=0.5)],
            scroll=Scroll(pin=True, scrub=1, end="+=600", horizontal=True),
        )
    )
    assert 'data-fs-gsap-plugins="ScrollTrigger"' in tl_html
    assert '"pin":true' in tl_html
    assert '"horizontal":true' in tl_html


def test_gsap_text_and_svg_helpers() -> None:
    split_attrs = Gsap.split_attrs(by="words,chars", mask="lines", auto_split=True, stagger=0.04)
    assert split_attrs["data-fs-gsap-plugins"] == "SplitText"
    assert '"type":"words,chars"' in split_attrs["data-fs-gsap-split"]
    assert '"autoSplit":true' in split_attrs["data-fs-gsap-split"]

    scramble_attrs = Gsap.scramble_text("Unlocked", speed=0.8)
    assert scramble_attrs["data-fs-gsap-plugins"] == "ScrambleTextPlugin"
    assert '"text":"Unlocked"' in scramble_attrs["data-fs-gsap-scramble"]

    text_attrs = Gsap.type_text("Typed copy", duration=1.2)
    assert "data-fs-gsap-plugins" not in text_attrs
    assert '"text":"Typed copy"' in text_attrs["data-fs-gsap-text"]

    draw_attrs = Gsap.draw_svg("0%", "100%", scroll=Scroll(once=True))
    assert draw_attrs["data-fs-gsap-plugins"] == "DrawSVGPlugin,ScrollTrigger"

    morph_attrs = Gsap.morph_svg("#star", shape_index="auto")
    assert morph_attrs["data-fs-gsap-plugins"] == "MorphSVGPlugin"
    assert '"shape":"#star"' in morph_attrs["data-fs-gsap-morph"]

    mp_attrs = Gsap.motion_path("#orbit", align="#orbit", auto_rotate=True)
    assert mp_attrs["data-fs-gsap-plugins"] == "MotionPathPlugin"
    assert '"autoRotate":true' in mp_attrs["data-fs-gsap-motion-path"]


def test_type_text_speed_is_serialized_and_matches_supported_runtime_contract() -> None:
    import json

    attrs = Gsap.type_text("Typed copy", duration=1.2, speed=0.25)
    payload = json.loads(attrs["data-fs-gsap-text"])
    assert payload["speed"] == 0.25
    assert payload["duration"] == 1.2
    scroll_attrs = Gsap.type_text("Scroll copy", scroll=Scroll(start="top 80%"))
    scroll_payload = json.loads(scroll_attrs["data-fs-gsap-text"])
    assert scroll_payload["scrollTrigger"]["start"] == "top 80%"
    assert scroll_attrs["data-fs-gsap-plugins"] == "ScrollTrigger"
    assert Gsap.type_text("abc", speed=3)["data-fs-gsap-text"] == (
        '{"text":"abc","duration":1.0,"delimiter":"","speed":3}'
    )
    with pytest.raises(ValueError, match="speed must be a finite number greater than 0"):
        Gsap.type_text("abc", speed=0)

    with pytest.raises(ValueError, match="split_attrs"):
        Gsap.split_attrs(by="sentences")

    with pytest.raises(ValueError, match="target_shape"):
        Gsap.morph_svg("  ")


def test_gsap_interaction_and_layout_helpers() -> None:
    flip_attrs = Gsap.flip(".card", duration=0.4, stagger=0.05)
    assert flip_attrs["data-fs-gsap-plugins"] == "Flip"
    assert '"targets":".card"' in flip_attrs["data-fs-gsap-flip"]

    drag_attrs = Gsap.draggable("x", bounds="#track", inertia=True, keyboard_step=16)
    assert drag_attrs["data-fs-gsap-plugins"] == "Draggable,InertiaPlugin"
    assert '"keyboardStep":16' in drag_attrs["data-fs-gsap-draggable"]

    obs_attrs = Gsap.observer("wheel,touch", on_up_event="slide:prev", on_down_event="slide:next")
    assert obs_attrs["data-fs-gsap-plugins"] == "Observer"
    assert '"onUpEvent":"slide:prev"' in obs_attrs["data-fs-gsap-observer"]

    mag_attrs = Gsap.magnetic(strength=0.4, duration=0.25)
    assert '"strength":0.4' in mag_attrs["data-fs-gsap-magnetic"]

    smooth_attrs = Gsap.scroll_smoother(smooth=1.5, effects=True)
    assert smooth_attrs["data-fs-gsap-plugins"] == "ScrollTrigger,ScrollSmoother"
    assert '"smooth":1.5' in smooth_attrs["data-fs-gsap-smoother"]


def test_gsap_merge_triggers_quick_setter_and_validation() -> None:
    hover_attrs = Gsap.on_hover("pop")
    assert hover_attrs["data-fs-gsap-trigger"] == "hover"
    assert Gsap.on_click("scale")["data-fs-gsap-trigger"] == "click"
    assert Gsap.on_focus("fade")["data-fs-gsap-trigger"] == "focus"

    qs_attrs = Gsap.quick_setter("y", unit="rem")
    assert qs_attrs["data-fs-gsap-quick-setter"] == '{"prop":"y","unit":"rem"}'

    merged = Gsap.merge(
        Gsap.magnetic(cls="btn-a"),
        Gsap.draw_svg(cls="btn-b"),
        Gsap.scroll_to("#sec"),
    )
    assert merged["data-fs-gsap-plugins"] == "DrawSVGPlugin,ScrollToPlugin"
    assert "btn-a" in merged["cls"] and "btn-b" in merged["cls"]

    # Magnetic behavior is orthogonal to a declarative draw animation and both
    # metadata markers are accepted by the merge contract.
    assert "data-fs-gsap-magnetic" in merged
    assert "data-fs-gsap-draw" in merged

    with pytest.raises(ValueError, match="Conflicting GSAP declarations"):
        Gsap.merge(Gsap.fade_attrs(), Gsap.pop_attrs())

    with pytest.raises(ValueError, match="Conflicting GSAP declarations"):
        Gsap.merge(Gsap.draw_svg(), Gsap.morph_svg("#target"))

    with pytest.raises(ValueError, match="Conflicting GSAP declarations"):
        Gsap.merge(Gsap.fade_attrs(), Gsap.draggable("x"))

    with pytest.raises(ValueError, match="Unknown GSAP trigger"):
        Gsap.attrs("fade", trigger="doubleclick")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="interval must be > 0"):
        Gsap.scroll_batch(".card", interval=0)

    with pytest.raises(ValueError, match="edge_resistance"):
        Gsap.draggable(edge_resistance=1.5)

    with pytest.raises(ValueError, match="tolerance"):
        Gsap.observer(tolerance=-1)

    with pytest.raises(ValueError, match="smooth"):
        Gsap.scroll_smoother(smooth=-0.5)

    with pytest.raises(ValueError, match="quick_setter prop"):
        Gsap.quick_setter("  ")


def test_gsap_with_cdn_and_static_export_compatibility() -> None:
    from starlette.testclient import TestClient

    from faststrap import add_bootstrap

    app = FastHTML()
    add_bootstrap(app, use_cdn=True)
    add_gsap(app, plugins=("ScrollTrigger",))
    hdrs = _hdrs_to_text(app)
    assert "https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/gsap.min.js" in hdrs
    assert "https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/ScrollTrigger.min.js" in hdrs
    assert "/static/js/faststrap-gsap.js" in hdrs
    response = TestClient(app).get("/static/js/faststrap-gsap.js")
    assert response.status_code == 200
    assert "window.FaststrapGsap" in response.text
