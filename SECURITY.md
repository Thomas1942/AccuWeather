# Security policy

## Reporting a vulnerability

Please report suspected vulnerabilities privately via GitHub's
["Report a vulnerability"](https://github.com/Thomas1942/AccuWeather/security/advisories/new)
form rather than a public issue. You should receive a response within a week.

## Scope notes

- This package never logs or echoes your AccuWeather API key; error messages
  deliberately omit it. Keep your key in environment variables or a `.env`
  file that is not committed (`.env` is in `.gitignore`).
- All API traffic uses HTTPS.
