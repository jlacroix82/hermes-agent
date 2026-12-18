"""Clock rollover at the first newly persisted tool result."""
from datetime import datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest


@pytest.mark.parametrize("month,day,start,end", [(3, 8, "-05:00", "-04:00"), (11, 1, "-04:00", "-05:00")])
def test_offset_rollover_appends_once_on_new_tool_row(monkeypatch, month, day, start, end):
    import hermes_time
    from agent import turn_date

    zone = ZoneInfo("America/New_York")
    monkeypatch.setattr(hermes_time, "get_timezone", lambda: zone)
    agent = SimpleNamespace(_current_turn_timestamp=datetime(2026, month, day, 0, tzinfo=zone).timestamp())
    monkeypatch.setattr(hermes_time, "now", lambda: datetime(2026, month, day, 4, tzinfo=zone))
    current = turn_date.admit(agent, "plugin", enabled=True)
    assert current.startswith("plugin") and start in current
    image = {"type": "image_url", "image_url": {"url": "example"}}
    row = {"content": [image]}
    turn_date.on_tool_result(agent, row)
    assert row["content"][0] == image
    assert end in row["content"][1]["text"]
    repeated = {"content": "second"}
    turn_date.on_tool_result(agent, repeated)
    assert repeated == {"content": "second"}
    assert turn_date.admit(agent, "plugin", enabled=False) == "plugin"
    turn_date.on_tool_result(agent, repeated)
    assert repeated == {"content": "second"}


def test_clock_error_and_profile_isolation(monkeypatch):
    import hermes_time
    from agent import turn_date

    agent = SimpleNamespace(_current_turn_timestamp=1797652800.0)
    monkeypatch.setattr(hermes_time, "get_timezone", lambda: ZoneInfo("America/New_York"))
    local = turn_date.admit(agent, "hello", enabled=True)
    monkeypatch.setattr(hermes_time, "get_timezone", lambda: ZoneInfo("Asia/Shanghai"))
    east = turn_date.admit(agent, "hello", enabled=True)
    assert "America/New_York" in local and "Asia/Shanghai" in east
    assert local.split("] ")[1][:10] != east.split("] ")[1][:10]
    agent._current_turn_timestamp = float("inf")
    assert "unavailable" in turn_date.admit(agent, "", enabled=True)
