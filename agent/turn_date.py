"""Opt-in profile-local date context for chat-completions prefix caches."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import hermes_time
from hermes_constants import get_config_path

logger = logging.getLogger(__name__)
GUIDE = ("Conversation started: see session metadata. Use the most recent Hermes turn date "
         "for relative dates. Earlier dates are historical. Use a live clock for exact time.")


def enabled(agent: Any) -> bool:
    if getattr(agent, "api_mode", None) != "chat_completions" or getattr(agent, "_bot_chat_timeless_prompt", False):
        return False
    from hermes_cli.config_effective import load_user_config_effective

    try:
        config = load_user_config_effective(get_config_path())
    except (OSError, ValueError):
        logger.warning("Turn date configuration unavailable, retaining normal timestamp")
        return False
    section = config.get("agent") if isinstance(config, dict) else None
    return isinstance(section, dict) and section.get("turn_date_context") is True


def _date(at: float | None = None) -> str:
    try:
        tz = hermes_time.get_timezone()
        if at is None:
            local = hermes_time.now()
        elif tz is None:
            local = datetime.fromtimestamp(at).astimezone()
        else:
            local = datetime.fromtimestamp(at, tz)
        offset = hermes_time.safe_strftime(local, "%z")
        zone = getattr(local.tzinfo, "key", None) or local.tzname()
        weekday = hermes_time.safe_strftime(local, "%A")
        return f"{local.date().isoformat()} ({weekday}) {zone} UTC{offset[:3]}:{offset[3:]}"
    except (OSError, OverflowError, ValueError):
        logger.warning("Could not read the profile clock")
        return "unavailable, consult a live clock"


def _notice(value: str) -> str:
    return f"[Hermes turn date] {value}. Supersedes older date snapshots."


def admit(agent: Any, context: str, *, enabled: bool) -> str:
    """Use the frozen turn clock. Normal api_content persistence then owns retries and replay."""
    agent._turn_date_snapshot = _date(agent._current_turn_timestamp) if enabled else None
    if not agent._turn_date_snapshot:
        return context
    return "\n\n".join(filter(None, (context, _notice(agent._turn_date_snapshot))))


def on_tool_result(agent: Any, row: dict[str, Any]) -> None:
    """Attach a rollover to a *new* result before its first durable append."""
    prior = getattr(agent, "_turn_date_snapshot", None)
    if not isinstance(prior, str):
        return
    current = _date()
    if current == prior:
        return
    if isinstance(row["content"], str):
        row["content"] += "\n\n" + _notice(current)
    elif isinstance(row["content"], list):
        row["content"] = [*row["content"], {"type": "text", "text": _notice(current)}]
    else:
        return
    agent._turn_date_snapshot = current
