"""weather — CLI ดูสภาพอากาศจาก OpenWeatherMap แบบอ่านง่ายเป็นภาษาไทย"""

__version__ = "0.1.0"

from weather_cli.commands import list_cmd

COMMANDS = [
    list_cmd,
]