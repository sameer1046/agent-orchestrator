from mcp_langgraph_demo.agent import create_model
from mcp_langgraph_demo.mcp_server import add_numbers, get_weather


def test_create_model_uses_nvidia_openai_compatible_endpoint(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")

    model = create_model()

    assert model.model_name == "openai/gpt-oss-20b"
    assert model.openai_api_base == "https://integrate.api.nvidia.com/v1"


def test_get_weather_uses_normalized_city_names():
    assert get_weather("  SEATTLE ") == "Cool and rainy, 12°C."


def test_get_weather_handles_unknown_city():
    assert get_weather("Paris") == "No demo weather data is available for Paris."


def test_add_numbers_is_numeric_only():
    assert add_numbers(2.5, 3.5) == 6
