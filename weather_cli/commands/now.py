"""weather now — อากาศตอนนี้ สรุปเป็นภาษาคน และเปรียบเทียบหลายเมืองในคำสั่งเดียว"""

from __future__ import annotations

from dataclasses import dataclass

from weather_cli.summary import (
    add_units_option,
    condition_emoji,
    feel_of_humidity,
    feel_of_temperature,
    is_rainy,
    to_unit,
)
from weather_cli.table import render_table

NAME = "now"
HELP = "อากาศตอนนี้ (ใส่หลายเมืองเพื่อเปรียบเทียบได้)"
DATA_TYPE = ("current",
             "อากาศปัจจุบัน: อุณหภูมิ ความรู้สึก ความชื้น ลม พร้อมสรุปเป็นภาษาคน",
             "weather now <เมือง> [<เมือง> ...]")


@dataclass
class CurrentWeather:
    city: str
    temp: float        # °C
    feels_like: float  # °C
    humidity: int      # %
    description: str
    condition_id: int
    wind_kmh: float


def parse_current(data: dict, display_name: str | None = None) -> CurrentWeather:
    weather = data["weather"][0]
    return CurrentWeather(
        city=display_name or data.get("name", "?"),
        temp=data["main"]["temp"],
        feels_like=data["main"]["feels_like"],
        humidity=data["main"]["humidity"],
        description=weather["description"],
        condition_id=weather["id"],
        wind_kmh=data.get("wind", {}).get("speed", 0) * 3.6,
    )


def describe_current(w: CurrentWeather, units: str = "metric") -> str:
    return (
        f"{condition_emoji(w.condition_id)} {w.city} ตอนนี้{w.description} "
        f"อุณหภูมิ {to_unit(w.temp, units)} (รู้สึกเหมือน {to_unit(w.feels_like, units)}) "
        f"อากาศ{feel_of_temperature(w.feels_like)} "
        f"ความชื้น {w.humidity}% {feel_of_humidity(w.humidity)} "
        f"ลม {w.wind_kmh:.0f} กม./ชม."
    )


def compare_cities(cities: list[CurrentWeather], units: str = "metric") -> list[str]:
    """ประโยคเปรียบเทียบหลายเมือง (ต้องมีอย่างน้อย 2 เมือง)"""
    if len(cities) < 2:
        return []
    hottest = max(cities, key=lambda c: c.feels_like)
    coolest = min(cities, key=lambda c: c.feels_like)
    driest = min(cities, key=lambda c: c.humidity)
    lines = [
        f"🔥 ร้อนที่สุด: {hottest.city} (รู้สึกเหมือน {to_unit(hottest.feels_like, units)})",
        f"🧊 เย็นที่สุด: {coolest.city} (รู้สึกเหมือน {to_unit(coolest.feels_like, units)})",
        f"💧 อากาศแห้งที่สุด: {driest.city} (ความชื้น {driest.humidity}%)",
    ]
    rainy = [c.city for c in cities if is_rainy(c.condition_id)]
    if rainy:
        lines.append("🌧️ ตอนนี้ฝนตกที่: " + ", ".join(rainy))
    return lines


def add_arguments(parser) -> None:
    parser.add_argument("cities", nargs="+", metavar="เมือง",
                        help="ชื่อเมืองภาษาอังกฤษ ใช้ - แทนช่องว่างได้ เช่น Chiang-Mai")
    add_units_option(parser)


def run(args, make_client) -> int:
    client = make_client()
    cities = []
    for name in args.cities:
        loc = client.geocode(name)
        cities.append(parse_current(client.current(loc), loc.display_name))

    for w in cities:
        print(describe_current(w, args.units))

    if len(cities) > 1:
        print()
        rows = [[w.city, to_unit(w.temp, args.units), to_unit(w.feels_like, args.units),
                 f"{w.humidity}%", w.description] for w in cities]
        print(render_table(["เมือง", "อุณหภูมิ", "รู้สึกเหมือน", "ความชื้น", "สภาพอากาศ"], rows))
        print()
        print("\n".join(compare_cities(cities, args.units)))
    return 0
