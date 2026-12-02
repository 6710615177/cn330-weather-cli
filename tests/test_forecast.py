from datetime import date

import pytest

from conftest import FORECAST, FakeClient
from weather_cli.cli import main
from weather_cli.commands.forecast import DailyForecast, summarize_daily, umbrella_advice


def test_summarize_daily_groups_by_local_date():
    days = summarize_daily(FORECAST, 3)
    assert [d.day for d in days] == [date(2026, 11, 28), date(2026, 11, 29), date(2026, 11, 30)]
    assert days[0].temp_max == 35 and days[0].temp_min == 29
    assert days[1].rain_chance == 0.8 and days[1].rain_mm == 9
    assert days[1].description == "ฝนปานกลาง"


@pytest.mark.parametrize("pop, rain, cond, expected", [
    (0.8, 0, 800, "พกแน่นอน"),
    (0.1, 6, 500, "พกแน่นอน"),
    (0.35, 0, 803, "พกไว้ก็ดี"),
    (0.1, 0, 500, "พกไว้ก็ดี"),
    (0.0, 0, 800, "ไม่ต้อง"),
])
def test_umbrella_advice(pop, rain, cond, expected):
    day = DailyForecast(date(2026, 1, 1), 20, 30, pop, rain, 50, "", cond)
    assert umbrella_advice(day)[0] == expected


def test_forecast(run):
    code, out, _ = run(["forecast", "Chiang-Mai", "--days", "3"])
    assert code == 0
    assert "ล่วงหน้า 3 วัน" in out
    assert "อาทิตย์ 29 พ.ย." in out
    assert "ควรพกร่มแน่นอน" in out
    assert "ภาพรวม 3 วัน" in out


def test_forecast_days_out_of_range():
    with pytest.raises(SystemExit):
        main(["forecast", "Bangkok", "--days", "9"], make_client=FakeClient)
