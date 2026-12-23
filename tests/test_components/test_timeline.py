from fasthtml.common import to_xml

from faststrap import TimelineItem


def test_timeline_item_uses_machine_readable_time_when_datetime_is_given() -> None:
    markup = to_xml(
        TimelineItem(
            "Created",
            time="09:15",
            datetime="2026-12-23T09:15:00+01:00",
        )
    )

    assert '<time datetime="2026-12-23T09:15:00+01:00"' in markup
    assert ">09:15</time>" in markup


def test_timeline_item_keeps_relative_time_as_plain_text() -> None:
    markup = to_xml(TimelineItem("Created", time="Today"))

    assert "Today" in markup
    assert "<time" not in markup
