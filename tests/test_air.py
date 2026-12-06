
import pytest

from weather_cli.api import WeatherError
from weather_cli.commands.air import parse_air

def test_air_single_city(run):
    code, out, _ = run(["air", "Bangkok"])

    assert code == 0
    assert "กรุงเทพมหานคร" in out
    assert "4/5" in out
    assert "ไม่ดี" in out
    assert "58.2" in out
    assert "82.4" in out
    assert "คำแนะนำ" in out
    assert "คุณภาพอากาศดีที่สุด" not in out

def test_air_compares_cities(run):
    code, out, _ = run(["air", "Bangkok", "Chiang-Mai"])

    assert code == 0
    assert "คุณภาพอากาศดีที่สุด: เชียงใหม่" in out
    assert "คุณภาพอากาศแย่ที่สุด: กรุงเทพมหานคร" in out
    assert "PM2.5 ต่ำที่สุด: เชียงใหม่" in out
    assert "PM2.5 สูงที่สุด: กรุงเทพมหานคร" in out

def test_air_unknown_city(run):
    code, _, err = run(["air", "Atlantis"])

    assert code == 1
    assert "ไม่พบเมือง" in err

def test_parse_air():
    data = {
        "list": [
            {
                "main": {"aqi": 3},
                "components": {
                    "pm2_5": 32.5,
                    "pm10": 45.8,
                },
            }
        ],
    }

    result = parse_air(data, "Bangkok")

    assert result.city == "Bangkok"
    assert result.aqi == 3
    assert result.pm2_5 == 32.5
    assert result.pm10 == 45.8

def test_parse_air_empty_data():
    data = {"list": []}

    with pytest.raises(WeatherError, match="ไม่พบข้อมูล"):
        parse_air(data, "Bangkok")

def test_parse_air_missing_components():
    data = {
        "list": [
            {
                "main": {"aqi": 4}
            }
        ],
    }

    with pytest.raises(WeatherError, match="ไม่สมบูรณ์"):
        parse_air(data, "Bangkok")
    
def test_air_help(run):
    code, out, _ = run(["help", "air"])

    assert code == 0
    assert "weather air" in out
