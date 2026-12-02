"""weather — CLI ดูสภาพอากาศจาก OpenWeatherMap แบบอ่านง่ายเป็นภาษาไทย"""

__version__ = "0.1.0"

from weather_cli.commands import list_cmd
from weather_cli.commands import list_cmd, now

COMMANDS = [
    list_cmd,
    now,
]