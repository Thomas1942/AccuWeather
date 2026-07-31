# Upgrade Instructions: `accuweather_client`

This document is a work order for Claude (or any developer) to modernize and expand
the `accuweather_client` package so it is robust, well-documented, and attractive on
PyPI. Work through the phases in order — each phase leaves the repo in a working,
committable state. Do not start a later phase before the earlier one's tests pass.

**Ground rules**

- Target Python `>=3.10`. Test against 3.10–3.13.
- Keep the public API backwards compatible where possible (`WeatherClient`,
  `get_5day_forecast()`, `get_hourly_forecast_12h()`, `get_current_conditions()`
  must keep working). If a signature must change, add a deprecation shim with a
  `DeprecationWarning` for one minor release.
- Every new public function, class, and method gets a Google-style docstring with
  `Args`, `Returns`, `Raises`, and a short usage `Example`.
- Never commit an API key. The AccuWeather key stays in `.env` / environment
  variables; `.env.example` documents the variable name (`ACCUWEATHER_API_KEY`).
- Run the full test suite and linters after every phase.

---

## Phase 0 — Bug fixes and hygiene (do this first)

Fix known defects in the current code before adding anything:

1. **`MANIFEST.in` is broken**: it references `recursive-include your_package *.py`
   (a leftover template). Rewrite it for the actual `src/accuweather_client` layout,
   or delete it entirely once the build backend handles packaging (Phase 1).
2. **`src/accuweather_client/__init__.py` shadows its own imports**: it imports
   `location` and `weather` from `.clients`, then re-imports the same names from
   `.models`. Replace with an explicit public API:
   ```python
   from accuweather_client.clients import WeatherClient
   __all__ = ["WeatherClient", ...]
   __version__ = "..."
   ```
3. **Use HTTPS**: every `base_url` currently uses `http://dataservice.accuweather.com`.
   Switch all of them to `https://`.
4. **No request timeouts**: every `session.request(...)` call must pass a timeout
   (make it a configurable client attribute, default ~10 s).
5. **Token leakage in errors**: `TokenValidation.validate_token` interpolates the
   raw token into the `ValueError` message. Never echo the token; say it is invalid
   and what the expected format is.
6. **`LocationBaseClient.session: type = Session`** stores the *class* rather than
   a session instance and instantiates it inside a validator via
   `cls.model_fields["session"].default()`. Refactor: hold one `requests.Session`
   instance (Pydantic `PrivateAttr`), reuse it for all calls, and stop doing
   network I/O inside Pydantic validators (see Phase 3 for the deeper refactor).
7. **`LocationModel.get_location_key`** assumes `response` is a list; it crashes for
   geoposition lookups where it is a single item. Handle both shapes.
8. **`get_hourly_forecast_12h` docstring says "24 hours"** — it is 12. Fix the
   docstring, and fix the typos in user-facing strings ("comming" → "coming",
   "wether" → "whether", "yiels" → "yields" in `test.py`/README).
9. **`LocationCityClient` city search URLs don't URL-encode the query** (the POI
   client does). Use `urllib.parse.quote` / `params=` consistently. Also note the
   city+country branch queries `locations/v1/search` with `%20` — build this with
   proper query parameters instead of string concatenation.
10. **Move `test.py` out of the repo root**: it is an example script, not a test.
    Move it to `examples/basic_usage.py` (Phase 6 adds real tests). Same for
    `constants.py` — examples should read the key from the environment via
    `python-dotenv`, not import a module that isn't shipped with the package.

## Phase 1 — Packaging modernization (`pyproject.toml`)

1. **Loosen dependency pins.** A library must not pin exact versions; that causes
   resolver conflicts for every downstream user. Use lower bounds with major-version
   caps, e.g.:
   ```toml
   dependencies = [
       "requests>=2.31",
       "pydantic>=2.5,<3",
   ]
   ```
   - **Drop `numpy` and `python-dotenv` from core dependencies** — numpy is only
     pulled in transitively by pandas, and dotenv is an app concern, not a library
     concern.
   - **Make pandas optional**: move it to an extra so lightweight users don't pay
     for it:
     ```toml
     [project.optional-dependencies]
     pandas = ["pandas>=2.0"]
     cli = ["typer>=0.12", "rich>=13"]
     all = ["accuweather_client[pandas,cli]"]
     ```
     Guard `to_pandas_df()` with a lazy import that raises a helpful
     `ImportError` ("install accuweather_client[pandas]") when pandas is absent.
2. **Complete the PyPI metadata** — this directly affects discoverability:
   - `classifiers`: development status, intended audience, license, all supported
     Python versions, `Typing :: Typed`, `Topic :: Scientific/Engineering :: Atmospheric Science`.
   - `urls`: Homepage, Repository, Documentation, Changelog, Issue tracker.
   - Expand `keywords` (forecast, meteorology, accuweather-api, weather-api, async…).
   - `license = "MIT"` (modern SPDX string form) and keep the `LICENSE` file.
3. **Single-source the version**: set `__version__` in
   `src/accuweather_client/__init__.py` and use dynamic version in `pyproject.toml`
   (or adopt `hatchling` + `hatch-vcs`). Bump to `2.0.0` for this release
   (behavior/packaging changes warrant a major bump).
4. **Ship type information**: add an empty `src/accuweather_client/py.typed` file
   and include it in the package data.
5. **Keep `requirements.txt`/`requirements.in` only for dev**: rename the concept —
   dev tooling goes into `[dependency-groups]` (PEP 735) or an extra `dev` group:
   pytest, pytest-cov, responses, ruff, mypy, pre-commit, mkdocs-material.
6. Verify with `python -m build` and `twine check dist/*` that the sdist/wheel
   build cleanly and the long description renders.

## Phase 2 — Tooling

1. **Replace black + flake8 with Ruff** (formatter + linter) in
   `.pre-commit-config.yaml` and add a `[tool.ruff]` section (line length 79 to
   match current style, enable `E,F,I,UP,B,SIM,D` rule sets; `pydocstyle`
   convention = google).
2. **Add mypy** (or pyright) with a `[tool.mypy]` config; the package should type-check
   cleanly in strict-ish mode.
3. Add `[tool.pytest.ini_options]` and `[tool.coverage.run]` sections.

## Phase 3 — Core refactor of clients

The current design does network I/O inside Pydantic validators, which makes the
clients impossible to construct without hitting the API and impossible to unit
test. Refactor while preserving the public interface:

1. Introduce an internal `_http.py` transport layer:
   - One `requests.Session` per client, connection pooling, a `User-Agent` header
     like `accuweather-client/{version}`.
   - Configurable `timeout`, `retries` (use `urllib3.Retry` with backoff for
     429/5xx), and `base_url`.
2. **Typed exception hierarchy** in `accuweather_client/exceptions.py`:
   `AccuWeatherError` (base) → `InvalidTokenError`, `LocationNotFoundError`,
   `RateLimitExceededError` (AccuWeather free tier = 50 calls/day; surface the
   `RateLimit` response headers on the exception), `ApiServerError`,
   `ApiRequestError`. Raise these instead of bare `ValueError`/`RequestException`.
3. Move location resolution out of `model_validator(mode="before")` into an
   explicit, lazily-invoked step (e.g. resolve on first use, or in a factory
   classmethod `WeatherClient.from_city(...)`). Constructing a client object must
   not require network access — tests depend on this.
4. **Response caching**: cache location lookups in-memory (keyed by query) so
   repeated client use doesn't burn the daily quota; add an optional TTL cache for
   weather calls (`cachetools` or a tiny hand-rolled dict cache — prefer
   hand-rolled to avoid a dependency).
5. **Unit and language options**: support `metric: bool = True` and
   `language: str = "en-us"` parameters, passed through as AccuWeather's
   `metric`/`language` query params on every endpoint that accepts them.

## Phase 4 — New functionality (the headline features)

Add the remaining AccuWeather Core Weather endpoints, each returning a typed
Pydantic model (follow the existing snake_case-field + `alias` pattern from
`models/weather.py`, and give every model docstrings):

| Method | Endpoint |
|---|---|
| `get_1day_forecast()` / `get_10day_forecast()` / `get_15day_forecast()` | `forecasts/v1/daily/{1,10,15}day/{key}` |
| `get_hourly_forecast(hours=1\|12\|24\|72\|120)` | `forecasts/v1/hourly/{n}hour/{key}` (replaces/keeps `get_hourly_forecast_12h` as alias) |
| `get_historical_conditions(hours=6\|24)` | `currentconditions/v1/{key}/historical[/24]` |
| `get_indices(index_id=None)` | `indices/v1/daily/1day/{key}` (pollen, UV, activities…) |
| `get_alerts()` | `alerts/v1/{key}` — severe weather alerts |
| `get_daily_air_quality()` | air quality via indices group |
| `autocomplete(query)` (on location side) | `locations/v1/cities/autocomplete` |
| `search_by_postal_code(code, country=None)` | `locations/v1/postalcodes/search` |
| `search_by_ip(ip=None)` | `locations/v1/cities/ipaddress` |

Quality-of-life features:

1. **Rich model ergonomics**: give forecast/current-condition models useful
   `__str__`/`__repr__`, `.to_dict()`, and keep/extend `.to_pandas_df()` (guarded
   by the pandas extra) for hourly forecasts and historical data too, not just the
   5-day forecast.
2. **`AsyncWeatherClient`**: an `httpx.AsyncClient`-based twin of `WeatherClient`
   with the same method names (`await client.get_5day_forecast()`), under an
   `async` extra (`httpx>=0.27`). Share the models and URL-building logic between
   sync and async so there is a single source of truth.
3. **CLI** (`cli` extra, `typer` + `rich`): register a console script
   `accuweather` in `[project.scripts]` with commands like:
   ```
   accuweather now --city sydney
   accuweather forecast --city sydney --days 5
   accuweather hourly --lat 51.9 --lon -4.8 --hours 12
   ```
   Pretty tables via `rich`; reads `ACCUWEATHER_API_KEY` from the environment.
   A CLI is a big PyPI-popularity lever — demo it with a GIF in the README.
4. **Weather icon helper**: map AccuWeather icon numbers (1–44) to
   human-readable descriptions and unicode/emoji glyphs (`icon_to_emoji(3) → "🌤️"`),
   useful for CLI output and downstream apps.

## Phase 5 — Documentation

1. **Rewrite `README.md`** — it is the PyPI landing page, so make it sell:
   - Badges at the top: PyPI version, Python versions, license, CI status,
     coverage, downloads (shields.io / pepy.tech).
   - One-paragraph pitch, `pip install accuweather-client` (note extras),
     a 5-line quick-start, a feature bullet list (sync + async, CLI, typed models,
     pandas export, retries/caching), a supported-endpoints table, and a link to
     full docs.
   - "Getting an API key" section (developer.accuweather.com, free tier limits).
   - Contributing + license sections.
2. **MkDocs site** (`mkdocs-material` + `mkdocstrings[python]`): quick-start,
   how-to guides per feature, auto-generated API reference from docstrings.
   Deploy via GitHub Pages from CI.
3. **`CHANGELOG.md`** in Keep-a-Changelog format; document everything in this
   upgrade under `2.0.0`.
4. Add `CONTRIBUTING.md` (dev setup, running tests, pre-commit) and a couple of
   runnable scripts under `examples/`.
5. Sweep every module for missing/outdated docstrings; every model field that is
   non-obvious gets a `Field(description=...)`.

## Phase 6 — Tests

Currently there are **zero real tests**. Target ≥90 % coverage:

1. `tests/` package with `pytest`; mock HTTP with the `responses` library (and
   `respx` for the async client). **No test may hit the real API.**
2. Fixture JSON payloads in `tests/fixtures/` for every endpoint (location city
   search, POI, geoposition, 5-day, hourly, current conditions, alerts, indices,
   historical) — capture realistic shapes from the AccuWeather docs.
3. Test at minimum:
   - Location resolution for all four search modes + ambiguous-city/country refinement.
   - Every forecast/conditions method parses its fixture into the right model.
   - Error paths: invalid token format, 401, 404, 503, 429 (assert
     `RateLimitExceededError`), timeout, malformed JSON.
   - `to_pandas_df()` shape/columns (skip if pandas not installed via
     `pytest.importorskip`).
   - CLI smoke tests with `typer.testing.CliRunner`.
   - Retry behavior (assert a 503 is retried, a 400 is not).

## Phase 7 — CI/CD and release automation

1. **GitHub Actions**:
   - `ci.yml`: on push/PR — ruff, mypy, pytest matrix (3.10/3.11/3.12/3.13 ×
     ubuntu/windows/macos), upload coverage to Codecov.
   - `release.yml`: on published GitHub Release — build sdist/wheel, publish to
     PyPI via **Trusted Publishing (OIDC)**, no long-lived API token in secrets.
   - `docs.yml`: deploy MkDocs to GitHub Pages on push to `main`.
2. Add Dependabot (or Renovate) config for GitHub Actions and Python deps.
3. Repo polish that feeds PyPI credibility: issue/PR templates,
   `SECURITY.md`, repo topics/description on GitHub.

## Phase 8 — Release checklist

1. `ruff check`, `mypy`, `pytest` all green locally and in CI.
2. `python -m build && twine check dist/*` passes; install the wheel into a fresh
   venv and run an `examples/` script against the real API once (manual smoke test).
3. Confirm the package name on PyPI (`accuweather-client` normalized) is available
   or already owned; adjust `name` if needed.
4. Tag `v2.0.0`, create the GitHub Release with the changelog section, let CI
   publish.
5. Verify the PyPI page renders (README, badges, links, classifiers).

---

## Explicit non-goals

- Do not add heavyweight dependencies to core (`numpy`, `pandas` must stay optional).
- Do not scrape accuweather.com or bypass API rate limits — the client should make
  quota *easier* to respect (caching, clear rate-limit errors), never circumvent it.
- Do not break `WeatherClient(token=..., city=...)` — it is the package's signature
  ergonomic feature and every README example must keep working.
