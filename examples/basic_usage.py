"""Runnable tour of the package's synchronous functionality.

Set your API key first (or put it in a .env file):

    export ACCUWEATHER_API_KEY="your-32-char-key"
"""

import os

from accuweather_client import WeatherClient

try:  # Optional: load a .env file if python-dotenv is installed.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

API_KEY = os.environ["ACCUWEATHER_API_KEY"]

# A regular city search. The location is resolved on first use.
weather = WeatherClient(token=API_KEY, city="sydney")
print(weather.location)  # Sydney, Australia

# Same city name, different country? Refine with the country parameter.
weather_ca = WeatherClient(token=API_KEY, city="sydney", country="canada")
print(weather_ca.location)  # Sydney, Canada

# Point-of-interest and coordinate searches work too.
eiffel = WeatherClient(token=API_KEY, poi="Eiffel tower")
wales = WeatherClient(token=API_KEY, lat=51.988, lon=-4.88)

# Current conditions, as a friendly sentence or raw data.
conditions = weather.get_current_conditions()
print(conditions.current_conditions)
print(conditions.temperature)

# Daily forecasts: 1, 5 (free tier), 10 or 15 days (paid plans).
forecast = weather.get_5day_forecast()
print(forecast.forecast_tomorrow)
print(forecast)  # pretty multi-line summary with emoji

# Hourly forecasts: 1 or 12 hours on the free tier.
hourly = weather.get_hourly_forecast(hours=12)
print(hourly)

# Severe weather alerts and lifestyle indices.
print(weather.get_alerts())
print(weather.get_indices().get("running"))

# Pandas export (pip install 'accuweather-client[pandas]').
df = forecast.to_pandas_df()
print(df.head())
