from __future__ import annotations

import argparse
import os
from datetime import datetime
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(".matplotlib-cache").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from open_meteo_hourly_today import fetch_today_hourly_weather


def parse_temperature(value: object) -> float:
    text = str(value)
    return float(text.replace("°C", "").replace("℃", "").strip())


def plot_today_temperature(
    latitude: float,
    longitude: float,
    timezone: str,
    output: Path,
) -> None:
    weather = fetch_today_hourly_weather(
        latitude=latitude,
        longitude=longitude,
        timezone=timezone,
    )

    if not weather:
        raise RuntimeError("No hourly weather data was returned for today.")

    times = [datetime.fromisoformat(str(item["time"])) for item in weather]
    temperatures = [parse_temperature(item["temperature"]) for item in weather]

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(times, temperatures, marker="o", linewidth=2, color="#2563eb")
    ax.fill_between(times, temperatures, min(temperatures), color="#93c5fd", alpha=0.25)

    ax.set_title("Today's Hourly Temperature")
    ax.set_xlabel("Time")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True, linestyle="--", alpha=0.35)

    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output, dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot today's hourly temperature from Open-Meteo."
    )
    parser.add_argument("--latitude", type=float, default=37.5665, help="Default: Seoul")
    parser.add_argument("--longitude", type=float, default=126.9780, help="Default: Seoul")
    parser.add_argument(
        "--timezone",
        default="Asia/Seoul",
        help="IANA timezone name, e.g. Asia/Seoul or auto",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("today_temperature.png"),
        help="Output image path.",
    )
    args = parser.parse_args()

    plot_today_temperature(
        latitude=args.latitude,
        longitude=args.longitude,
        timezone=args.timezone,
        output=args.output,
    )
    print(f"Saved graph to {args.output.resolve()}")


if __name__ == "__main__":
    main()
