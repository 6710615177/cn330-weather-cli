"""ของที่ใช้ร่วมกันใน tests: FakeClient แทน OpenWeatherMap จริง (ไม่ต้องต่ออินเทอร์เน็ต/ไม่ต้องมี API key)"""

from datetime import datetime, timedelta, timezone

import pytest

from weather_cli.api import Location, WeatherError
from weather_cli.cli import main

BKK_TZ = 7 * 3600


def _ts(day_offset: int, hour: int) -> int:
    """timestamp ของวันที่ 28 พ.ย. 2026 + day_offset วัน เวลา hour:00 (เวลาไทย)"""
    tz = timezone(timedelta(seconds=BKK_TZ))
    return int((datetime(2026, 11, 28, tzinfo=tz) + timedelta(days=day_offset, hours=hour)).timestamp())


def _item(day_offset, hour, temp, pop=0.0, rain=0.0, cond=(800, "ท้องฟ้าแจ่มใส"), humidity=60):
    item = {
        "dt": _ts(day_offset, hour),
        "main": {"temp_min": temp - 1, "temp_max": temp + 1, "humidity": humidity},
        "weather": [{"id": cond[0], "description": cond[1]}],
        "pop": pop,
    }
    if rain:
        item["rain"] = {"3h": rain}
    return item


FORECAST = {
    "city": {"timezone": BKK_TZ},
    "list": [
        _item(0, 9, 30), _item(0, 15, 34),
        _item(1, 9, 29, pop=0.8, rain=6, cond=(501, "ฝนปานกลาง")),
        _item(1, 15, 31, pop=0.7, rain=3, cond=(501, "ฝนปานกลาง")),
        _item(2, 12, 28, pop=0.35, cond=(803, "เมฆมาก")),
        _item(3, 12, 27),
    ],
}

CURRENT = {
    "Bangkok": {"name": "Bangkok", "main": {"temp": 33, "feels_like": 39, "humidity": 70},
                "weather": [{"id": 802, "description": "เมฆกระจาย"}], "wind": {"speed": 3}},
    "Chiang Mai": {"name": "Chiang Mai", "main": {"temp": 24, "feels_like": 24, "humidity": 45},
                   "weather": [{"id": 500, "description": "ฝนเล็กน้อย"}], "wind": {"speed": 1}},
}
THAI_NAMES = {"Bangkok": "กรุงเทพมหานคร", "Chiang Mai": "เชียงใหม่"}


AIR_POLLUTION = {
    "Bangkok": {
        "list": [
            {
                "main": {"aqi": 4},
                "components": {
                    "pm2_5": 58.2,
                    "pm10": 82.4,
                },
            }
        ],
    },
    "Chiang Mai": {
        "list": [
            {
                "main": {"aqi": 2},
                "components": {
                    "pm2_5": 18.5,
                    "pm10": 30.2,
                },
            }
        ],
    },
}


class FakeClient:
    def geocode(self, city):
        name = city.replace("-", " ")
        if name not in CURRENT:
            raise WeatherError(f"ไม่พบเมือง \"{city}\"")
        return Location(name, THAI_NAMES[name], "TH", 0, 0)

    def current(self, loc):
        return CURRENT[loc.name]

    def forecast(self, loc):
        return FORECAST
    
    def air_pollution(self, loc):
        return AIR_POLLUTION[loc.name]


@pytest.fixture
def run(capsys):
    """run(["now", "Bangkok"]) -> (exit code, stdout, stderr)"""
    def _run(argv):
        code = main(argv, make_client=FakeClient)
        out = capsys.readouterr()
        return code, out.out, out.err
    return _run
