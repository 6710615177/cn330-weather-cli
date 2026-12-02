"""weather list — แสดงประเภทข้อมูลที่ให้บริการ

รายการมาจาก DATA_TYPE ของแต่ละคำสั่งใน weather_cli/commands
เพิ่มคำสั่งใหม่เมื่อไหร่ก็จะขึ้นในรายการเองโดยไม่ต้องแก้ไฟล์นี้
"""

from weather_cli.table import render_table

NAME = "list"
HELP = "แสดงประเภทข้อมูลที่ให้บริการ (current, forecast)"


def add_arguments(parser) -> None:
    pass


def run(args, make_client) -> int:
    from weather_cli.commands import COMMANDS

    rows = [list(cmd.DATA_TYPE) for cmd in COMMANDS if hasattr(cmd, "DATA_TYPE")]
    if not rows:
        print("ยังไม่มีประเภทข้อมูลที่ให้บริการ")
        return 0
    print("ประเภทข้อมูลที่ให้บริการ (ข้อมูลจาก OpenWeatherMap)\n")
    print(render_table(["ประเภท", "รายละเอียด", "คำสั่ง"], rows))
    return 0
