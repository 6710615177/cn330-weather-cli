"""weather air — ตรวจสอบคุณภาพอากาศและเปรียบเทียบค่าฝุ่นหลายเมือง"""

from __future__ import annotations

from dataclasses import dataclass

from weather_cli.api import WeatherError
from weather_cli.summary import (
    air_quality_level,
    air_quality_emoji,
    air_quality_advice,
)
from weather_cli.table import render_table

NAME = "air"
HELP = "ตรวจสอบคุณภาพอากาศและค่าฝุ่น PM2.5 / PM10"

DATA_TYPE = (
    "air_pollution",
    "คุณภาพอากาศ: AQI, PM2.5, PM10 พร้อมคำแนะนำสุขภาพ",
    "weather air <เมือง> [<เมือง> ...]",
)

@dataclass
class AirQuality:
    city: str
    aqi: int
    pm2_5: float
    pm10: float

def parse_air(data: dict, display_name: str) -> AirQuality:
    """แปลงข้อมูลดิบจาก Air Pollution API เป็น AirQuality"""

    records = data.get("list")

    if not records:
        raise WeatherError(
            f"ไม่พบข้อมูลคุณภาพอากาศของ {display_name}"
        )

    try:
        record = records[0]
        components = record["components"]

        return AirQuality(
            city=display_name,
            aqi=record["main"]["aqi"],
            pm2_5=components["pm2_5"],
            pm10=components["pm10"],
        )

    except (KeyError, TypeError, IndexError) as exc:
        raise WeatherError(
            f"ข้อมูลคุณภาพอากาศของ {display_name} ไม่สมบูรณ์"
        ) from exc

def describe_air(w: AirQuality) -> str:
    """สรุปคุณภาพอากาศและคำแนะนำสุขภาพ"""
    return (
        f"{air_quality_emoji(w.aqi)} {w.city} "
        f"คุณภาพอากาศระดับ{air_quality_level(w.aqi)} "
        f"(OpenWeather AQI {w.aqi}/5)\n"
        f"PM2.5: {w.pm2_5:.1f} µg/m³ | "
        f"PM10: {w.pm10:.1f} µg/m³\n"
        f"คำแนะนำ: {air_quality_advice(w.aqi)}"
    )

def compare_cities(cities: list[AirQuality]) -> list[str]:
    """เปรียบเทียบคุณภาพอากาศระหว่างเมือง"""

    if len(cities) < 2:
        return []

    best = min(cities, key=lambda c: (c.aqi, c.pm2_5))
    worst = max(cities, key=lambda c: (c.aqi, c.pm2_5))

    lowest_pm25 = min(cities, key=lambda c: c.pm2_5)
    highest_pm25 = max(cities, key=lambda c: c.pm2_5)

    return [
        f"🟢 คุณภาพอากาศดีที่สุด: {best.city} (AQI {best.aqi}/5)",
        f"🔴 คุณภาพอากาศแย่ที่สุด: {worst.city} (AQI {worst.aqi}/5)",
        f"🍃 PM2.5 ต่ำที่สุด: {lowest_pm25.city} ({lowest_pm25.pm2_5:.1f} µg/m³)",
        f"⚠️ PM2.5 สูงที่สุด: {highest_pm25.city} ({highest_pm25.pm2_5:.1f} µg/m³)",
    ]

def add_arguments(parser) -> None:
    parser.add_argument(
        "cities",
        nargs="+",
        metavar="เมือง",
        help="ชื่อเมืองภาษาอังกฤษ ใช้ - แทนช่องว่างได้ เช่น Chiang-Mai",
    )

def run(args, make_client) -> int:
    client = make_client()
    cities = []

    for name in args.cities:
        loc = client.geocode(name)
        data = client.air_pollution(loc)
        cities.append(parse_air(data, loc.display_name))

    for w in cities:
        print(describe_air(w))
        print()

    rows = [
        [
            w.city,
            f"{w.aqi}/5",
            air_quality_level(w.aqi),
            f"{w.pm2_5:.1f}",
            f"{w.pm10:.1f}",
        ]
        for w in cities
    ]

    print(render_table(
        [
            "เมือง",
            "OpenWeather AQI",
            "คุณภาพอากาศ",
            "PM2.5 (µg/m³)",
            "PM10 (µg/m³)",
        ],
        rows,
    ))

    if len(cities) > 1:
        print()
        print("\n".join(compare_cities(cities)))

    return 0
