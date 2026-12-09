# Prompt #98 - Project: a weather API tool
# Run prompt: "Do I need a jacket in Lisbon right now?"
# Uses the free Open-Meteo API: no key needed.

import httpx
from langchain.chat_models import init_chat_model
from langchain.tools import ToolException, tool

WEATHER = {0: "clear sky", 1: "mainly clear", 2: "partly cloudy",
           3: "overcast", 45: "fog", 51: "light drizzle", 61: "light rain",
           63: "rain", 65: "heavy rain", 71: "light snow", 80: "rain showers",
           95: "thunderstorm"}


@tool
def get_weather(city: str) -> str:
    """Get the current weather in a city: temperature, wind and sky."""
    places = httpx.get("https://geocoding-api.open-meteo.com/v1/search",
                       params={"name": city, "count": 1}, timeout=10).json()
    if not places.get("results"):
        raise ToolException(f"City {city!r} not found. Check the spelling.")
    place = places["results"][0]
    now = httpx.get("https://api.open-meteo.com/v1/forecast", timeout=10, params={
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m,wind_speed_10m,weather_code",
    }).json()["current"]
    sky = WEATHER.get(now["weather_code"], "unknown")
    return (f"{place['name']}, {place['country']}: {now['temperature_2m']} °C, "
            f"wind {now['wind_speed_10m']} km/h, {sky}")


get_weather.handle_tool_error = True


# Runs only when you start THIS file, not when another file imports it:
if __name__ == "__main__":
    # 1. Test the tool on its own first: no model, no cost.
    print(get_weather.invoke({"city": "Lisbon"}))

    # 2. Then give it to the model.
    model = init_chat_model("anthropic:claude-haiku-5-5")
    model = model.bind_tools([get_weather])
    messages = [("human", "Do I need a jacket in Lisbon right now?")]
    ai_message = model.invoke(messages)  # one round: ask, run the tools, answer
    messages.append(ai_message)
    messages += [get_weather.invoke(call) for call in ai_message.tool_calls]
    print(model.invoke(messages).text)
