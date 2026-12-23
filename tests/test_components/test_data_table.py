"""Tests for DataTable component."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from fasthtml.common import to_xml

from faststrap import DataTable


def test_from_query_preserves_projected_columns_and_server_page():
    sa = pytest.importorskip("sqlalchemy")
    from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

    class Base(DeclarativeBase):
        pass

    class Record(Base):
        __tablename__ = "fs_datatable_projection"
        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str]
        team: Mapped[str]

    engine = sa.create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                Record(name="Alice", team="North"),
                Record(name="Bob", team="South"),
                Record(name="Cara", team="North"),
            ]
        )
        session.commit()
        table = DataTable.from_query(
            sa.select(Record.name, Record.team),
            session=session,
            columns=["name", "team"],
            search_columns=["team"],
            search="North",
            page=2,
            per_page=1,
            searchable=True,
        )
        html = to_xml(table)
    assert "Cara" in html
    assert "Alice" not in html
    assert "North" in html


def test_from_query_rejects_unknown_query_search_column():
    sa = pytest.importorskip("sqlalchemy")
    from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

    class Base(DeclarativeBase):
        pass

    class Record(Base):
        __tablename__ = "fs_datatable_invalid_search"
        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str]

    engine = sa.create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session, pytest.raises(ValueError, match="search column"):
        DataTable.from_query(
            sa.select(Record), session=session, search="a", search_columns=["missing"]
        )


def test_data_table_polling_preserves_current_state():
    html = to_xml(
        DataTable(
            [{"name": "Alice"}],
            endpoint="/users?view=active",
            filters={"team": "ops"},
            searchable=True,
            search="alice",
            sort="name",
            direction="desc",
            sortable=True,
            pagination=True,
            page=3,
            per_page=10,
            poll_interval=15,
        )
    )
    assert 'hx-get="/users?view=active&amp;team=ops&amp;q=alice' in html
    assert "sort=name" in html
    assert "direction=desc" in html
    assert "page=3" in html
    assert "per_page=10" in html


def test_data_table_renders_sortable_headers_and_pagination():
    data = [
        {"name": "Alice", "age": 30},
        {"name": "Bob", "age": 25},
    ]

    table = DataTable(
        data,
        sortable=True,
        sort="name",
        direction="asc",
        pagination=True,
        page=1,
        per_page=1,
        total_rows=2,
        endpoint="/users",
    )
    html = to_xml(table)

    assert 'aria-sort="ascending"' in html
    assert "sort=name" in html
    assert "direction=desc" in html
    assert "page=2" in html


def test_data_table_search_input():
    data = [{"name": "Alice"}]
    table = DataTable(
        data,
        searchable=True,
        search="al",
        endpoint="/users",
    )
    html = to_xml(table)

    assert 'type="search"' in html
    assert 'name="q"' in html
    assert 'value="al"' in html


def test_data_table_local_sort_and_search_apply_to_rendered_rows():
    data = [
        {"name": "Bob", "team": "Operations"},
        {"name": "Alice", "team": "Engineering"},
    ]

    sorted_html = to_xml(DataTable(data, sortable=True, sort="name", direction="asc"))
    assert sorted_html.index("Alice") < sorted_html.index("Bob")

    filtered_html = to_xml(DataTable(data, searchable=True, search="oper"))
    assert "Bob" in filtered_html
    assert "Alice" not in filtered_html


def test_data_table_base_url_search_form_and_unsorted_aria_sort():
    html = to_xml(
        DataTable(
            [{"name": "Alice"}],
            sortable=True,
            searchable=True,
            base_url="/users",
            filters={"team": "ops"},
            pagination=True,
            per_page=10,
        )
    )

    assert 'method="get"' in html
    assert 'action="/users"' in html
    assert 'name="team"' in html
    assert 'value="ops"' in html
    assert 'name="page"' in html
    assert 'value="1"' in html
    assert 'aria-sort="' not in html


def test_data_table_include_index_tracks_paginated_slice():
    html = to_xml(
        DataTable(
            [{"name": "A"}, {"name": "B"}, {"name": "C"}],
            include_index=True,
            pagination=True,
            page=2,
            per_page=1,
        )
    )

    assert '<th scope="row">1</th>' in html
    assert '<th scope="row">0</th>' not in html


def test_data_table_export_params_helper():
    params = DataTable.export_params(
        sort="name",
        direction="desc",
        search="al",
        filters={"team": "ops", "active": True, "empty": None},
        include_pagination=True,
        page=2,
        per_page=50,
    )
    assert params["sort"] == "name"
    assert params["direction"] == "desc"
    assert params["q"] == "al"
    assert params["team"] == "ops"
    assert params["active"] == "true"
    assert "empty" not in params
    assert params["page"] == 2
    assert params["per_page"] == 50


def test_data_table_query_params_and_page_url_helpers():
    params = DataTable.query_params(
        sort="name",
        direction="asc",
        search="alice",
        filters={"team": "ops"},
        page=3,
        per_page=25,
    )
    assert params == {
        "team": "ops",
        "sort": "name",
        "direction": "asc",
        "q": "alice",
        "page": 3,
        "per_page": 25,
    }

    url = DataTable.page_url(
        "/users?view=active",
        page=2,
        per_page=10,
        sort="name",
        search="al",
        filters={"team": "ops"},
    )
    assert url == "/users?view=active&team=ops&sort=name&direction=asc&q=al&page=2&per_page=10"


def test_data_table_pagination_is_windowed_for_large_result_sets():
    data = [{"name": f"User {idx}"} for idx in range(10)]
    html = to_xml(
        DataTable(
            data,
            pagination=True,
            page=500,
            per_page=10,
            total_rows=10000,
            base_url="/users",
        )
    )

    assert html.count('class="page-item') < 20
    assert "page=1" in html
    assert "page=498" in html
    assert "page=500" in html
    assert "page=502" in html
    assert "page=1000" in html
    assert "..." in html


def test_data_table_auto_ids_are_unique_across_threads():
    data = [{"name": "Alice"}]

    def render_table(_: int) -> str:
        return to_xml(DataTable(data, searchable=True, pagination=True))

    with ThreadPoolExecutor(max_workers=8) as executor:
        rendered = list(executor.map(render_table, range(80)))

    ids = [html.split('id="', 1)[1].split('"', 1)[0] for html in rendered]
    assert len(ids) == len(set(ids))
