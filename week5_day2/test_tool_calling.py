import json

import tool_calling


def test_get_weather_chennai():
    result = tool_calling.get_weather("Chennai")

    assert result["city"] == "Chennai"
    assert result["temp_c"] == 31
    assert result["condition"] == "light rain"


def test_get_weather_unknown_city():
    result = tool_calling.get_weather("Unknown")

    assert "error" in result


def test_tool_schema():
    function = tool_calling.tools[0]["function"]

    assert function["name"] == "get_weather"
    assert function["parameters"]["required"] == ["city"]

    arguments = json.loads('{"city": "Chennai"}')
    assert arguments["city"] == "Chennai"
