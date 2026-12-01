"""Tests for FormBuilder.from_pydantic()."""

from __future__ import annotations

from enum import Enum
from typing import Literal

import pytest
from fasthtml.common import to_xml

from faststrap import FormBuilder

pydantic = pytest.importorskip("pydantic")
BaseModel = pydantic.BaseModel


class Role(Enum):
    USER = "user"
    ADMIN = "admin"


class SampleUserForm(BaseModel):
    username: str
    age: int = 25
    score: float = 0.5
    active: bool = True
    plan: Literal["free", "pro"] = "pro"
    role: Role = Role.USER
    bio: str | None = None


def test_form_builder_from_pydantic_renders_all_supported_field_types() -> None:
    form = FormBuilder.from_pydantic(
        SampleUserForm,
        action="/users",
        method="post",
        submit_label="Save User",
        hx_post="/users",
        hx_target="#result",
    )
    html = to_xml(form)
    assert 'action="/users"' in html
    assert 'hx-post="/users"' in html
    assert 'hx-target="#result"' in html
    assert 'name="username"' in html
    assert 'type="number"' in html
    assert 'step="any"' in html
    assert 'type="checkbox"' in html
    assert 'name="plan"' in html
    assert 'value="pro"' in html
    assert 'name="role"' in html
    assert "Save User" in html


def test_form_builder_include_and_exclude_filtering() -> None:
    html = to_xml(
        FormBuilder.from_pydantic(
            SampleUserForm,
            include=["username", "plan"],
            exclude=["plan"],
        )
    )
    assert 'name="username"' in html
    assert 'name="plan"' not in html
    assert 'name="age"' not in html


def test_form_builder_rejects_non_pydantic_models() -> None:
    class PlainClass:
        pass

    with pytest.raises(TypeError, match="Pydantic BaseModel"):
        FormBuilder.from_pydantic(PlainClass)
