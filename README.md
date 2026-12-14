# free-api-scraper

> Fetch a web page, ask a free-tier LLM to pull out typed JSON, and run the whole thing on a schedule.

[![Daily Scrape](https://github.com/zcj-dev/free-api-scraper/actions/workflows/scrape.yml/badge.svg)](https://github.com/zcj-dev/free-api-scraper/actions/workflows/scrape.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)

## Why

Most "scraper" projects break the moment the target page changes its markup — you rewrite CSS
selectors every week. This one treats the page as text and lets a model do the extraction, so
changing the **question** is a one-line change instead of a parser rewrite.

## Architecture

```mermaid
flowchart LR
  A[cron<br/>GitHub Actions] --> B[fetch_html<br/>requests + UA]
  B --> C[extract_text<br/>BeautifulSoup<br/>12k char cap]
  C --> D[free_llm.chat<br/>Groq / Gemini / CF<br/>auto fallback]
  D --> E[structured JSON<br/>output/&lt;date&gt;.json]
  E --> F[(data branch)]
```

## Quick start

```bash
git clone https://github.com/zcj-dev/free-api-scraper.git
cd free-api-scraper
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Set one free key, then run:

```bash
export GROQ_API_KEY=...          # Windows: set GROQ_API_KEY=...
python scraper.py https://example.com/article \
  --instruction "提取标题和所有价格" \
  --out output/result.json
```

### Environment

| Variable | Meaning | Required |
| --- | --- | --- |
| `GROQ_API_KEY` | Groq free tier | one of the two |
| `GEMINI_API_KEY` | Gemini free tier | one of the two |
| `SCRAPE_URL` | Target page for the scheduled run (repo *Variable*) | cron only |
| `SCRAPE_INSTRUCTION` | Extraction prompt (repo *Variable*) | cron only |

## Layout

```plain
scraper.py                    # CLI: fetch -> extract -> llm -> json
free_llm.py                   # multi-provider pool + fallback, keys read from env only
.github/workflows/scrape.yml  # daily at 02:00 UTC, publishes to the `data` branch
```

Split into two layers instead of one file on purpose: `free_llm` is a reusable piece other
projects import, `scraper` is a one-off orchestration. They change at different rates — swapping
a provider should not touch the fetch logic.

## Design notes

- **Why an LLM instead of selectors** — the target set changes often and each page has a
  different DOM. A model survives layout changes that would break a selector.
- **Why a 12k character cap** — it keeps the request inside free-tier token limits and forces
  the caller to think about what part of the page actually matters.
- **Why `data` branch instead of committing to `main`** — output is regenerated daily; keeping it
  off `main` keeps clone size and code history clean.

## Known limits

- Long pages are truncated at 12k characters; split them first.
- Free tiers rate-limit hard (HTTP 429). Fallback helps but is not infinite.
- Extraction quality depends entirely on how specific the `--instruction` is.

## License

MIT
