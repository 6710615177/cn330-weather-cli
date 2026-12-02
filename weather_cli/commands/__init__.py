"""คำสั่งย่อยแต่ละตัวอยู่ในไฟล์ของตัวเอง"""

from weather_cli.commands import forecast, list_cmd

COMMANDS = [
    list_cmd,
    forecast,
]
