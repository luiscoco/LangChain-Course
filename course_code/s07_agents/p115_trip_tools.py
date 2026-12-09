# Prompt #115 - Project: weather, currency and time-zone tools
# Run this file to test the three tools alone (free APIs, no keys),
# then see which tool a real model picks for a question.

import httpx
from langchain.tools import ToolException, tool

GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST = "https://api.open-meteo.com/v1/forecast"
RATES = "https://api.frankfurter.dev/v1/latest"
SKY = {0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
       45: "fog", 61: "light rain", 63: "rain", 71: "snow", 95: "thunderstorm"}


def find_city(city: str) -> dict:
    """Shared helper (not a tool): city name -> name, country and coordinates."""
    places = httpx.get(GEOCODING, params={"name": city, "count": 1},
                       timeout=10).json()
    if not places.get("results"):
        raise ToolException(f"City {city!r} not found. Check the spelling.")
    return places["results"][0]


@tool
def get_weather(city: str) -> str:
    """Get the current weather in a city."""
    place = find_city(city)
    now = httpx.get(FORECAST, timeout=10, params={
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m,weather_code"}).json()["current"]
    sky = SKY.get(now["weather_code"], "unknown sky")
    return f"{place['name']}: {now['temperature_2m']} °C, {sky}"


@tool
def local_time(city: str) -> str:
    """Get the current local date and time in a city, and its time zone."""
    place = find_city(city)
    data = httpx.get(FORECAST, timeout=10, params={
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m", "timezone": "auto"}).json()
    when = data["current"]["time"].replace("T", " ")
    return f"{place['name']}: {when} ({data['timezone']})"


@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert money with today's rate. Use 3-letter codes such as EUR or JPY."""
    source, target = from_currency.upper(), to_currency.upper()
    if source == target:  # e.g. a euro budget for Lisbon: the API refuses this
        return f"{amount:,.2f} {source}: same currency, nothing to convert"
    response = httpx.get(RATES, timeout=10, params={
        "base": source, "symbols": target})
    if response.status_code != 200:
        raise ToolException(f"Unknown currency: {from_currency} or {to_currency}")
    rate = response.json()["rates"][target]
    return f"{amount:,.2f} {source} = {amount * rate:,.0f} {target}"


TOOLS = [get_weather, local_time, convert_currency]
for one_tool in TOOLS:
    one_tool.handle_tool_error = True

if __name__ == "__main__":  # test every tool alone: no model, no cost
    print(get_weather.invoke({"city": "Tokyo"}))
    print(local_time.invoke({"city": "Tokyo"}))
    print(convert_currency.invoke({"amount": 600, "from_currency": "EUR",
                                   "to_currency": "JPY"}))
    print(local_time.invoke({"city": "Hogwarts"}))  # the error the model reads

    # One cheap model call: does the model pick the right tool and arguments?
    from langchain.chat_models import init_chat_model
    model = init_chat_model("anthropic:claude-haiku-5-5").bind_tools(TOOLS)
    reply = model.invoke("How much is 600 euros in Japanese yen?")
    print("model picks:", [(c["name"], c["args"]) for c in reply.tool_calls])
