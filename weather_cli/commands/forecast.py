"""weather forecast — พยากรณ์ล่วงหน้ารายวัน และแนะนำว่าควรพกร่มไหม"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from weather_cli.summary import THAI_DAYS, add_units_option, is_rainy, thai_date, to_unit
from weather_cli.table import render_table

MAX_FORECAST_DAYS = 5  # API ฟรีให้ข้อมูลล่วงหน้าได้ 5 วัน

NAME = "forecast"
HELP = "พยากรณ์ล่วงหน้ารายวัน + แนะนำว่าควรพกร่มไหม"
DATA_TYPE = ("forecast",
             f"พยากรณ์ล่วงหน้ารายวัน 1-{MAX_FORECAST_DAYS} วัน พร้อมคำแนะนำว่าควรพกร่มไหม",
             "weather forecast <เมือง> --days N")


@dataclass
class DailyForecast:
    day: date
    temp_min: float     # °C
    temp_max: float     # °C
    rain_chance: float  # 0.0 - 1.0
    rain_mm: float
    humidity: int
    description: str
    condition_id: int


def summarize_daily(data: dict, days: int) -> list[DailyForecast]:
    """รวมข้อมูลทุก 3 ชั่วโมงให้เป็นรายวัน (ตามเวลาท้องถิ่นของเมืองนั้น)"""
    tz = timezone(timedelta(seconds=data.get("city", {}).get("timezone", 0)))
    groups: dict[date, list[dict]] = defaultdict(list)
    for item in data["list"]:
        local_day = datetime.fromtimestamp(item["dt"], tz).date()
        groups[local_day].append(item)

    result = []
    for day in sorted(groups)[:days]:
        items = groups[day]
        conditions = Counter((i["weather"][0]["id"], i["weather"][0]["description"]) for i in items)
        (cond_id, desc), _ = conditions.most_common(1)[0]
        result.append(DailyForecast(
            day=day,
            temp_min=min(i["main"]["temp_min"] for i in items),
            temp_max=max(i["main"]["temp_max"] for i in items),
            rain_chance=max(i.get("pop", 0) for i in items),
            rain_mm=sum(i.get("rain", {}).get("3h", 0) for i in items),
            humidity=round(sum(i["main"]["humidity"] for i in items) / len(items)),
            description=desc,
            condition_id=cond_id,
        ))
    return result


def umbrella_advice(day: DailyForecast) -> tuple[str, str]:
    """คืนค่า (คำตอบสั้นสำหรับตาราง, ประโยคคำแนะนำ)"""
    if day.rain_chance >= 0.6 or day.rain_mm >= 5:
        return "พกแน่นอน", "☔ ควรพกร่มแน่นอน ฝนมีโอกาสตกสูง"
    if day.rain_chance >= 0.3 or is_rainy(day.condition_id):
        return "พกไว้ก็ดี", "🌂 พกร่มติดตัวไว้ก็ดี อาจมีฝน"
    return "ไม่ต้อง", "😎 ไม่ต้องพกร่ม"


def forecast_overview(days: list[DailyForecast]) -> str:
    """สรุปภาพรวมทั้งช่วงที่พยากรณ์เป็นประโยคเดียว"""
    rain_days = [d for d in days if umbrella_advice(d)[0] != "ไม่ต้อง"]
    hottest = max(days, key=lambda d: d.temp_max)
    if not rain_days:
        rain_text = "ไม่น่ามีฝน ไม่ต้องพกร่ม"
    elif len(rain_days) == len(days):
        rain_text = "มีโอกาสฝนตกทุกวัน ควรพกร่มติดตัว"
    else:
        rain_text = "ควรพกร่มในวัน" + ", ".join(THAI_DAYS[d.day.weekday()] for d in rain_days)
    return f"ภาพรวม {len(days)} วัน: {rain_text} — วันที่ร้อนสุดคือวัน{THAI_DAYS[hottest.day.weekday()]}"


def days_type(value: str) -> int:
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("ต้องเป็นตัวเลข") from None
    if not 1 <= n <= MAX_FORECAST_DAYS:
        raise argparse.ArgumentTypeError(f"ต้องอยู่ระหว่าง 1 ถึง {MAX_FORECAST_DAYS}")
    return n


def add_arguments(parser) -> None:
    parser.add_argument("city", metavar="เมือง", help="ชื่อเมืองภาษาอังกฤษ เช่น Chiang-Mai")
    parser.add_argument("-d", "--days", type=days_type, default=3,
                        help=f"จำนวนวัน 1-{MAX_FORECAST_DAYS} (ค่าเริ่มต้น 3)")
    add_units_option(parser)


def run(args, make_client) -> int:
    client = make_client()
    loc = client.geocode(args.city)
    days = summarize_daily(client.forecast(loc), args.days)

    print(f"📅 พยากรณ์อากาศ {loc.display_name} ล่วงหน้า {len(days)} วัน\n")
    rows = [[thai_date(d.day),
             f"{to_unit(d.temp_min, args.units)} - {to_unit(d.temp_max, args.units)}",
             f"{d.rain_chance * 100:.0f}%",
             d.description,
             umbrella_advice(d)[0]] for d in days]
    print(render_table(["วัน", "อุณหภูมิ", "โอกาสฝน", "สภาพอากาศ", "พกร่ม?"], rows))
    print()
    for d in days:
        print(f"• {thai_date(d.day)}: {umbrella_advice(d)[1]}")
    print()
    print(forecast_overview(days))
    return 0
