"""จุดเริ่มต้นของคำสั่ง `weather`

    weather help                         แสดงคำสั่งทั้งหมด
    weather list                         แสดงประเภทข้อมูล: current, forecast
    weather now Bangkok Chiang-Mai       อากาศตอนนี้ + เปรียบเทียบหลายเมือง
    weather forecast Chiang-Mai --days 3 พยากรณ์รายวัน + แนะนำว่าควรพกร่มไหม
    weather air Bangkok Chiang-Mai       เช็คค่าฝุ่น PM2.5/PM10 + เปรียบเทียบหลายเมือง

คำสั่งย่อยแต่ละตัวอยู่ใน weather_cli/commands/
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable

from dotenv import load_dotenv

from weather_cli import __version__
from weather_cli.api import OpenWeatherClient, WeatherError, get_api_key
from weather_cli.commands import COMMANDS

ClientFactory = Callable[[], OpenWeatherClient]


def default_client() -> OpenWeatherClient:
    return OpenWeatherClient(get_api_key())


def build_parser() -> tuple[argparse.ArgumentParser, dict[str, argparse.ArgumentParser]]:
    parser = argparse.ArgumentParser(
        prog="weather",
        description="ดูสภาพอากาศแบบอ่านง่ายเป็นภาษาไทย (ข้อมูลจาก OpenWeatherMap)",
        epilog="ตัวอย่าง: weather now Bangkok Chiang-Mai | weather forecast Phuket --days 3 | weather air Bangkok Chiang-Mai"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", metavar="<คำสั่ง>")

    p_help = sub.add_parser("help", help="แสดงคำสั่งทั้งหมด หรือวิธีใช้ของคำสั่งที่ระบุ")
    p_help.add_argument("topic", nargs="?", help="ชื่อคำสั่งที่อยากดูวิธีใช้ เช่น forecast")
    parsers = {"help": p_help}

    for cmd in COMMANDS:
        p = sub.add_parser(cmd.NAME, help=cmd.HELP)
        cmd.add_arguments(p)
        p.set_defaults(func=cmd.run)
        parsers[cmd.NAME] = p
    return parser, parsers


def _use_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def _load_env() -> None:
    """อ่าน .env จากโฟลเดอร์ปัจจุบัน และ (ถ้าเป็นไฟล์ .exe) จากโฟลเดอร์ที่วาง weather.exe ไว้"""
    load_dotenv()
    if getattr(sys, "frozen", False):
        load_dotenv(Path(sys.executable).with_name(".env"))


def main(argv: list[str] | None = None, make_client: ClientFactory = default_client) -> int:
    _use_utf8_output()
    _load_env()
    parser, parsers = build_parser()
    args = parser.parse_args(argv)

    if args.command is None and argv is None and getattr(sys, "frozen", False):
        # ดับเบิลคลิก weather.exe: แสดงวิธีใช้แล้วรอ ไม่ให้หน้าต่างปิดทันที
        parser.print_help()
        print("\nนี่คือโปรแกรม command line — เปิด PowerShell ในโฟลเดอร์นี้แล้วพิมพ์ เช่น")
        print("  .\\weather.exe now Bangkok")
        input("\nกด Enter เพื่อปิด...")
        return 0

    if args.command in (None, "help"):
        topic = getattr(args, "topic", None)
        if topic and topic not in parsers:
            parser.error(f"ไม่มีคำสั่ง '{topic}' — คำสั่งที่มี: {', '.join(parsers)}")
        (parsers[topic] if topic else parser).print_help()
        return 0

    try:
        return args.func(args, make_client)
    except WeatherError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
