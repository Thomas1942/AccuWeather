# Contributing

Thanks for considering a contribution! This project aims to be the most
pleasant way to use the AccuWeather API from Python.

## Dev setup

```bash
git clone https://github.com/Thomas1942/AccuWeather && cd AccuWeather
uv venv && source .venv/bin/activate
uv pip install -e '.[all]' pytest pytest-cov pytest-asyncio responses respx ruff mypy pre-commit
pre-commit install
```

(Plain `pip install -e '.[all]' …` works too if you don't use uv.)

## Checks that must pass

```bash
pytest        # tests never hit the real API; keep coverage >= 90%
ruff check src tests examples && ruff format --check src tests examples
mypy
```

## Guidelines

- New endpoints go into **both** the sync (`clients/weather.py`) and async
  (`clients/async_weather.py`) clients, with a pydantic model, tests for both,
  a README table row, and an `llms.txt` entry. See `AGENTS.md` for the full
  conventions (they apply to humans as much as to AI assistants).
- Public functions/classes get Google-style docstrings with an example.
- Don't add required dependencies; heavy things belong in optional extras.
- Backwards compatibility with the documented API is required; deprecate with
  warnings for at least one minor release before removing anything.
- Add a `CHANGELOG.md` entry for user-visible changes.

## Releasing (maintainers)

1. Bump `__version__` in `src/accuweather_client/__init__.py`, update `CHANGELOG.md`.
2. Tag `vX.Y.Z` and create a GitHub Release — the `release.yml` workflow builds
   and publishes to PyPI via trusted publishing.
