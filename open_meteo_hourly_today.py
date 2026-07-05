from __future__ import annotations

import argparse
import json
from datetime import date
from urllib.parse import urlencode
from urllib.request import urlopen


API_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODE = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def fetch_today_hourly_weather(
    latitude: float,
    longitude: float,
    timezone: str = "auto",
) -> list[dict[str, object]]:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(
            [
                "temperature_2m",
                "relative_humidity_2m",
                "precipitation_probability",
                "precipitation",
                "weather_code",
                "wind_speed_10m",
            ]
        ),
        "forecast_days": 1,
        "timezone": timezone,
    }

    url = f"{API_URL}?{urlencode(params)}"
    with urlopen(url, timeout=10) as response:
        data = json.load(response)

    hourly = data["hourly"]
    units = data.get("hourly_units", {})
    today = hourly["time"][0].split("T", 1)[0] if hourly["time"] else date.today().isoformat()

    rows = []
    for index, timestamp in enumerate(hourly["time"]):
        if not timestamp.startswith(today):
            continue

        weather_code = hourly["weather_code"][index]
        rows.append(
            {
                "time": timestamp,
                "temperature": f"{hourly['temperature_2m'][index]}{units.get('temperature_2m', '')}",
                "humidity": f"{hourly['relative_humidity_2m'][index]}{units.get('relative_humidity_2m', '')}",
                "precipitation_probability": (
                    f"{hourly['precipitation_probability'][index]}"
                    f"{units.get('precipitation_probability', '')}"
                ),
                "precipitation": f"{hourly['precipitation'][index]}{units.get('precipitation', '')}",
                "wind_speed": f"{hourly['wind_speed_10m'][index]}{units.get('wind_speed_10m', '')}",
                "weather": WEATHER_CODE.get(weather_code, f"Unknown ({weather_code})"),
            }
        )

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch today's hourly weather from Open-Meteo."
    )
    parser.add_argument("--latitude", type=float, default=37.5665, help="Default: Seoul")
    parser.add_argument("--longitude", type=float, default=126.9780, help="Default: Seoul")
    parser.add_argument(
        "--timezone",
        default="Asia/Seoul",
        help="IANA timezone name, e.g. Asia/Seoul or auto",
    )
    args = parser.parse_args()

    weather = fetch_today_hourly_weather(
        latitude=args.latitude,
        longitude=args.longitude,
        timezone=args.timezone,
    )

    for item in weather:
        print(
            f"{item['time']} | "
            f"{item['temperature']} | "
            f"humidity {item['humidity']} | "
            f"rain chance {item['precipitation_probability']} | "
            f"rain {item['precipitation']} | "
            f"wind {item['wind_speed']} | "
            f"{item['weather']}"
        )


if __name__ == "__main__":
    main()
