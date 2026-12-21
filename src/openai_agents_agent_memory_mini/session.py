"""OpenAI Agents SDK session backend backed by agent-memory-mini.

Created by Umesh Tharuka Malaviarachchi at Xylos Labs.

Each conversation item is stored as a note in the local agent-memory-mini
JSONL store. The note text is a readable rendering (so the agent-memory CLI
can recall it), and the exact item is kept in the note's ``openai_item``
field for a lossless roundtrip.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from agent_memory import Memory, store as store_mod
from agents.memory import SessionSettings

TAG = "openai-agents"


def _readable(item: dict[str, Any]) -> str:
    role = item.get("role") or item.get("type") or "item"
    content = item.get("content")
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        parts = [
            str(part.get("text", ""))
            for part in content
            if isinstance(part, dict) and part.get("text")
        ]
        text = " ".join(parts)
    else:
        text = ""
    if not text:
        text = json.dumps(item, default=str)[:500]
    return f"{role}: {text}"


class AgentMemorySession:
    """Session protocol implementation using agent-memory-mini.

    Usage:
        from agents import Agent, Runner
        from openai_agents_agent_memory_mini import AgentMemorySession

        session = AgentMemorySession("conversation_123")
        result = await Runner.run(agent, "Hello", session=session)
    """

    def __init__(
        self,
        session_id: str,
        store: str | Path | None = None,
        session_settings: SessionSettings | None = None,
    ) -> None:
        self.session_id = session_id
        self.session_settings = session_settings
        self._memory = Memory(Path(store) if store else None, session=session_id)
        self._store_path = self._memory.store_path

    def _records(self) -> list[dict[str, Any]]:
        if not Path(self._store_path).exists():
            return []
        return [
            record
            for record in store_mod.load_all(self._store_path)
            if record.get("session") == self.session_id and "openai_item" in record
        ]

    async def get_items(self, limit: int | None = None) -> list[Any]:
        records = self._records()
        if limit is not None:
            records = records[-limit:] if limit > 0 else []
        return [record["openai_item"] for record in records]

    async def add_items(self, items: list[Any]) -> None:
        for item in items:
            item_dict = dict(item)
            store_mod.append(
                self._store_path,
                _readable(item_dict),
                tags=[TAG],
                session=self.session_id,
                extra={"openai_item": item_dict},
            )

    async def pop_item(self) -> Any | None:
        records = self._records()
        if not records:
            return None
        last = records[-1]
        store_mod.delete(self._store_path, last["id"])
        return last["openai_item"]

    async def clear_session(self) -> None:
        if Path(self._store_path).exists():
            store_mod.delete_by_session(self._store_path, self.session_id)
