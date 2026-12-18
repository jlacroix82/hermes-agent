"""Prompt-cache prefix contract on caching routes, through a real AIAgent and a recording fake provider.

Provider prompt caches key on the request content up to each ``cache_control`` breakpoint, so every
request in a session must re-send the previous request's content unchanged and only append; a
request that rewrites earlier content re-bills the whole prefix. Marker placement is NOT part of the
key: the rolling breakpoint window moves every request, and a single text part with a marker is
the same content as the plain string it decorates (production telemetry: plain sessions reuse the
full previous prefix on 99.5% of consecutive calls). Splitting one string into several parts is a
content change.

The cells run the OpenAI-wire envelope layout (OpenRouter / Nous Portal / custom relays) and were
chosen from per-call cache telemetry (``agent.log`` ``cache=R/T write=W``): consecutive
calls in one session reuse the whole previous prefix except where these cells say otherwise.

Regression pinned here (#133715): a skill turn's first user message must go out as the same
[scaffold, tail] parts on every request, marked or not. It used to be split only while it sat inside
the last-N marker window (#81867), then re-sent as a plain string once the tool round pushed it out,
so request 3 re-wrote the whole skill body — the ~20k-token re-write seen on call 2 of skill-invoked
sessions.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pytest

from tests.e2e.core.history._helpers import NO_BACKGROUND_REVIEW, OFFLINE_CONFIG, canon, prefix_breaks
from tests.fakes.fake_llm_provider import FakeLLMServer, Text, ToolCall, write_hermes_home

SKILL_BODY = "Follow these steps carefully. " * 300


def _cache_content(value: Any) -> Any:
    """What the cache keys on: markers dropped, a lone text part folded back to its string."""
    if isinstance(value, list):
        value = [_cache_content(v) for v in value]
        if len(value) == 1 and isinstance(value[0], dict) and set(value[0]) == {"type", "text"}:
            return value[0]["text"]
        return value
    if isinstance(value, dict):
        return {k: _cache_content(v) for k, v in value.items() if k != "cache_control"}
    return value


def _prefix_breaks(requests: list[dict[str, Any]]) -> list[tuple[int, str]]:
    """``prefix_breaks`` over what the cache keys on, after asserting every request carried markers."""
    unmarked = [i for i, r in enumerate(requests) if "cache_control" not in canon(r)]
    assert not unmarked, f"caching route sent requests without cache_control markers: {unmarked}"
    return prefix_breaks([_cache_content(r) for r in requests])


@pytest.fixture
def caching_route():
    """A custom OpenAI-wire relay declared ``prompt_caching: true`` -> envelope cache layout."""
    home = Path(os.environ["HERMES_HOME"])
    skill = home / "skills" / "demo"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(f"---\nname: demo\ndescription: Demo skill.\n---\n\n# Demo\n\n{SKILL_BODY}\n")
    srv = FakeLLMServer([]).__enter__()
    route = (f"custom_providers:\n  - name: cacherelay\n    base_url: {srv.base_url}\n    api_key: sk-fake-e2e\n"
             "    models:\n      fake-model:\n        prompt_caching: true\n")
    write_hermes_home(home, srv.base_url, extra_config=OFFLINE_CONFIG + NO_BACKGROUND_REVIEW + route)
    yield srv, home
    srv.__exit__(None, None, None)


def _agent(srv, home):
    from hermes_state import SessionDB
    from run_agent import AIAgent

    agent = AIAgent(provider="custom:cacherelay", base_url=srv.base_url, api_key="sk-fake-e2e", model="fake-model",
                    session_db=SessionDB(db_path=home / "state.db"), session_id="cache-contract", quiet_mode=True,
                    platform="cli")
    assert (agent._use_prompt_caching, agent._use_native_cache_layout) == (True, False)
    return agent


def test_tool_rounds_and_follow_up_turns_only_append(caching_route):
    srv, home = caching_route
    srv.push(ToolCall("terminal", {"command": "echo one"}), ToolCall("terminal", {"command": "echo two"}),
             Text("first done"), ToolCall("terminal", {"command": "echo three"}), Text("second done"))
    agent = _agent(srv, home)
    history: list[dict[str, Any]] = []
    for text in ("run two commands", "and one more"):
        history = agent.run_conversation(text, conversation_history=history, task_id="t")["messages"]
    agent.close()
    main = srv.main_requests()
    assert len(main) == 5
    assert not _prefix_breaks(main), _prefix_breaks(main)


def test_skill_turn_keeps_its_scaffold_bytes_across_the_tool_loop(caching_route):
    from agent.skill_commands import build_skill_invocation_message, scan_skill_commands

    srv, home = caching_route
    srv.push(ToolCall("terminal", {"command": "echo one"}), ToolCall("terminal", {"command": "echo two"}),
             Text("done"))
    scan_skill_commands()
    message = build_skill_invocation_message("/demo", "do the thing", task_id="t")
    assert message and SKILL_BODY.strip() in message
    agent = _agent(srv, home)
    agent.run_conversation(message, conversation_history=[], task_id="t")
    agent.close()
    main = srv.main_requests()
    assert len(main) == 3
    assert not _prefix_breaks(main), f"skill scaffold re-sent with different bytes: {_prefix_breaks(main)}"


def test_runtime_date_follows_the_project_and_survives_replay(caching_route, monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo

    import agent.turn_context as context
    import hermes_time
    import hermes_yaml as yaml

    srv, home = caching_route
    cfg = home / "config.yaml"
    settings = yaml.safe_load(cfg.read_text(encoding="utf-8"))
    settings.setdefault("agent", {})["turn_date_context"] = True
    cfg.write_text(yaml.safe_dump(settings), encoding="utf-8")
    zone = ZoneInfo("America/New_York")
    monkeypatch.setattr(hermes_time, "get_timezone", lambda: zone)
    clock = [datetime(2026, 12, 18, 23, 59, tzinfo=zone)]
    monkeypatch.setattr(hermes_time, "now", lambda: clock[0])
    original = context._reset_per_turn_agent_state

    def admit(agent, *args, **kwargs):
        value = original(agent, *args, **kwargs)
        agent._current_turn_timestamp = clock[0].timestamp()
        return value

    monkeypatch.setattr(context, "_reset_per_turn_agent_state", admit)
    srv.push(ToolCall("terminal", {"command": "echo recorded"}), Text("first"), Text("second"))
    agent = _agent(srv, home)
    try:
        project = "stable project material " * 500
        before = agent._build_system_prompt(None)
        history = agent.run_conversation(project, conversation_history=[], task_id="t")["messages"]
        clock[0] = datetime(2026, 12, 19, 0, 1, tzinfo=zone)
        after = agent._build_system_prompt(None)
        agent.run_conversation("today?", conversation_history=history, task_id="t")
        assert before == after
        requests = srv.main_requests()
        assert len(requests) == 3
        assert not _prefix_breaks(requests)
        for req in requests:
            wire = str(req["messages"])
            assert wire.index("stable project material") < wire.index("2026-12-18")
            assert wire.count("[Hermes turn date] 2026-12-18") == 1
        assert "[Hermes turn date] 2026-12-19" in str(requests[-1]["messages"][-1])
        assert "America/New_York" in str(requests[-1]["messages"][-1])
        assert "-05:00" in str(requests[-1]["messages"][-1])
    finally:
        agent.close()
