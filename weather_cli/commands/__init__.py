"""คำสั่งย่อยแต่ละตัวอยู่ในไฟล์ของตัวเอง"""

from weather_cli.commands import air, forecast, list_cmd, now

COMMANDS = [
    list_cmd,
    now,
    forecast,
    air,
]
