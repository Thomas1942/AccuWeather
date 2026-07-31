# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project adheres
to [Semantic Versioning](https://semver.org/).

## [2.0.1] - 2026-07-31

### Fixed
- The `pandas` extra now requires `pandas>=2.2.2` (was `>=2.0`). Older floors
  allowed resolvers to pair pandas 2.0/2.1 with numpy 2.x, which crashes at
  import time with a binary-incompatibility error; 2.2.2 is the first pandas
  release compatible with numpy 2.
- Documentation: alerts, lifestyle indices and historical conditions are
  **not** part of AccuWeather's free tier (verified against the live API) —
  the README endpoint table, `llms.txt` and the method docstrings now say so,
  and the stale "Limited Trial" tier name was removed.

## [2.0.0] - 2026-07-31

### Added
- **AsyncWeatherClient** (httpx-based, `[async]` extra) mirroring the sync client.
- **CLI**: `accuweather now|forecast|hourly|alerts|version` with rich tables (`[cli]` extra).
- New endpoints: daily forecasts for 1/10/15 days, hourly forecasts for 1/24/72/120 hours,
  historical conditions (6/24 h), severe-weather alerts, lifestyle indices.
- New location searches: postal code, IP address, autocomplete; standalone `LocationClient`.
- Typed exception hierarchy (`AccuWeatherError`, `InvalidTokenError`,
  `LocationNotFoundError`, `RateLimitExceededError` with rate-limit headers,
  `ApiRequestError`, `ApiServerError`).
- Automatic retries with backoff, request timeouts, `User-Agent` header,
  optional TTL response cache (`cache_ttl=`), `metric=` and `language=` options.
- Weather-icon helpers (`icon_to_emoji`, `icon_to_description`) and readable
  `__str__` output on all models; `to_dict()` everywhere; `to_pandas_df()` for
  hourly/historical/indices too.
- `py.typed` marker, full test suite (mocked HTTP, 90%+ coverage), GitHub Actions CI,
  `llms.txt` + `AGENTS.md` for AI-assisted development.

### Changed
- **BREAKING (packaging)**: pandas is now an optional extra (`[pandas]`); numpy and
  python-dotenv are no longer dependencies. Dependency pins loosened to ranges.
- All API calls now use HTTPS.
- Location resolution is lazy: constructing `WeatherClient` performs no network I/O.
  `client.location` is now a property (same usage as before).
- Clients are plain typed classes instead of pydantic models doing I/O in validators.
- Invalid-token errors no longer echo the token value.

### Deprecated
- `get_location_model()` — use `LocationClient` (`resolve()` / `search_*`). A
  compatible wrapper remains with a `DeprecationWarning`.

### Fixed
- `MANIFEST.in` referenced a non-existent package path (packaging metadata now
  handled by `pyproject.toml`).
- Package `__init__` no longer shadows its own imports.
- City search queries are properly URL-encoded.
- Single-item location responses (geoposition/IP) no longer crash `get_location_key()`.
- Typos in user-facing strings ("comming" → "coming").

### Backwards compatibility
`WeatherClient(token=..., city=...)`, `.location`, `get_5day_forecast()`
(`.forecast_tomorrow`, `.to_pandas_df()`), `get_hourly_forecast_12h()` and
`get_current_conditions()` (`.current_conditions`) work exactly as in v1.

## [1.0.0] - 2024-08-25

Initial release: city/POI/lat-lon location search, 5-day forecast, 12-hour
hourly forecast, current conditions.
