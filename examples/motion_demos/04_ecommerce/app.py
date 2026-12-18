"""DEMO-04: Modern E-Commerce Product Page with Flip & Magnetic CTA."""

# Prefer this checkout when examples are launched from a machine with an older
# Faststrap already present on PYTHONPATH.
import sys
from pathlib import Path

from fasthtml.common import (
    H1,
    H4,
    Div,
    FastHTML,
    P,
    Span,
    serve,
)  # noqa: I001 -- checkout path bootstrap intentionally splits imports

_FASTSTRAP_MOTION_SRC = Path(__file__).resolve().parents[3] / "src"
if _FASTSTRAP_MOTION_SRC.is_dir():
    sys.path.insert(0, str(_FASTSTRAP_MOTION_SRC))

from faststrap import (  # noqa: E402
    Badge,
    Button,
    Card,
    Col,
    Container,
    Gsap,
    Row,
    add_bootstrap,
    add_gsap,
)

app = FastHTML()
add_bootstrap(app, mode="light")
add_gsap(app, plugins=("Flip",))

_cart = 0


@app.get("/")
def home():
    return Container(
        Row(
            Col(
                Card(
                    Div("Minimalist Chronograph", cls="p-5 text-center bg-body-tertiary rounded"),
                    **Gsap.fade_up_attrs(),
                ),
                md=6,
            ),
            Col(
                Badge("In Stock", variant="success", cls="mb-2"),
                H1("Chronos 38mm", cls="fw-bold"),
                P("$249.00", cls="fs-4 fw-semibold text-primary"),
                P("Sapphire crystal, brushed steel case, 5 ATM.", cls="text-muted"),
                Div(
                    Button(
                        "Add to Cart",
                        variant="primary",
                        hx_post="/cart/add",
                        hx_target="#cart-badge",
                        hx_swap="outerHTML",
                        **Gsap.magnetic(),
                    ),
                    Span("Cart: 0", id="cart-badge", cls="badge text-bg-dark fs-6 ms-2"),
                    cls="d-flex align-items-center mt-3",
                ),
                md=6,
            ),
            cls="g-4 py-5",
        ),
        H4("Related Products", cls="mb-3"),
        Row(
            Col(Card("Leather Strap — $49", cls="p-3"), md=4),
            Col(Card("Travel Case — $39", cls="p-3"), md=4),
            Col(Card("Mesh Bracelet — $69", cls="p-3"), md=4),
            **Gsap.stagger_attrs("pop", stagger=0.08),
            cls="g-3",
        ),
    )


@app.post("/cart/add")
def add_to_cart():
    global _cart
    _cart += 1
    return Span(
        f"Cart: {_cart}", id="cart-badge", cls="badge text-bg-success fs-6 ms-2", **Gsap.pop_attrs()
    )


if __name__ == "__main__":
    serve()
