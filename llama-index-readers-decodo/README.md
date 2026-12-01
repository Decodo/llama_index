# llama-index-readers-decodo

[LlamaIndex](https://www.llamaindex.ai/) readers that pull web pages and search results from the [Decodo Web Data API](https://decodo.com) and return them as `Document` objects, ready for indexing or a RAG pipeline.

Decodo handles JavaScript rendering, anti-bot measures, CAPTCHAs and proxy rotation, so your pipeline gets the page rather than a block screen.

Full guide: [help.decodo.com/docs/llamaindex](https://help.decodo.com/docs/llamaindex) · Source: [github.com/Decodo/llama_index](https://github.com/Decodo/llama_index)

## Installation

```bash
pip install llama-index-readers-decodo
```

Python 3.10+.

## Authentication

Copy your API key from the [Web Data API playground](https://dashboard.decodo.com/web-data/playground) and put it in `DECODO_API_TOKEN`:

```bash
export DECODO_API_TOKEN="your_api_key"
```

Then pass `auth_mode="token"` when you create a reader:

```python
reader = DecodoWebReader(auth_mode="token")
```

> **Warning:** `auth_mode` defaults to `"basic"`, not `"token"`. Leave it out and your API key is sent as a basic authentication token, so every request fails with `Username invalid.`

| `auth_mode` | Header | Endpoint |
|---|---|---|
| `"basic"` (default) | `Authorization: Basic <token>` | `POST https://scraper-api.decodo.com/v2/scrape` |
| `"token"` | `Authorization: Bearer <token>` | `POST https://data.decodo.com/v1/scrape` |

Older plans only have a basic authentication token (base64 of `username:password`). Put that in `DECODO_API_TOKEN` and leave `auth_mode` out. A credential used in the wrong mode is rejected with a 401.

Both readers request Markdown, so `Document.text` is Markdown rather than raw HTML.

## DecodoWebReader

Scrapes each URL and returns it as a `Document`.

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
print(index.as_query_engine().query("Which quotes are about books or reading?"))
```

Each `Document` carries `url`, `source` and `status_code` in its metadata. URLs are scraped one at a time, in order.

### Failed URLs

> **Warning:** A URL that fails to scrape does not raise by default. It still returns a `Document`, with the error message as its **text** (`[Decodo scrape error] ...`) and an `error` key in its metadata. Filter those out, as above, or the error text gets embedded alongside your pages.

```python
# Raise on the first failure instead
documents = reader.load_data(["https://bad-url.example"], continue_on_error=False)
```

## DecodoSearchReader

Runs a search and returns the results page as Markdown.

```python
from llama_index.readers.decodo import DecodoSearchReader

reader = DecodoSearchReader(auth_mode="token")

google_docs = reader.load_data("open source LLMs", engine="google")
amazon_docs = reader.load_data("mechanical keyboard", engine="amazon")
```

| Argument | Default | Description |
|---|---|---|
| `query` | required | Search query |
| `engine` | `"google"` | `"google"` calls the `google_search` target, `"amazon"` calls `amazon_search` |
| `num_results` | `10` | Sent to the API as `limit` |

Each search returns **one** `Document` holding the whole results page, not one `Document` per result. Its metadata has `query`, `engine`, `target`, `url`, `source` and `status_code`.

`load_data` raises `RuntimeError` on an HTTP error, and also when Decodo returns no results or only failed ones (status `613`, for example), rather than returning an empty list.

> **Note:** `num_results` does not cap the results returned. A Google search always returns the full first page.

## Configuration

Both readers take the same arguments:

| Argument | Default | Description |
|---|---|---|
| `api_token` | `DECODO_API_TOKEN` | API key, or a basic authentication token on older plans |
| `auth_mode` | `"basic"` | Set to `"token"` for an API key |
| `timeout` | `180.0` | HTTP timeout in seconds |

```python
reader = DecodoWebReader(api_token="your_api_key", auth_mode="token", timeout=300.0)
```

## License

[MIT](https://github.com/Decodo/llama_index/blob/main/LICENSE) © Decodo
