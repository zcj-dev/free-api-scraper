<div align="center">

# free-api-scraper

> Fetch a web page, ask a free-tier LLM to pull out typed JSON, and run the whole thing on a schedule.

[![Daily Scrape](https://github.com/zcj-dev/free-api-scraper/actions/workflows/scrape.yml/badge.svg)](https://github.com/zcj-dev/free-api-scraper/actions/workflows/scrape.yml)
[![CI](https://img.shields.io/github/actions/workflow/status/zcj-dev/free-api-scraper/ci.yml)](https://github.com/zcj-dev/free-api-scraper/actions/workflows/ci.yml)
[![Secret Scan](https://img.shields.io/github/actions/workflow/status/zcj-dev/free-api-scraper/secret-scan.yml)](https://github.com/zcj-dev/free-api-scraper/actions/workflows/secret-scan.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## Why

Most "scraper" projects break the moment the target page changes its markup — you rewrite CSS selectors every week. This one treats the page as text and lets a model do the extraction, so changing the **question** is a one-line change instead of a parser rewrite.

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

Split into two layers instead of one file on purpose: `free_llm` is a reusable piece other projects import, `scraper` is a one-off orchestration. They change at different rates — swapping a provider should not touch the fetch logic.

## Scheduled run

The `Daily Scrape` workflow (02:00 UTC) resolves its target in this order:

1. repo Variables `SCRAPE_URL` / `SCRAPE_INSTRUCTION` (Settings → Secrets and variables → Actions), if set
2. otherwise `config/defaults.json`

It needs at least one LLM key (`GROQ_API_KEY` or `GEMINI_API_KEY`). If neither is configured the run is skipped with a notice instead of failing — so the badge stays green and the log tells you what to add.

## Tests

```bash
pip install -r requirements.txt       # test deps come from the runtime deps
python -m unittest discover -s tests -p "test_*.py" -v
```

Offline only: `extract_text` cleaning/capping and the `chat()` provider-fallback order (with a monkeypatched `_openai_chat`). Tests skip themselves when `requests` / `bs4` / `openai` are not installed.

## Design notes

- **Why an LLM instead of selectors** — the target set changes often and each page has a different DOM. A model survives layout changes that would break a selector.
- **Why a 12k character cap** — it keeps the request inside free-tier token limits and forces the caller to think about what part of the page actually matters.
- **Why `data` branch instead of committing to `main`** — output is regenerated daily; keeping it off `main` keeps clone size and code history clean.

## Known limits

- Long pages are truncated at 12k characters; split them first.
- Free tiers rate-limit hard (HTTP 429). Fallback helps but is not infinite.
- Extraction quality depends entirely on how specific the `--instruction` is.

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request。请先阅读 [**CONTRIBUTING.md**](./CONTRIBUTING.md) 了解贡献流程、提交规范与许可证说明。

本项目遵循 [**Contributor Covenant 行为准则**](./CODE_OF_CONDUCT.md)，参与即表示同意遵守。

---

## 📬 联系

- Mail: `jzc181068@gmail.com`
- Issue 和 PR: [github.com/zcj-dev/free-api-scraper](https://github.com/zcj-dev/free-api-scraper)

---

## 📄 许可证

本项目基于 [MIT 许可证](./LICENSE) 开源。
