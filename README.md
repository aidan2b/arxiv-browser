# ArXiv Paper Browser

A simple Streamlit UI for browsing recent papers from arXiv by category.

- Pick a category from arXiv's official taxonomy (scraped live from
  [arxiv.org/category_taxonomy](https://arxiv.org/category_taxonomy)).
- Fetches the N most recent submissions via the arXiv API (sorted by
  submission date).
- Each paper shows title (linking to the abstract page), authors, categories,
  an expandable abstract, and a two-step PDF download (bytes are only fetched
  when you click **Get PDF**, then **Save PDF**).

## Dependencies

- Python 3.10+
- `streamlit` — UI
- `arxiv` (v4.x) — arXiv API client
- `requests` + `beautifulsoup4` — taxonomy scraping

## Setup

```bash
uv venv   # or: python -m venv .venv
uv pip install streamlit arxiv requests beautifulsoup4
```

## Usage

```bash
.venv/bin/streamlit run arxiv_app.py
```

Then open http://localhost:8501.

## Notes

- No API keys required — everything runs against public arXiv endpoints.
- Results are cached for the session (categories: 24h TTL, papers: 1h TTL)
  so reruns don't hammer the arXiv API.
- Earlier versions of this app depended on langchain/OpenAI embeddings and a
  `.env` file; that code was unused and has been removed.