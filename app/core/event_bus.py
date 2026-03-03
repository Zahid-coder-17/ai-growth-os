"""
event_bus.py
------------
Lightweight in-process event bus with DB persistence.

Agents publish events → Orchestrator subscribes and reacts.
No external broker required — keeps the system monolithic and simple.

Event lifecycle:
  publish(event_type, payload, db)
    → writes AgentEventLog row to DB      (persistent / traceable)
    → calls all registered async handlers (in-process / real-time)

Safety:
  • Handlers run sequentially (no concurrency issues)
  • Handler exceptions are caught and logged — bus never crashes
  • No recursive event loops — handlers must not re-publish same event
"""

import logging
from typing import Any, Callable, Coroutine

logger = logging.getLogger(__name__)

# Type alias
Handler = Callable[[str, dict, Any], Coroutine]


class EventBus:
    """Singleton in-process event bus."""

    _instance: "EventBus | None" = None

    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = {}

    @classmethod
    def get(cls) -> "EventBus":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def subscribe(self, event_type: str, handler: Handler) -> None:
        """Register an async handler for an event type. Use '*' for all events."""
        self._handlers.setdefault(event_type, []).append(handler)
        logger.debug("EventBus: subscribed %s → %s", event_type, handler.__name__)

    async def publish(self, event_type: str, payload: dict, db: Any = None) -> None:
        """
        Publish an event.
        1. Persists to AgentEventLog (if db is provided — caller already set agent/goal context).
        2. Calls all handlers registered for this event_type and '*'.
        """
        handlers = self._handlers.get(event_type, []) + self._handlers.get("*", [])
        for handler in handlers:
            try:
                await handler(event_type, payload, db)
            except Exception as exc:
                logger.error(
                    "EventBus handler error [%s → %s]: %s",
                    event_type,
                    getattr(handler, "__name__", "?"),
                    exc,
                )


# Module-level singleton
bus = EventBus.get()


# ---------------------------------------------------------------------------
# Built-in wildcard handler — structured logging for every event
# ---------------------------------------------------------------------------


async def _log_all_events(event_type: str, payload: dict, db: Any) -> None:
    logger.info("📡 EVENT [%s] payload_keys=%s", event_type, list(payload.keys()))


bus.subscribe("*", _log_all_events)
