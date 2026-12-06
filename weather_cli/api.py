"""ตัวเชื่อมต่อ OpenWeatherMap API (ใช้เฉพาะ endpoint ที่ใช้ได้กับ API key ฟรี)"""

from __future__ import annotations

import os
from dataclasses import dataclass

import requests

BASE_URL = "https://api.openweathermap.org"
API_KEY_ENV = "OPENWEATHER_API_KEY"


class WeatherError(Exception):
    """ข้อผิดพลาดที่จะแสดงให้ผู้ใช้เห็นเป็นข้อความอ่านง่าย"""


class CityNotFoundError(WeatherError):
    pass


@dataclass(frozen=True)
class Location:
    name: str          # ชื่อภาษาอังกฤษจาก API เช่น "Bangkok"
    display_name: str  # ชื่อภาษาไทยถ้ามี เช่น "กรุงเทพมหานคร"
    country: str
    lat: float
    lon: float


def get_api_key() -> str:
    key = os.getenv(API_KEY_ENV, "").strip()
    if not key:
        raise WeatherError(
            f"ไม่พบ API key — กรุณาตั้งค่าตัวแปร {API_KEY_ENV} "
            "(ดูวิธีขอ key ฟรีได้ใน README.md)"
        )
    return key


class OpenWeatherClient:
    """เรียก API แล้วคืนค่าเป็น dict (ข้อมูลดิบ) — การสรุปผลอยู่ใน summary.py"""

    def __init__(self, api_key: str, timeout: float = 10, session: requests.Session | None = None):
        self.api_key = api_key
        self.timeout = timeout
        self.session = session or requests.Session()

    def _get(self, path: str, **params) -> dict | list:
        params["appid"] = self.api_key
        try:
            resp = self.session.get(BASE_URL + path, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            raise WeatherError(f"เชื่อมต่อ OpenWeatherMap ไม่ได้: {exc}") from exc

        if resp.status_code == 401:
            raise WeatherError(
                "API key ไม่ถูกต้อง (key ที่สมัครใหม่อาจต้องรอประมาณ 1-2 ชั่วโมงก่อนใช้งานได้)"
            )
        if resp.status_code == 429:
            raise WeatherError("เรียก API บ่อยเกินไป ลองใหม่อีกครั้งในอีกสักครู่")
        if resp.status_code >= 400:
            raise WeatherError(f"OpenWeatherMap ตอบกลับด้วยข้อผิดพลาด {resp.status_code}")
        return resp.json()

    def geocode(self, city: str) -> Location:
        """แปลงชื่อเมือง (เช่น "Chiang-Mai") เป็นพิกัด"""
        query = city.replace("-", " ").replace("_", " ").strip()
        results = self._get("/geo/1.0/direct", q=query, limit=1)
        if not results:
            raise CityNotFoundError(f"ไม่พบเมือง \"{city}\" — ลองสะกดเป็นภาษาอังกฤษ เช่น Chiang-Mai")
        r = results[0]
        local_names = r.get("local_names") or {}
        return Location(
            name=r["name"],
            display_name=local_names.get("th", r["name"]),
            country=r.get("country", ""),
            lat=r["lat"],
            lon=r["lon"],
        )

    def current(self, loc: Location) -> dict:
        """อากาศปัจจุบัน (Current Weather API) — ขอเป็นหน่วย metric เสมอ แล้วค่อยแปลงตอนแสดงผล"""
        return self._get("/data/2.5/weather", lat=loc.lat, lon=loc.lon, units="metric", lang="th")

    def forecast(self, loc: Location) -> dict:
        """พยากรณ์ 5 วัน ทุก 3 ชั่วโมง (5 Day / 3 Hour Forecast API)"""
        return self._get("/data/2.5/forecast", lat=loc.lat, lon=loc.lon, units="metric", lang="th")

    def air_pollution(self, loc: Location) -> dict:
        """ตรวจสอบคุณภาพอากาศปัจจุบัน (Air Pollution API)"""
        return self._get(
            "/data/2.5/air_pollution",
            lat=loc.lat,
            lon=loc.lon,
        )