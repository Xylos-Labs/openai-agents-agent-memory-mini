import asyncio

from agents.memory import Session

from openai_agents_agent_memory_mini import AgentMemorySession


def run(coro):
    return asyncio.run(coro)


def test_roundtrip_and_limit(tmp_path):
    session = AgentMemorySession("conv-1", store=tmp_path / "memory.jsonl")
    items = [
        {"role": "user", "content": "My name is Umesh"},
        {"role": "assistant", "content": "Nice to meet you, Umesh"},
        {"role": "user", "content": "What is my name?"},
    ]
    run(session.add_items(items))
    assert run(session.get_items()) == items
    assert run(session.get_items(limit=2)) == items[-2:]


def test_session_isolation(tmp_path):
    store = tmp_path / "memory.jsonl"
    one = AgentMemorySession("one", store=store)
    two = AgentMemorySession("two", store=store)
    run(one.add_items([{"role": "user", "content": "secret one"}]))
    assert run(two.get_items()) == []
    assert len(run(one.get_items())) == 1


def test_pop_and_clear(tmp_path):
    session = AgentMemorySession("conv-2", store=tmp_path / "memory.jsonl")
    run(session.add_items([{"role": "user", "content": "first"}]))
    run(session.add_items([{"role": "assistant", "content": "second"}]))
    assert run(session.pop_item()) == {"role": "assistant", "content": "second"}
    run(session.clear_session())
    assert run(session.get_items()) == []
    assert run(session.pop_item()) is None


def test_protocol_and_structured_content(tmp_path):
    session = AgentMemorySession("conv-3", store=tmp_path / "memory.jsonl")
    assert isinstance(session, Session)
    item = {
        "role": "assistant",
        "content": [{"type": "output_text", "text": "structured hello"}],
    }
    run(session.add_items([item]))
    assert run(session.get_items()) == [item]
