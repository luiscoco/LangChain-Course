# Prompt #117 - Project: running the planner
# Run prompt: "Plan 2 days in Lisbon. My budget is 300 euros."

from p115_trip_tools import TOOLS
from p116_trip_plan import planner

TOOL_NAMES = {t.name for t in TOOLS}
request = {"messages": [
    ("user", "Plan 2 days in Lisbon. My budget is 300 euros.")]}

plan = None
for chunk in planner.stream(request, stream_mode="updates"):
    for step, update in chunk.items():
        update = update or {}
        for message in update.get("messages", []):
            if message.name in TOOL_NAMES:  # show live tool data as it arrives
                print(f"  [{message.name}] {message.content}")
        plan = update.get("structured_response", plan)

print(f"\n{plan.city.upper()}  |  {plan.local_time}  |  {plan.weather}")
print(f"Budget: {plan.budget}")
for day in plan.days:
    print(f"Day {day.day}: {day.plan}")
print("Pack:", ", ".join(plan.packing))
