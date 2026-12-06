"""ฟังก์ชันช่วยที่ใช้ร่วมกันทุกคำสั่ง: คำบรรยายภาษาคน หน่วย และวันที่ภาษาไทย (ไม่มีการเรียก network)"""

from __future__ import annotations

from datetime import date

THAI_DAYS = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
THAI_MONTHS = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.",
               "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]


def feel_of_temperature(celsius: float) -> str:
    if celsius >= 35:
        return "ร้อนจัด"
    if celsius >= 30:
        return "ร้อน"
    if celsius >= 25:
        return "อบอุ่น"
    if celsius >= 18:
        return "เย็นสบาย"
    return "หนาว"


def feel_of_humidity(percent: int) -> str:
    if percent >= 80:
        return "ชื้นมาก"
    if percent >= 60:
        return "ค่อนข้างชื้น"
    if percent >= 40:
        return "กำลังสบาย"
    return "แห้ง"


def condition_emoji(condition_id: int) -> str:
    """แปลงรหัสสภาพอากาศของ OpenWeatherMap เป็น emoji"""
    group = condition_id // 100
    if group == 2:
        return "⛈️"
    if group == 3:
        return "🌦️"
    if group == 5:
        return "🌧️"
    if group == 6:
        return "❄️"
    if group == 7:
        return "🌫️"
    if condition_id == 800:
        return "☀️"
    if condition_id in (801, 802):
        return "⛅"
    return "☁️"


def is_rainy(condition_id: int) -> bool:
    return condition_id // 100 in (2, 3, 5)


def add_units_option(parser) -> None:
    parser.add_argument("-u", "--units", choices=["metric", "imperial"], default="metric",
                        help="หน่วยอุณหภูมิ: metric = °C (ค่าเริ่มต้น), imperial = °F")


def to_unit(celsius: float, units: str) -> str:
    if units == "imperial":
        return f"{celsius * 9 / 5 + 32:.0f}°F"
    return f"{celsius:.0f}°C"


def thai_date(d: date) -> str:
    return f"{THAI_DAYS[d.weekday()]} {d.day} {THAI_MONTHS[d.month - 1]}"

def air_quality_level(aqi: int) -> str:
    """แปลงระดับ AQI ของ OpenWeather เป็นภาษาไทย"""
    levels = {
        1: "ดี",
        2: "พอใช้",
        3: "ปานกลาง",
        4: "ไม่ดี",
        5: "แย่มาก",
    }
    return levels.get(aqi, "ไม่ทราบระดับ")

def air_quality_emoji(aqi: int) -> str:
    """แสดงสัญลักษณ์ตามระดับคุณภาพอากาศ"""
    emojis = {
        1: "🟢",
        2: "🟡",
        3: "🟠",
        4: "🔴",
        5: "🟣",
    }
    return emojis.get(aqi, "❓")

def air_quality_advice(aqi: int) -> str:
    """คำแนะนำทั่วไปตามระดับคุณภาพอากาศ"""
    advice = {
        1: "สามารถทำกิจกรรมกลางแจ้งได้ตามปกติ",
        2: "ติดตามคุณภาพอากาศเป็นระยะ",
        3: "กลุ่มเสี่ยงควรลดกิจกรรมกลางแจ้งที่ใช้แรงมาก",
        4: "ลดกิจกรรมกลางแจ้ง และพิจารณาสวมหน้ากาก N95",
        5: "หลีกเลี่ยงกิจกรรมกลางแจ้งที่ไม่จำเป็น",
    }
    return advice.get(aqi, "ไม่สามารถประเมินคำแนะนำได้")
