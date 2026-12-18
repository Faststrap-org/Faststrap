"""DEMO-01: Flagship SaaS Product Story — From Request to Live Workspace."""

from __future__ import annotations

import sys
from pathlib import Path

from fasthtml.common import H1, H2, H3, Div, FastHTML, Footer, Nav, P, Span, Style, serve
from fasthtml.svg import Circle, Line, Rect, Svg
from fasthtml.svg import Path as SvgPath

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir() and str(_FASTSTRAP_MOTION_SRC) not in sys.path:
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Button,
    Card,
    Col,
    Container,
    Gsap,
    GsapTimeline,
    Label,
    MetricCard,
    PricingGroup,
    PricingTier,
    Row,
    Step,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, theme="indigo-night", mode="light")
add_gsap(app, plugins=("ScrollTrigger", "ScrollToPlugin", "SplitText"))

STYLES = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")


def _product_mockup_svg() -> Svg:
    """Authored offline-safe SVG product workspace illustration."""
    return Svg(
        Rect(x="8", y="8", width="544", height="264", rx="14", fill="#111827", stroke="#334155"),
        Rect(x="24", y="24", width="120", height="232", rx="8", fill="#1e293b"),
        Rect(x="160", y="24", width="376", height="44", rx="8", fill="#1e293b"),
        Rect(x="160", y="84", width="180", height="80", rx="8", fill="#1e293b"),
        Rect(x="356", y="84", width="180", height="80", rx="8", fill="#1e293b"),
        SvgPath(
            d="M 176 232 C 230 190, 290 218, 350 185 S 460 175, 520 190",
            stroke="#34d399",
            stroke_width="3",
            fill="none",
        ),
        Circle(cx="350", cy="185", r="5", fill="#6366f1"),
        Line(
            x1="40",
            y1="54",
            x2="124",
            y2="54",
            stroke="#6366f1",
            stroke_width="6",
            stroke_linecap="round",
        ),
        Line(
            x1="40",
            y1="80",
            x2="108",
            y2="80",
            stroke="#475569",
            stroke_width="4",
            stroke_linecap="round",
        ),
        Line(
            x1="40",
            y1="100",
            x2="116",
            y2="100",
            stroke="#475569",
            stroke_width="4",
            stroke_linecap="round",
        ),
        viewBox="0 0 560 280",
        cls="w-100 h-auto",
        role="img",
        aria_label="PulseCloud workspace telemetry preview",
    )


def _workspace_preview(region: str = "us-east-1", status: str = "Healthy") -> Div:
    return Div(
        Div(
            Span(f"Live Workspace • {region}", cls="fw-semibold"),
            Badge(status, variant="success"),
            cls="d-flex justify-content-between align-items-center mb-3",
        ),
        _product_mockup_svg(),
        id="workspace-panel",
        cls="workspace-frame p-4",
        **Gsap.fade_up_attrs(duration=0.4),
    )


@app.get("/workspace")
def switch_workspace(region: str = "eu-central-1"):
    """HTMX partial update replacing only the workspace preview without replaying page motion."""
    return _workspace_preview(region=region, status="Synced")


@app.get("/")
def home():
    return Div(
        Style(STYLES),
        Nav(
            Container(
                Div(
                    Span("PulseCloud", cls="fw-bold fs-4"),
                    Div(
                        Button("Features", variant="link", **Gsap.scroll_to("#features")),
                        Button("Chapters", variant="link", **Gsap.scroll_to("#chapters")),
                        Button("Pricing", variant="link", **Gsap.scroll_to("#pricing")),
                        Button("Start Free", variant="primary", **Gsap.magnetic(strength=0.25)),
                        cls="d-flex gap-2 align-items-center flex-wrap",
                    ),
                    cls="d-flex justify-content-between align-items-center py-3 flex-wrap gap-2",
                )
            ),
            cls="flagship-nav sticky-top",
        ),
        Container(
            Row(
                Col(
                    GsapTimeline(
                        Badge("Faststrap Motion v2", variant="primary", cls="mb-3 hero-badge"),
                        H1(
                            "From HTTP Request to Live Workspace",
                            cls="display-4 fw-bold mb-3 hero-title",
                            **Gsap.split_attrs(by="words", stagger=0.05),
                        ),
                        P(
                            "Server-rendered FastHTML + Bootstrap 5 choreographed with external CSP-safe GSAP 3.15.1 timelines.",
                            cls="lead text-secondary-emphasis mb-4 hero-sub",
                        ),
                        Div(
                            Button(
                                "Switch to EU Region (HTMX)",
                                variant="primary",
                                size="lg",
                                hx_get="/workspace?region=eu-central-1",
                                hx_target="#workspace-panel",
                                hx_swap="outerHTML",
                                **Gsap.magnetic(),
                            ),
                            Button(
                                "Explore Pricing",
                                variant="outline-dark",
                                size="lg",
                                **Gsap.scroll_to("#pricing"),
                            ),
                            cls="d-flex gap-3 flex-wrap hero-cta",
                        ),
                        steps=[
                            Label("open"),
                            Step(".hero-badge", "pop", duration=0.35, at="open"),
                            Step(".hero-sub", "fade-up", duration=0.45, at="open+=0.15"),
                            Step(".hero-cta", "fade-up", duration=0.45, at="open+=0.25"),
                        ],
                        timeline_id="saas-hero",
                    ),
                    lg=6,
                ),
                Col(_workspace_preview(), lg=6),
                cls="align-items-center g-4 flagship-hero",
            ),
            Row(
                Col(MetricCard("Deployments", "14,820", delta="+24%"), md=4),
                Col(MetricCard("Median LCP", "1.1s", delta="-320ms"), md=4),
                Col(MetricCard("Core + ST", "46 KB", delta="gzipped"), md=4),
                **Gsap.scroll_batch("> div", preset="fade-up", stagger=0.08),
                cls="g-3 my-4",
            ),
            Div(
                H2("Three Architectural Guarantees", id="chapters", cls="h3 fw-bold mb-4"),
                Div(
                    Div(
                        H3("1. Visible First HTML", cls="h5"),
                        P(
                            "Content renders immediately with JS off or reduced motion enabled.",
                            cls="text-secondary-emphasis mb-3",
                        ),
                        cls="chapter-rail",
                    ),
                    Div(
                        H3("2. Scoped Lifecycle", cls="h5"),
                        P(
                            "HTMX swaps cleanly revert and remount only the replaced region.",
                            cls="text-secondary-emphasis mb-3",
                        ),
                        cls="chapter-rail",
                    ),
                    Div(
                        H3("3. Strict CSP External Runtime", cls="h5"),
                        P(
                            "Zero eval() and zero inline executable scripts.",
                            cls="text-secondary-emphasis mb-0",
                        ),
                        cls="chapter-rail",
                    ),
                    cls="chapter-list",
                ),
                cls="my-5",
            ),
            H2("Built for Production Teams", id="features", cls="h3 fw-bold mt-5 mb-3"),
            Row(
                Col(
                    Div(
                        H3("CSP Safe", cls="h5"),
                        P(
                            "Served as /static/js/faststrap-gsap.js.",
                            cls="text-secondary-emphasis mb-0",
                        ),
                        cls="feature-tile p-4 h-100",
                    ),
                    md=4,
                ),
                Col(
                    Div(
                        H3("HTMX 2 & 4", cls="h5"),
                        P(
                            "Automatic outerHTML, OOB, and append support.",
                            cls="text-secondary-emphasis mb-0",
                        ),
                        cls="feature-tile p-4 h-100",
                    ),
                    md=4,
                ),
                Col(
                    Div(
                        H3("Accessible", cls="h5"),
                        P(
                            "Keyboard equivalents and live reduced-motion support.",
                            cls="text-secondary-emphasis mb-0",
                        ),
                        cls="feature-tile p-4 h-100",
                    ),
                    md=4,
                ),
                cls="g-3",
            ),
            Div(
                Div(
                    Span(
                        "Trusted Engineering Teams (Q-05 Pauseable Marquee)",
                        cls="small text-secondary-emphasis",
                    ),
                    Div(
                        Button(
                            "Pause",
                            variant="outline-secondary",
                            size="sm",
                            **Gsap.control_attrs("logo-marquee", "pause"),
                        ),
                        Button(
                            "Resume",
                            variant="outline-secondary",
                            size="sm",
                            cls="ms-2",
                            **Gsap.control_attrs("logo-marquee", "play"),
                        ),
                    ),
                    cls="d-flex justify-content-between align-items-center mb-2",
                ),
                GsapTimeline(
                    Div(
                        Span("Acme Systems", cls="badge text-bg-secondary me-3"),
                        Span("Northstar Labs", cls="badge text-bg-secondary me-3"),
                        Span("Vertex Cloud", cls="badge text-bg-secondary me-3"),
                        Span("Kinetix AI", cls="badge text-bg-secondary me-3"),
                        cls="marquee-track d-flex gap-3 py-3",
                    ),
                    steps=[
                        Step(
                            ".marquee-track",
                            method="to",
                            vars={"x": -120},
                            duration=8.0,
                            ease="none",
                        )
                    ],
                    repeat=-1,
                    yoyo=True,
                    timeline_id="logo-marquee",
                    cls="marquee-viewport",
                ),
                cls="my-5",
            ),
            Div(
                H2("Testimonials", cls="h3 fw-bold mb-3"),
                Row(
                    Col(
                        Card(
                            "“We cut 400 lines of glue JS.” — Maya R., Staff Engineer",
                            cls="p-3 h-100",
                        ),
                        md=6,
                    ),
                    Col(
                        Card(
                            "“Zero HTMX flicker across 50+ partial routes.” — Daniel K., Lead Dev",
                            cls="p-3 h-100",
                        ),
                        md=6,
                    ),
                    **Gsap.scroll_batch("> div", preset="fade-up", stagger=0.1),
                    cls="g-3 mb-5",
                ),
                H2("Simple Pricing", id="pricing", cls="h3 fw-bold mt-4 mb-3"),
                PricingGroup(
                    PricingTier(
                        "Starter",
                        0,
                        period="month",
                        features=["Core components", "Zero-JS fallback"],
                        button_text="Start free",
                    ),
                    PricingTier(
                        "Pro",
                        29,
                        period="month",
                        features=["Full Motion suite", "Priority support"],
                        highlighted=True,
                        button_text="Choose Pro",
                    ),
                    PricingTier(
                        "Enterprise",
                        99,
                        period="month",
                        features=["Custom themes", "SLA"],
                        button_text="Contact sales",
                    ),
                ),
                **Gsap.on_scroll("fade-up"),
            ),
            Footer(
                P(
                    "PulseCloud — Built with Faststrap Motion",
                    cls="text-secondary-emphasis text-center py-5 mb-0",
                )
            ),
        ),
    )


if __name__ == "__main__":
    serve()
