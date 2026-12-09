# Prompt #91 - A Pydantic args_schema
# Run prompt: "Find me flights from Madrid to Rome for 2 adults on 2026-12-20."

from langchain.chat_models import init_chat_model
from langchain.tools import tool
from pydantic import BaseModel, Field, ValidationError


class FlightSearch(BaseModel):
    origin: str = Field(description="3-letter IATA airport code, such as MAD",
                        min_length=3, max_length=3)
    destination: str = Field(description="3-letter IATA airport code",
                             min_length=3, max_length=3)
    date: str = Field(description="Departure date, YYYY-MM-DD")
    adults: int = Field(default=1, ge=1, le=9)


@tool(args_schema=FlightSearch)
def search_flights(origin: str, destination: str, date: str, adults: int = 1):
    """Search flights between two airports on one day."""
    return f"3 flights {origin}->{destination} on {date} for {adults} adult(s)."


# The schema checks the arguments BEFORE your function runs:
try:
    search_flights.invoke({"origin": "Madrid", "destination": "FCO",
                           "date": "2026-12-20", "adults": 2})
except ValidationError as error:
    print("rejected:", error.errors()[0]["loc"], error.errors()[0]["msg"])

model = init_chat_model("anthropic:claude-haiku-5-5")
response = model.bind_tools([search_flights]).invoke(
    "Find me flights from Madrid to Rome for 2 adults on 2026-12-20.")
call = response.tool_calls[0]
print("args:", call["args"])
print(search_flights.invoke(call["args"]))
