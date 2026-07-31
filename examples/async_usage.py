"""Runnable tour of the asynchronous client.

Requires: pip install 'accuweather-client[async]'
"""

import asyncio
import os

from accuweather_client import AsyncWeatherClient

API_KEY = os.environ["ACCUWEATHER_API_KEY"]


async def main() -> None:
    async with AsyncWeatherClient(token=API_KEY, city="sydney") as client:
        # Requests for different endpoints can run concurrently.
        conditions, forecast = await asyncio.gather(
            client.get_current_conditions(),
            client.get_5day_forecast(),
        )
        print(conditions.current_conditions)
        print(forecast.forecast_tomorrow)


if __name__ == "__main__":
    asyncio.run(main())
