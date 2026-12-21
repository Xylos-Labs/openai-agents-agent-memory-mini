# openai-agents-agent-memory-mini

Created by Umesh Tharuka Malaviarachchi at Xylos Labs.

OpenAI Agents SDK session backend backed by
[agent-memory-mini](https://github.com/Xylos-Labs/agent-memory-mini):
local-first conversation history in a plain JSONL file, no server, no API key
for storage. History stays readable and searchable with the `agent-memory`
CLI.

## Install

```bash
pip install openai-agents-agent-memory-mini
```

## Usage

```python
from agents import Agent, Runner
from openai_agents_agent_memory_mini import AgentMemorySession

agent = Agent(name="Assistant", instructions="Reply very concisely.")
session = AgentMemorySession("conversation_123")

result = await Runner.run(agent, "My name is Umesh.", session=session)
result = await Runner.run(agent, "What is my name?", session=session)
```

By default history is stored in the agent-memory-mini store
(`.agent-memory/memory.jsonl`, or `AGENT_MEMORY_STORE`). Pass `store=` to use
a specific file:

```python
session = AgentMemorySession("conversation_123", store="memory.jsonl")
```

Session operations work as documented in the Agents SDK: `get_items`,
`add_items`, `pop_item` (undo the last item), and `clear_session`. Items
roundtrip exactly; each item is also saved as a readable note tagged
`openai-agents`, so `agent-memory recall` can search past conversations.

## License

MIT. Created by Umesh Tharuka Malaviarachchi at Xylos Labs.
