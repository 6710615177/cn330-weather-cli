from weather_cli.cli import main


def test_now_single_city(run):
    code, out, _ = run(["now", "Bangkok"])
    assert code == 0
    assert "กรุงเทพมหานคร ตอนนี้เมฆกระจาย" in out
    assert "อากาศร้อนจัด" in out
    assert "ร้อนที่สุด" not in out  # เมืองเดียวไม่ต้องเปรียบเทียบ


def test_now_compares_cities(run):
    code, out, _ = run(["now", "Bangkok", "Chiang-Mai"])
    assert code == 0
    assert "ร้อนที่สุด: กรุงเทพมหานคร" in out
    assert "เย็นที่สุด: เชียงใหม่" in out
    assert "ฝนตกที่: เชียงใหม่" in out


def test_now_imperial(run):
    _, out, _ = run(["now", "Bangkok", "--units", "imperial"])
    assert "91°F" in out


def test_unknown_city_is_friendly_error(run):
    code, _, err = run(["now", "Atlantis"])
    assert code == 1 and "ไม่พบเมือง" in err


def test_missing_api_key_message(capsys, monkeypatch):
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    monkeypatch.setattr("weather_cli.cli.load_dotenv", lambda *a: None)
    code = main(["now", "Bangkok"])
    assert code == 1 and "OPENWEATHER_API_KEY" in capsys.readouterr().err
