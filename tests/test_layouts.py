"""Tests for AuthLayout, DashboardLayout, and LandingLayout."""

from __future__ import annotations

from fasthtml.common import H1, A, Div, Span, to_xml

from faststrap import AuthLayout, Button, DashboardLayout, Input, LandingLayout, Navbar


def test_auth_layout_with_logo_and_footer_link() -> None:
    html = to_xml(
        AuthLayout(
            Input("email", input_type="email"),
            Button("Sign In", type="submit"),
            title="Welcome Back",
            subtitle="Sign in to continue",
            logo="/assets/logo.png",
            brand_name="Acme",
            action="/login",
            footer_text="New here?",
            footer_link="/register",
            footer_link_text="Create account",
            id="auth-page",
        )
    )
    assert 'id="auth-page"' in html
    assert 'src="/assets/logo.png"' in html
    assert 'alt="Acme"' in html
    assert "Welcome Back" in html
    assert "Sign in to continue" in html
    assert 'action="/login"' in html
    assert 'href="/register"' in html
    assert "Create account" in html


def test_auth_layout_brand_name_fallback_without_logo() -> None:
    html = to_xml(AuthLayout(Input("user"), brand_name="FastLab"))
    assert "FastLab" in html
    assert "<img " not in html


def test_dashboard_layout_renders_sidebar_user_and_footer() -> None:
    html = to_xml(
        DashboardLayout(
            H1("Overview"),
            title="Ops Console",
            sidebar_items=[A("Home", href="/", cls="nav-link active")],
            user=Span("Ada Lovelace"),
            footer="v0.10.2",
            sidebar_width="280px",
            theme="dark",
            id="ops-shell",
        )
    )
    assert 'id="ops-shell"' in html
    assert "dashboard-layout" in html
    assert "Ops Console" in html
    assert "width: 280px;" in html
    assert "bg-dark" in html
    assert "Ada Lovelace" in html
    assert "v0.10.2" in html
    assert "Overview" in html


def test_landing_layout_renders_navbar_content_and_footer() -> None:
    html = to_xml(
        LandingLayout(
            Div("Hero Section"),
            navbar=Navbar(brand="Faststrap"),
            footer=Div("Copyright 2026"),
            fluid=True,
            id="landing-root",
        )
    )
    assert 'id="landing-root"' in html
    assert "landing-layout" in html
    assert "Faststrap" in html
    assert "Hero Section" in html
    assert "container-fluid" in html
    assert "Copyright 2026" in html
