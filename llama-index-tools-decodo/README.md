# llama-index-tools-decodo

A [LlamaIndex](https://www.llamaindex.ai/) tool spec that wraps the [Decodo Web Data API](https://decodo.com), so an agent can scrape any URL and search the web.

Decodo handles JavaScript rendering, anti-bot measures, CAPTCHAs and proxy rotation, so your agent gets the page rather than a block screen.

Full guide: [help.decodo.com/docs/llamaindex](https://help.decodo.com/docs/llamaindex) · Source: [github.com/Decodo/llama_index](https://github.com/Decodo/llama_index)

## Installation

```bash
pip install llama-index-tools-decodo
```

Python 3.10+.

## Authentication

Copy your API key from the [Web Data API playground](https://dashboard.decodo.com/web-data/playground) and put it in `DECODO_API_TOKEN`:

```bash
export DECODO_API_TOKEN="your_api_key"
```

Then pass `auth_mode="token"`:

```python
spec = DecodoToolSpec(auth_mode="token")
```

> **Warning:** `auth_mode` defaults to `"basic"`, not `"token"`. Leave it out and your API key is sent as a basic authentication token, so every request fails with `Username invalid.`

| `auth_mode` | Header | Endpoint |
|---|---|---|
| `"basic"` (default) | `Authorization: Basic <token>` | `POST https://scraper-api.decodo.com/v2/scrape` |
| `"token"` | `Authorization: Bearer <token>` | `POST https://data.decodo.com/v1/scrape` |

Older plans only have a basic authentication token (base64 of `username:password`). Put that in `DECODO_API_TOKEN` and leave `auth_mode` out. A credential used in the wrong mode is rejected with a 401.

## Quick start

```bash
pip install llama-index-tools-decodo llama-index-llms-openai
export OPENAI_API_KEY="your_openai_key"
```

```python
import asyncio

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.llms.openai import OpenAI
from llama_index.tools.decodo import DecodoToolSpec

tools = DecodoToolSpec(auth_mode="token").to_tool_list()

agent = FunctionAgent(tools=tools, llm=OpenAI(model="gpt-5-mini"))


async def main() -> None:
    response = await agent.run(
        "Search Google for the 2025 NBA Finals, scrape the Wikipedia page about it "
        "and tell me who won."
    )
    print(response)


asyncio.run(main())
```

Any LLM that LlamaIndex supports works here, not just OpenAI.

## Tools

`to_tool_list()` gives the agent these tools:

| Tool | Purpose | Returns |
|---|---|---|
| `scrape_url(url)` | Scrape any URL | The page as Markdown |
| `search_web(query, num_results=10)` | Google Search | A list of results, each with `url`, `content` and `status_code` |
| `search_amazon(query, num_results=10)` | Amazon Search | A list of results, each with `url`, `content` and `status_code` |

The search tools return the results page as Markdown in `content`.

```python
spec = DecodoToolSpec(auth_mode="token")

content = spec.scrape_url("https://news.ycombinator.com")
results = spec.search_web("latest AI research papers", num_results=5)
```

> **Note:** `num_results` does not cap the results returned. A Google search always returns the full first page.

## Errors

Every tool raises `RuntimeError` on an HTTP error from the API. The search tools also raise it when Decodo returns no results or only failed ones (status `613`, "We were not able to scrape the target"), so the agent sees a retryable failure instead of reading an empty list as "no results".

## Configuration

| Argument | Default | Description |
|---|---|---|
| `api_token` | `DECODO_API_TOKEN` | API key, or a basic authentication token on older plans |
| `auth_mode` | `"basic"` | Set to `"token"` for an API key |
| `timeout` | `180.0` | HTTP timeout in seconds |

```python
spec = DecodoToolSpec(api_token="your_api_key", auth_mode="token", timeout=300.0)
```

## License

[MIT](https://github.com/Decodo/llama_index/blob/main/LICENSE) © Decodo
