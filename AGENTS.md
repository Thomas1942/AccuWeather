# Agent guide for this repository

This file orients AI coding agents (Claude Code, Copilot, Cursor, …) working on
**accuweather-client**, a typed Python client for the AccuWeather API.
If you are *using* the package rather than developing it, read `llms.txt` instead —
it is a compact API reference designed for LLM context windows.

## Layout

```
src/accuweather_client/
  _http.py            # Transport: base URL, retries, timeouts, error mapping. ALL HTTP goes through here.
  exceptions.py       # Typed exception hierarchy (base: AccuWeatherError)
  cache.py            # Tiny TTL cache (no external deps)
  icons.py            # AccuWeather icon number -> description/emoji
  clients/
    weather.py        # WeatherClient (sync) - the main entry point
    async_weather.py  # AsyncWeatherClient (httpx) - mirrors weather.py method-for-method
    location.py       # LocationClient + deprecated v1 shims
  models/             # pydantic response models (PascalCase aliases = API field names)
tests/                # pytest; HTTP mocked with `responses` (sync) and `respx` (async)
tests/fixtures/       # realistic JSON payloads per endpoint
examples/             # runnable scripts (need a real API key in ACCUWEATHER_API_KEY)
```

## Rules

- **Never break the v1 surface**: `WeatherClient(token=..., city=...)`,
  `.location`, `get_5day_forecast()`, `get_hourly_forecast_12h()`,
  `get_current_conditions()`, and model attributes `forecast_tomorrow`,
  `current_conditions`, `to_pandas_df()` must keep working.
- Sync and async clients must stay method-parity twins. A new endpoint lands in
  **both** `clients/weather.py` and `clients/async_weather.py`, plus a model,
  tests for both clients, README table row, and an `llms.txt` line.
- No network calls in constructors or pydantic validators; location resolution is
  lazy. Tests must never hit the real API (use fixtures + responses/respx).
- Heavy deps stay optional extras: pandas, httpx (`async`), typer/rich (`cli`).
  Core deps are only `requests` and `pydantic`. Lazy-import extras with a
  helpful ImportError.
- Never echo the API token in error messages or logs.
- New response models: snake_case fields with PascalCase aliases,
  `extra="allow"`, Google-style docstrings, `__str__` for humans.

## Workflow

```bash
uv venv && uv pip install -e '.[all]' pytest pytest-cov pytest-asyncio responses respx ruff mypy
.venv/bin/pytest        # must stay green, coverage target >= 90%
.venv/bin/ruff check src tests examples && .venv/bin/ruff format src tests examples
.venv/bin/mypy          # must stay clean
```

Version lives in `src/accuweather_client/__init__.py` (`__version__`), read
dynamically by `pyproject.toml`. Update `CHANGELOG.md` for user-visible changes.
