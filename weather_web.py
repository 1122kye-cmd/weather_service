from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from api.weather import geocode_location, make_temperature_chart, parse_temperature
from open_meteo_hourly_today import fetch_today_hourly_weather


HOST = "127.0.0.1"
PORT = 3001
ROOT = Path(__file__).resolve().parent


class WeatherHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)

        if parsed.path in {"/", "/index.html"}:
            self._send_file(ROOT / "index.html", "text/html; charset=utf-8")
            return

        if parsed.path == "/api/weather":
            self._send_weather(parsed.query)
            return

        self.send_error(404, "Not found")

    def _send_weather(self, query_string: str) -> None:
        query = parse_qs(query_string).get("location", [""])[0].strip()

        if not query:
            self._send_json({"error": "위치를 입력해 주세요."}, status=400)
            return

        try:
            location = geocode_location(query)
            weather = fetch_today_hourly_weather(
                latitude=float(location["latitude"]),
                longitude=float(location["longitude"]),
                timezone=str(location["timezone"]),
            )
            if not weather:
                raise ValueError("오늘 날씨 데이터를 찾을 수 없습니다.")

            chart = make_temperature_chart(weather)
            temperatures = [parse_temperature(item["temperature"]) for item in weather]
            self._send_json(
                {
                    "location": location,
                    "weather": weather,
                    "chart": f"data:image/png;base64,{chart}",
                    "summary": {
                        "current": weather[0],
                        "high": max(temperatures),
                        "low": min(temperatures),
                    },
                }
            )
        except Exception as exc:
            self._send_json({"error": str(exc)}, status=500)

    def _send_file(self, path: Path, content_type: str) -> None:
        if not path.exists():
            self.send_error(404, "File not found")
            return

        content = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, payload: dict[str, object], status: int = 200) -> None:
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args: object) -> None:
        print(f"{self.address_string()} - {format % args}", flush=True)


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), WeatherHandler)
    print(f"Weather search page: http://{HOST}:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
