# Prompt #116 - Project: a structured trip plan
# Run prompt: "Plan 3 days in Tokyo. My budget is 600 euros."

from langchain.agents import create_agent
from pydantic import BaseModel, Field

from p115_trip_tools import TOOLS


class DayPlan(BaseModel):
    day: int
    plan: str = Field(description="Morning, afternoon and evening, 1-2 sentences")


class TripPlan(BaseModel):
    """A short trip plan, based on live tool data."""

    city: str
    local_time: str = Field(description="The local time now, from the tool")
    weather: str = Field(description="The current weather, from the tool")
    budget: str = Field(description="The budget in local money, from the tool")
    days: list[DayPlan]
    packing: list[str] = Field(description="3 to 5 items that fit the weather")


SYSTEM = """You are a trip planner.
Before you plan, call get_weather, local_time and convert_currency for the city.
Use only numbers that the tools return. Keep every day plan short."""

planner = create_agent("anthropic:claude-haiku-5-5", tools=TOOLS,
                       system_prompt=SYSTEM, response_format=TripPlan)

if __name__ == "__main__":
    result = planner.invoke({"messages": [
        ("user", "Plan 3 days in Tokyo. My budget is 600 euros.")]})
    plan = result["structured_response"]
    print(plan.model_dump_json(indent=2))
