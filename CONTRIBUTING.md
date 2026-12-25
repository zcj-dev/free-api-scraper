# Contributing

Thanks for your interest in `zcj-dev/free-api-scraper`! This repo fetches a web page, asks a free-tier LLM to extract typed JSON, and runs on a schedule via GitHub Actions. Contributions are welcome.

## How to contribute

1. **Fork** this repository to your own GitHub account.
2. Create a new branch from `main`: `git checkout -b your-change`.
3. Make your changes, then commit with a clear message (see [Commit style](#commit-style)).
4. Push the branch and open a Pull Request against `zcj-dev/free-api-scraper:main`.
5. Keep the PR focused on one topic; large refactors should be split into smaller PRs.

## What is welcome

- Fixing typos, broken links, or outdated info in `README.md`
- Adding new LLM providers to `free_llm.py` or improving the fetch/extract pipeline
- Improving tests (offline only — `extract_text` cleaning/capping and provider-fallback order)
- Improving `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, or `.github/` templates

## What to avoid

- Do **not** commit real API keys or credentials. Keys are read from environment variables only; use `.env` locally, never commit it.
- Do **not** hardcode target URLs or instructions in the scraper — use repo Variables / `config/defaults.json`.
- Do **not** modify commit history belonging to other contributors without consent.

## Commit style

Use conventional commits where practical:

```
feat: add something new
fix: fix something broken
docs: documentation only changes
style: formatting
refactor: refactoring code
test: adding missing tests
chore: build process, auxiliary tools
```

Example: `feat(fas): add Cohere provider fallback`

## Code of conduct

This project follows the [Contributor Covenant Code of Conduct](./CODE_OF_CONDUCT.md). By participating, you agree to uphold it.

## License

By contributing to `zcj-dev/free-api-scraper`, you agree that your contributions will be licensed under the [MIT License](./LICENSE).

## Questions?

Open an [issue](https://github.com/zcj-dev/free-api-scraper/issues) or email `jzc181068@gmail.com`.
