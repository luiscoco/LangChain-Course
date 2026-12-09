# Prompt #99 - Project: a currency API tool
# Run prompt: "How many Japanese yen do I get for 500 euros?"
# Uses the free Frankfurter API (European Central Bank rates): no key needed.

import httpx
from langchain.chat_models import init_chat_model
from langchain.tools import ToolException, tool


@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert money with today's exchange rate.

    Currencies are 3-letter ISO codes, such as EUR, USD or JPY.
    """
    response = httpx.get("https://api.frankfurter.dev/v1/latest", timeout=10,
                         params={"base": from_currency.upper(),
                                 "symbols": to_currency.upper()})
    if response.status_code != 200:
        raise ToolException(f"Unknown currency: {from_currency} or {to_currency}")
    data = response.json()
    rate = data["rates"][to_currency.upper()]
    return (f"{amount:,.2f} {data['base']} = {amount * rate:,.2f} "
            f"{to_currency.upper()} (rate {rate}, {data['date']})")


convert_currency.handle_tool_error = True


# Runs only when you start THIS file, not when another file imports it:
if __name__ == "__main__":
    print(convert_currency.invoke({"amount": 100, "from_currency": "EUR",
                                   "to_currency": "USD"}))

    model = init_chat_model("anthropic:claude-haiku-5-5")
    model = model.bind_tools([convert_currency])
    messages = [("human", "How many Japanese yen do I get for 500 euros?")]
    ai_message = model.invoke(messages)  # one round: ask, run the tools, answer
    messages.append(ai_message)
    messages += [convert_currency.invoke(call) for call in ai_message.tool_calls]
    print(model.invoke(messages).text)
