"""
Decodo + LlamaIndex agent example
=================================

Builds a LlamaIndex agent backed by the Decodo Web Data API. The agent can
browse live URLs and run web searches to answer questions.

Prerequisites
-------------
pip install llama-index-tools-decodo llama-index-llms-openai

Environment variables
---------------------
DECODO_API_TOKEN : your Decodo Web Data API key. On an older plan this is a
                   basic authentication token instead, and you pass
                   auth_mode="basic" (the default) below.
OPENAI_API_KEY   : your OpenAI API key, used for the LLM.

Run
---
python examples/agent_example.py
"""

import asyncio

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.openai import OpenAI
from llama_index.tools.decodo import DecodoToolSpec

# ---------------------------------------------------------------------------
# 1. Build the Decodo tool spec and convert it to LlamaIndex tools
#    auth_mode="token" is required for a Web Data API key. Without it the key
#    is sent as a basic authentication token and every request fails with
#    "Username invalid."
# ---------------------------------------------------------------------------

spec = DecodoToolSpec(auth_mode="token")  # reads DECODO_API_TOKEN from the environment
tools = spec.to_tool_list()

print("Registered tools:")
for tool in tools:
    print(f"  - {tool.metadata.name}: {tool.metadata.description[:80]}...")

# ---------------------------------------------------------------------------
# 2. Create the agent. Any LLM that LlamaIndex supports works here.
# ---------------------------------------------------------------------------

agent = FunctionAgent(tools=tools, llm=OpenAI(model="gpt-5-mini"))

# ---------------------------------------------------------------------------
# 3. Run a few example queries
# ---------------------------------------------------------------------------

QUERIES = [
    "What are the top stories on Hacker News right now? Summarise the top 3.",
    "Search Google for the 2025 NBA Finals, scrape the Wikipedia page about it "
    "and tell me who won.",
    "Go to https://docs.python.org/3/library/asyncio.html and give me a "
    "one-paragraph summary of what asyncio does.",
]


async def main() -> None:
    for query in QUERIES:
        print("\n" + "=" * 70)
        print(f"QUERY: {query}")
        print("=" * 70)
        response = await agent.run(query)
        print(f"\nANSWER:\n{response}")


asyncio.run(main())
