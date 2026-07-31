# Roadmap

The direction for upcoming releases. Contributions to any item are welcome —
comment on (or open) an issue first so we can align on the design.
Items marked 🟢 are good first issues.

## 2.1

- 🟢 Air-quality endpoints (current + daily forecast)
- 🟢 More `IndicesModel` conveniences (e.g. `best_of()` / worst categories)
- Quarter-day forecasts (`forecasts/v1/daily/…/quarters`)
- Optional on-disk cache backend

## 2.x

- `Authorization: Bearer` header authentication (keeps keys out of URLs; the
  relaunched developer portal supports it alongside the `apikey` parameter)
- Longer forecast ranges where plans allow them (daily 25/45/90 days, hourly
  240/360 h — currently Enterprise-only upstream)
- Weather alarms and precipitation "minute-cast" (paid-tier endpoints)
- Locale-aware output for `current_conditions` / `forecast_tomorrow` strings
- MkDocs documentation site with auto-generated API reference

## Non-goals

- Scraping accuweather.com or working around API quotas
- Bundling heavy dependencies into the core install
