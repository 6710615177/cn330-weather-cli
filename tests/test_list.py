from weather_cli.commands import COMMANDS


def test_list_works_without_api_key(run, monkeypatch):
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    code, out, _ = run(["list"])
    assert code == 0


def test_list_shows_every_data_type(run):
    _, out, _ = run(["list"])
    for cmd in COMMANDS:
        if hasattr(cmd, "DATA_TYPE"):
            assert cmd.DATA_TYPE[0] in out
