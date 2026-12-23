"""Tests for PageMeta helper."""

import warnings

from faststrap import PageMeta


def test_page_meta_generates_core_tags():
    tags = PageMeta(
        title="My Page",
        description="Desc",
        canonical="https://example.com/page",
        image="https://example.com/og.png",
    )
    html = "".join(str(t) for t in tags)
    assert "<title>My Page</title>" in html
    assert 'name="description"' in html
    assert 'rel="canonical"' in html
    assert 'property="og:image"' in html


def test_page_meta_dedupes_canonical():
    tags = PageMeta(url="https://a.com", canonical="https://b.com")
    html = "".join(str(t) for t in tags)
    assert html.count('rel="canonical"') == 1


def test_page_meta_does_not_emit_deprecation_warning():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        PageMeta(title="My Page", type="article")
    assert not any(issubclass(w.category, DeprecationWarning) for w in caught)


def test_page_meta_omits_empty_canonical():
    tags = PageMeta(title="My Page")
    html = "".join(str(t) for t in tags)
    assert 'rel="canonical"' not in html


def test_page_meta_accepts_seo_named_og_type_alias():
    from faststrap import SEO

    direct = "".join(str(tag) for tag in SEO(og_type="article", title="Article"))
    composed = "".join(str(tag) for tag in PageMeta(title="Article", og_type="article"))
    assert 'property="og:type" content="article"' in direct
    assert 'property="og:type" content="article"' in composed
