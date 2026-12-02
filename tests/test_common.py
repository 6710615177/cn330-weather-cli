from datetime import date

import pytest

from weather_cli.summary import feel_of_temperature, thai_date, to_unit
from weather_cli.table import display_width


def test_feel_of_temperature():
    assert feel_of_temperature(36) == "ร้อนจัด"
    assert feel_of_temperature(26) == "อบอุ่น"
    assert feel_of_temperature(15) == "หนาว"


def test_to_unit():
    assert to_unit(33, "metric") == "33°C"
    assert to_unit(33, "imperial") == "91°F"


def test_thai_date():
    assert thai_date(date(2026, 11, 29)) == "อาทิตย์ 29 พ.ย."


def test_display_width_ignores_thai_marks():
    assert display_width("เชียงใหม่") == 7  # ี และ ่ ไม่กินที่
    assert display_width("abc") == 3


def test_help_works_without_api_key(run, monkeypatch):
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    code, out, _ = run(["help"])
    assert code == 0 and "help" in out


def test_no_command_shows_help(run):
    code, out, _ = run([])
    assert code == 0 and "usage: weather" in out


def test_help_unknown_topic():
    from weather_cli.cli import main
    with pytest.raises(SystemExit):
        main(["help", "nope"])
