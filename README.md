# Decodo for LlamaIndex

[LlamaIndex](https://www.llamaindex.ai/) integration for the [Decodo Web Data API](https://decodo.com). Load live web pages and search results into your RAG pipelines, or give LlamaIndex agents real-time browsing.

Full guide: [**help.decodo.com/docs/llamaindex**](https://help.decodo.com/docs/llamaindex)

## What's in the box

Two Python packages:

| Package | Component | What it does |
|---|---|---|
| `llama-index-readers-decodo` | `DecodoWebReader` | Scrapes URLs into `Document` objects |
| `llama-index-readers-decodo` | `DecodoSearchReader` | Runs a Google or Amazon search and returns it as a `Document` |
| `llama-index-tools-decodo` | `DecodoToolSpec` | Scrape and search tools for LlamaIndex agents |

Decodo handles JavaScript rendering, anti-bot measures, CAPTCHAs and proxy rotation, so your pipeline gets the page rather than a block screen.

## Requirements

- Python 3.10+
- A Decodo [Web Data API plan](https://dashboard.decodo.com/web-data/pricing)

## Installation

```bash
pip install llama-index-readers-decodo llama-index-tools-decodo
```

The examples below also use OpenAI through LlamaIndex:

```bash
pip install llama-index-llms-openai llama-index-embeddings-openai
```

## Authentication

Copy your API key from the [Web Data API playground](https://dashboard.decodo.com/web-data/playground) and put it in `DECODO_API_TOKEN`:

```bash
export DECODO_API_TOKEN="your_api_key"
```

Then pass `auth_mode="token"` to every class you create:

```python
reader = DecodoWebReader(auth_mode="token")
```

> [!WARNING]
> `auth_mode` defaults to `"basic"`, not `"token"`. Leave it out and your API key is sent as a basic authentication token, so every request fails with `Username invalid.`

Older plans only have a basic authentication token (base64 of `username:password`). Put that in `DECODO_API_TOKEN` and leave `auth_mode` out, since `"basic"` is the default. You can also pass the credential directly with `api_token=` instead of using the environment variable.

## Scrape pages into a RAG index

`DecodoWebReader` scrapes each URL and returns it as a `Document` whose text is Markdown.

```python
from llama_index.core import VectorStoreIndex
from llama_index.readers.decodo import DecodoWebReader

reader = DecodoWebReader(auth_mode="token")  # reads DECODO_API_TOKEN from the environment
documents = reader.load_data(
    [
        "https://quotes.toscrape.com",
        "https://quotes.toscrape.com/page/2/",
    ]
)

# Drop pages that failed to scrape before indexing them
documents = [doc for doc in documents if "error" not in doc.metadata]

index = VectorStoreIndex.from_documents(documents)
query_engine = index.as_query_engine()

print(query_engine.query("Which quotes are about books or reading?"))
```

Each `Document` carries `url`, `source` and `status_code` in its metadata. URLs are scraped one at a time, in order.

> [!WARNING]
> A URL that fails to scrape does not raise by default. It still returns a `Document`, with the error message as its **text** (`[Decodo scrape error] ...`) and an `error` key in its metadata. Filter those out, as above, or the error text gets embedded alongside your pages. Pass `continue_on_error=False` to raise on the first failure instead.

See [`examples/rag_pipeline.ipynb`](examples/rag_pipeline.ipynb) for a full walkthrough.

## Load search results

`DecodoSearchReader` runs a search and returns the results page as Markdown.

```python
from llama_index.readers.decodo import DecodoSearchReader

reader = DecodoSearchReader(auth_mode="token")
documents = reader.load_data("wireless keyboard", engine="amazon")
```

| Argument | Default | Description |
|---|---|---|
| `query` | required | Search query |
| `engine` | `"google"` | `"google"` calls the `google_search` target, `"amazon"` calls `amazon_search` |
| `num_results` | `10` | Sent to the API as `limit` |

Each search returns **one** `Document` holding the whole results page, not one `Document` per result. Its metadata has `query`, `engine`, `target`, `url`, `source` and `status_code`. A failed search raises `RuntimeError`.

> [!NOTE]
> `num_results` does not cap the results returned. A Google search always returns the full first page.

## Agent tools

`DecodoToolSpec` gives a LlamaIndex agent tools to scrape and search the web.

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

| Tool | Purpose | Returns |
|---|---|---|
| `scrape_url(url)` | Scrape any URL | The page as Markdown |
| `search_web(query, num_results=10)` | Google Search | A list of results, each with `url`, `content` and `status_code` |
| `search_amazon(query, num_results=10)` | Amazon Search | A list of results, each with `url`, `content` and `status_code` |

The search tools return the results page as Markdown in `content`, and raise `RuntimeError` when the search fails so the agent can retry instead of reading an empty list as "no results".

See [`examples/agent_example.py`](examples/agent_example.py) for a runnable script.

## Configuration

`DecodoWebReader`, `DecodoSearchReader` and `DecodoToolSpec` all take the same arguments:

| Argument | Default | Description |
|---|---|---|
| `api_token` | `DECODO_API_TOKEN` | API key, or a basic authentication token on older plans |
| `auth_mode` | `"basic"` | `"basic"` sends `Authorization: Basic` to `https://scraper-api.decodo.com/v2/scrape`. `"token"` sends `Authorization: Bearer` to `https://data.decodo.com/v1/scrape`. Use `"token"` with an API key |
| `timeout` | `180.0` | HTTP timeout in seconds |

For the full list of API parameters, see the [Web Data API docs](https://help.decodo.com/docs/web-scraping-api-parameters-overview).

## Project layout

```
├── llama-index-readers-decodo/   # DecodoWebReader, DecodoSearchReader
├── llama-index-tools-decodo/     # DecodoToolSpec
└── examples/
    ├── rag_pipeline.ipynb
    └── agent_example.py
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Releases are automated from PR titles.

## License

[MIT](LICENSE) © Decodo
