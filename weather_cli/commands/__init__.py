"""คำสั่งย่อยแต่ละตัวอยู่ในไฟล์ของตัวเอง"""

from weather_cli.commands import list_cmd
from weather_cli.commands import now

COMMANDS = [
    list_cmd,
    now,
]
