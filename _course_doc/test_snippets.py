"""Runs the course_code snippets without an API key, with a scripted fake model instead of Claude.

Checks that every snippet imports, calls the real LangChain APIs correctly and runs to the end.
The answers are scripted, so this tests the code, not the model.

Run:  .venv\\Scripts\\python.exe _course_doc\\test_snippets.py [s01_welcome ...]
"""
import builtins
import contextlib
import hashlib
import math
import os
import shutil
import io
import json
import logging
import re
import runpy
import sys
import traceback
from pathlib import Path
from types import SimpleNamespace

import httpx
import requests
import langsmith
import pytest
import uuid
import warnings
import langchain.agents.factory
import langchain.agents.middleware.model_fallback
import langchain.agents.middleware.summarization
import langchain.chat_models
import langchain.embeddings
import langchain.embeddings.base
import langchain_anthropic
import langchain_mcp_adapters.client
import langchain_ollama
from langchain_core.embeddings import Embeddings
from langchain_core.tools import StructuredTool
from langchain_core.globals import set_llm_cache
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, AIMessageChunk
from langchain_core.outputs import ChatGenerationChunk
from langsmith.schemas import Example
from pydantic import ConfigDict

ROOT = Path(__file__).resolve().parent.parent
os.environ["ANTHROPIC_API_KEY"] = "sk-ant-EXAMPLE-not-a-real-key-WXYZ"  # load_dotenv() keeps it: never the real key
CODE = ROOT / "course_code"
USAGE = {"input_tokens": 14, "output_tokens": 9, "total_tokens": 23}


class ScriptedModel(GenericFakeChatModel):
    """A fake chat model that also accepts tools (needed by create_agent and with_structured_output).

    Extra constructor arguments (model, temperature, max_tokens...) are kept as attributes,
    so snippets can print them like they would on the real class.
    """

    model_config = ConfigDict(extra="allow")

    def bind_tools(self, tools, **kwargs):
        return self

    def get_num_tokens_from_messages(self, messages, tools=None, **kwargs):
        """Stands in for Anthropic's token-counting API: about 4 characters per token."""
        from langchain_core.utils.function_calling import convert_to_openai_tool
        return len(json.dumps([convert_to_openai_tool(t) for t in tools or []]) + str(messages)) // 4

    def _stream(self, messages, stop=None, run_manager=None, **kwargs):
        """Streams text word by word, and tool calls as one chunk (the parent class can't stream those)."""
        message = self._generate(messages, stop=stop, **kwargs).generations[0].message
        pieces = [p for p in re.split(r"(\s)", message.content) if p] if isinstance(message.content, str) else []
        if message.tool_calls or not pieces:
            pieces = [message.content]
        for i, piece in enumerate(pieces):
            last = i == len(pieces) - 1
            chunk = ChatGenerationChunk(message=AIMessageChunk(
                content=piece, id=message.id,
                tool_call_chunks=[{"name": c["name"], "args": json.dumps(c["args"]), "id": c["id"], "index": n}
                                  for n, c in enumerate(message.tool_calls)] if last else [],
                usage_metadata=message.usage_metadata if last else None,
                response_metadata=message.response_metadata if last else {},
                chunk_position="last" if last else None))
            if run_manager:
                run_manager.on_llm_new_token(piece if isinstance(piece, str) else "", chunk=chunk)
            yield chunk


class Answers:
    """Hands out the scripted answers in order. An Exception in the list is raised instead."""

    def __init__(self, items):
        self.items = list(items)

    def __iter__(self):
        return self

    def __next__(self):
        if not self.items:
            raise StopIteration
        item = self.items.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def ai(text="", **tool_call):
    """An AIMessage with text, or with one tool call: ai(name="roll_dice", args={})."""
    calls = [{"name": tool_call["name"], "args": tool_call.get("args", {}), "id": "call_1"}] if tool_call else []
    return AIMessage(content=text, tool_calls=calls, usage_metadata=USAGE)


INVOICE_GOOD = {  # what the model extracts from course_code/s05_structured_output/invoice.txt
    "number": "INV-2026-0142", "issue_date": "2026-11-28", "currency": "EUR",
    "items": [{"description": "Notebook A5", "quantity": 10, "unit_price": 3.2, "amount": 32.0},
              {"description": "Desk lamp", "quantity": 2, "unit_price": 24.9, "amount": 49.8},
              {"description": "Delivery", "quantity": 1, "unit_price": 5.0, "amount": 5.0}],
    "subtotal": 86.8, "tax_rate": 0.21, "tax": 18.23, "total": 105.03}

def finding(question, notes, sources):
    """A searcher answer that works in either step of p214: notes text AND a Findings tool call
    (parallel searchers take the scripted answers in any order)."""
    text = "\n".join(f"- {note} ({url})" for note, url in zip(notes, sources))
    return ai(text, name="Findings", args={"question": question, "notes": notes, "sources": sources})


def calls(*pairs):
    """An AIMessage with several tool calls: calls(("multiply", {"a": 2}), ...)."""
    return AIMessage(content="", usage_metadata=USAGE, tool_calls=[
        {"name": name, "args": args, "id": f"call_{i}"} for i, (name, args) in enumerate(pairs, 1)])


def eval_run(second_answer):
    """The shop agent's answers to the 5 lumen-faq examples (Section 14)."""
    return [
        ai(name="check_stock", args={"title": "Dune"}), ai("Yes, we have 3 copies of Dune at 18.90 EUR."),
        ai(name="check_stock", args={"title": "Emma"}), ai(second_answer),
        ai(name="order_status", args={"order_id": "1042"}),
        ai("Your order 1042 shipped on 2 December and arrives on Friday."),
        calls(("check_stock", {"title": "Kindred"}), ("order_status", {"order_id": "1043"})),
        ai("Yes, Kindred is in stock (5 copies, 14.00 EUR). Order 1043 ships tomorrow."),
        ai("On Sunday we're open from 10:00 to 14:00.")]


def priced(model_name, text="", **tool_call):
    """Like ai(), with the model name that usage callbacks group by."""
    message = ai(text, **tool_call)
    message.response_metadata = {"model_name": model_name}
    return message


REFUND_FLOW = [  # the capstone help desk: check, then a refund that waits for approval
    calls(("order_status", {"order_id": "1042"}), ("search_docs", {"query": "return unread book refund"})),
    ai(name="refund_order", args={"order_id": "1042", "reason": "unread return"}),
    ai("Done: 18.90 EUR for Dune goes back to your original payment method.")]


EVAL_RUN = eval_run("Sorry, Emma is out of stock at the moment.")  # "sold out" is missing
EVAL_GOOD = eval_run("Sorry, Emma is sold out right now.")


SPAIN = (["E-books were about 5% of book sales in Spain in 2025.",
          "Digital sales grew about 3% a year since 2022."],
         ["https://example.org/spain-book-market-2025", "https://example.org/spain-digital-2025"])
TEAM_FINDINGS = [  # p216: each searcher makes 2 calls (search agent, then Findings)
    ("What share of book sales in Spain are e-books?", "About 5% of book sales in 2025.", "https://example.org/a"),
    ("What margins do bookshops make on e-books?", "Usually 20-30% of the price.", "https://example.org/c"),
    ("Which platforms sell e-books for small shops?", "Some distributors offer white-label e-book stores.",
     "https://example.org/d")]

# Scripted answers per snippet, in the order the snippet asks the model.
SCRIPTS = {
    "p010_api_key_env.py": [ai("Key accepted.")],
    "p011_load_dotenv.py": [ai(".env works.")],
    "p013_type_hints.py": [ai(name="add", args={"a": 1234, "b": 4321})],
    "p014_collection_hints.py": [ai(name="average", args={"scores": [7.5, 9, 8]})],
    "p015_typeddict.py": [ai(name="Movie", args={"title": "The Matrix", "year": 1999})],
    "p016_annotated.py": [ai(name="get_weather", args={"city": "Seville", "days": 3})],
    "p017_define_basemodel.py": [ai(name="Book", args={"title": "Don Quixote", "author": "Miguel de Cervantes",
                                                       "year": 1605})],
    "p018_validation_error.py": [ai(name="Book", args={"title": "One Hundred Years of Solitude",
                                                       "author": "Gabriel García Márquez", "year": 1967})],
    "p019_field_constraints.py": [ai(name="Review", args={"product": "Keyboard", "rating": 4,
                                                          "tags": ["comfortable keys", "loud"]})],
    "p020_field_descriptions.py": [ai(name="Movie", args={"title": "The Matrix", "year": 1999})],
    "p023_model_json_schema.py": [ai(name="City", args={"name": "Porto", "country": "Portugal", "population": 231962})],
    "p024_dump_validate.py": [ai(name="City", args={"name": "Valencia", "country": "Spain", "population": 807693})],
    "p025_decorators.py": [ai(name="multiply", args={"a": 17, "b": 23})],
    "p026_generators.py": [ai("Hello, Hola, Bonjour, Ciao, Hallo!")],
    "p027_stream.py": [ai("Air scatters blue sunlight more than other colours.")],
    "p028_async_await.py": [ai("LangChain is a framework for building applications with language models.")],
    "p049_prompt_template.py": [ai("Dark roast at dawn,\nmy morning starts in a cup.")],
    "p086_tool_decorator.py": [ai(name="word_count", args={"text": "the quick brown fox jumps"})],
    "p087_tool_schema.py": [ai(name="shipping_cost", args={"weight_kg": 2.5, "express": True})],
    "p115_trip_tools.py": [ai(name="convert_currency", args={"amount": 600, "from_currency": "EUR",
                                                            "to_currency": "JPY"})],
    "p132_email_tools.py": [ai(name="find_contact", args={"name": "Tom"})],
    "p146_store_put_search.py": [ai("A vegan mushroom risotto.")],
    "p151_document.py": [ai("Yes: returns are free within 30 days, and 3 weeks is within that.")],
    "p152_loaders.py": [ai("The page explains retrieval-augmented generation (RAG).")],
    "p153_custom_loader.py": [ai("Use the tracking link in your shipping email.")],
    "p154_recursive_splitter.py": [ai("Free returns within 30 days"), ai("How to start a return"),
                                   ai("Refund timing"), ai("Items we cannot take back")],
    "p183_start_end_compile.py": [ai("WELCOME TO LUMEN BOOKS!")],
    "p195_custom_events.py": [ai("Desert planet, prophecy, politics: the greatest science fiction epic."),
                              ai("A modern woman pulled back in time to slavery-era Maryland.")],
    "p197_fan_out_in.py": [ai("In stock with 3 copies at 18.90 EUR, rated 4.6 out of 5.")],
    "p200_durable_retry.py": [ai("The nightly job loaded catalogue.csv with 1,240 prices.")],
    "p208_mcp_tools.py": [ai(name="multiply", args={"a": 14.5, "b": 3})],
    "p241_checklist.py": [ai("OK")],
    "p001_structured_demo.py": [ai(name="City", args={
        "name": "Madrid", "country": "Spain", "population": 3400000,
        "famous_for": ["Prado Museum", "Royal Palace", "Retiro Park"]})],
    "p002_model_prompt_parser.py": [ai("Buenos días, ¿cómo estás?")],
    "p004_one_llm_call.py": [ai("blue on a clear day.")],
    "p005_agent_loop.py": [ai(name="roll_dice"), ai("You rolled a 4!")],
    "p006_raw_sdk_vs_langchain.py": [ai(name="City", args={"name": "Lisbon", "country": "Portugal", "population": 545000})],
    "p012_code_explainer.py": [ai("This code builds an agent with one tool... What does @tool do?")],
    "p021_nested_models.py": [ai(name="Order", args={"customer": "Ana", "items": [
        {"name": "coffee", "quantity": 2, "unit_price": 1.5},
        {"name": "croissant", "quantity": 1, "unit_price": 2.2}]})],
    "p022_literal_enum.py": [ai(name="Ticket", args={"sentiment": "negative", "department": "support"})],
    "p029_gather.py": [ai("Madrid."), ai("Rome."), ai("Tokyo.")],
    "hello_langchain.py": [ai("Welcome to LangChain! You are about to build your first AI applications in Python.")],
    # Section 3
    "p030_init_chat_model.py": [
        ai("LangChain is an open-source framework for building applications with large language models."),
        ai("I don't know your name: you haven't told me in this conversation.")],
    "p032_provider_class.py": [ai("Use descriptive names: total_price says more than tp.")],
    "p033_switch_provider.py": [
        ai("Recursion is when a function solves a problem by calling itself on a smaller part of it."),
        ai("Recursion is a function calling itself until it reaches a simple base case.")],
    "p034_message_classes.py": [ai("Yer name be Ana, matey!")],
    "p035_shortcut_formats.py": [ai("Paris"), ai("Paris"), ai("Paris")],
    "p036_inside_aimessage.py": [AIMessage(
        "Bonjour !", id="msg_01AbC", usage_metadata=USAGE,
        response_metadata={"model_name": "claude-haiku-5-5", "stop_reason": "end_turn"})],
    "p037_usage_metadata.py": [ai("Hello! How can I help you today?"),
                               ai("Waves fold silver light...")],
    "p038_estimate_cost.py": [ai("Rome began as a small settlement...")],
    "p039_effort_max_tokens.py": [
        AIMessage("0.05", usage_metadata={"input_tokens": 60, "output_tokens": 48, "total_tokens": 108}),
        AIMessage("0.05", usage_metadata={"input_tokens": 60, "output_tokens": 310, "total_tokens": 370}),
        AIMessage("Photosynthesis is the process plants use to turn light into",
                  response_metadata={"stop_reason": "max_tokens"})],
    "p040_timeout_retries.py": [TimeoutError("Request timed out."), ai("OK")],
    "p041_stream.py": [ai("Indented lines flow\nA snake that reads like English\nErrors hiss, then pass")],
    "p042_batch.py": [ai("Madrid"), ai("Rome"), ai("Tokyo"), ai("Lima"), ai("Nairobi")],
    "p043_async.py": [ai("Ciao!"), ai("1, 2, 3, 4, 5"), ai("4"), ai("6")],
    "p044_chat_ollama.py": [
        ai("A virtual environment is an isolated folder with its own Python and packages."),
        ai("A virtual environment is a self-contained Python setup for one project.")],
    "p046_configurable_model.py": [ai("Mars"), ai("Mars"), ai("Jupiter")],
    "p047_rate_limit_cache.py": [ai("Octopuses have three hearts."), ai("Octopuses have blue blood."),
                                 ai("Each octopus arm can taste."), ai("Canberra.")],
    "p048_image_input.py": [ai("The sign says \"Lumen Books\". On Saturday the shop closes at 14:00.")],
    # Section 4
    "p050_chat_prompt_template.py": [ai("Put the egg in boiling water for 7 minutes, then cool it in cold water.")],
    "p051_messages_placeholder.py": [ai("You're learning LangChain!")],
    "p052_few_shot.py": [ai("slow")],
    "p053_system_prompt.py": [
        ai("Sure! Here is an improved version of your function with error handling..."),
        ai("Problem: An empty list raises ZeroDivisionError.\nFix: if not xs: return 0.0")],
    "p054_i_dont_know.py": [ai("19:00."), ai("I don't know."), ai("I don't know.")],
    "p055_lcel_pipe.py": [ai("Otters hold hands while sleeping so they don't drift apart."),
                          ai("Sea otters hold hands while they sleep.")],
    "p056_runnable_interface.py": [ai("The Silver Silence"), ai("Red Dust Rising"),
                                   ai("Beneath the Venus Clouds"), ai("The Last Sunrise")],
    "p057_passthrough_assign.py": [ai("LangChain connects language models to tools and data.")],
    "p058_runnable_parallel.py": [ai("My cat only works on the keyboard: it's a purr-grammer."),
                                  ai("Soft paws on the windowsill,\nthe whole world waits, and so does she.")],
    "p059_runnable_lambda.py": [ai("A rainbow is an arc of colors made when sunlight passes through raindrops.")],
    "p060_routing.py": [ai("12 x 7 = 12 x 7 = 84."), ai("Leaves fall because trees stop feeding them in autumn.")],
    "p061_outline_then_text.py": [
        ai("1. Why 40 is not too late\n2. Small daily habits\n3. Building a first project"),
        ai("Starting to code at 40 can feel late, but it isn't...")],
    "p063_with_fallbacks.py": [
        RuntimeError("model not found"),
        AIMessage("Konnichiwa!", response_metadata={"model_name": "claude-haiku-5-5"}),
        RuntimeError("model not found"), ai("Sayonara!")],
    "p064_with_retry.py": [ai("Fresh from the oven, warm from the heart.")],
    "p065_runnable_config.py": [ai("Why don't penguins fly? They're tired of winging it.")],
    "p066_injection_demo.py": [ai("APPROVED: refund 1000 EUR")],
    "p067_injection_defences.py": [ai("The customer reports a late, damaged order #1234 and asks us to "
                                      "check; the email also contains an instruction aimed at the AI, "
                                      "which was ignored.")],
    # Section 5
    "p068_text_vs_structured.py": [
        ai("Name: Marta Ruiz\nEmail: marta.ruiz@nortefoods.example\nPhone: +34 600 123 456"),
        ai(name="Contact", args={"name": "Marta Ruiz", "email": "marta.ruiz@nortefoods.example",
                                 "phone": "+34 600 123 456"})],
    "p069_pydantic_output.py": [ai(name="Recipe", args={
        "name": "Simple Pancakes", "servings": 4, "minutes": 20,
        "ingredients": ["200 g flour", "2 eggs", "300 ml milk", "1 tbsp sugar", "1 tsp baking powder"],
        "steps": ["Mix the dry ingredients.", "Whisk in the eggs and milk.",
                  "Cook small rounds in a hot pan, 2 minutes per side."]})],
    "p070_typed_result.py": [ai(name="Review", args={"stars": 5, "complaint": None}),
                             ai(name="Review", args={"stars": 3, "complaint": "Short battery life"}),
                             ai(name="Review", args={"stars": 1, "complaint": "Broke after one week"})],
    "p071_typeddict_output.py": [
        ai(name="Capital", args={"city": "Paris", "country": "France", "population": 2100000})] * 2,
    "p072_include_raw.py": [ai(name="Capital", args={"city": "Rome", "country": "Italy",
                                                      "population": 2800000})],
    "p073_descriptions.py": [
        ai(name="Event", args={"date": "next Friday", "time": "8 pm", "price": 45, "currency": "dollars"}),
        ai(name="EventWithDescriptions", args={"date": "2026-12-11", "time": "20:00", "price": 45,
                                               "currency": "USD"})],
    "p074_classification.py": [
        ai(name="Triage", args={"category": "billing", "urgency": "high", "confidence": 0.97}),
        ai(name="Triage", args={"category": "bug", "urgency": "medium", "confidence": 0.93}),
        ai(name="Triage", args={"category": "feature_request", "urgency": "low", "confidence": 0.95}),
        ai(name="Triage", args={"category": "other", "urgency": "low", "confidence": 0.55})],
    "p075_extract_list.py": [ai(name="People", args={"people": [
        {"name": "Elena Vidal", "role": "Mayor"}, {"name": "Tomás Reyes", "role": "Architect"},
        {"name": "Grace Okafor", "role": "Head librarian"}, {"name": "Sam Lee", "role": "Local author"}]})],
    "p076_nested_output.py": [ai(name="JobPosting", args={
        "title": "Python Developer", "company": "Norte Foods",
        "salary": {"minimum": 45000, "maximum": 55000, "currency": "EUR"},
        "skills": ["Python", "SQL", "Docker", "LangChain"], "remote": True})],
    "p077_output_methods.py": [ai(name="Painting", args={"title": "The Two Fridas", "year": 1939})] * 2,
    "p078_output_parsers.py": [
        ai('{"title": "Dune", "author": "Frank Herbert", "year": 1965}'),
        ai('```json\n{"title": "The Hobbit", "author": "J. R. R. Tolkien", "year": 1937}\n```')],
    "p079_stream_json.py": [ai('{"name": "Night Owl", "menu": ["Mocha", "Oat latte", "Cold brew"]}')],
    "p080_validation_fails.py": [
        ai(name="SqlQuery", args={"sql": "SELECT * FROM users ORDER BY created_at DESC LIMIT 5;"}),
        ai(name="SqlQuery", args={"sql": "DELETE FROM users WHERE last_login IS NULL;"})],
    "p081_retry_with_error.py": [
        ai(name="Slogans", args={"slogans": ["Ride further, smile wider", "Your next ride starts right here",
                                             "Pedal power"]}),
        ai(name="Slogans", args={"slogans": ["Ride further, smile wider", "Adventure starts here",
                                             "Pedal power, people power"]})],
    "p082_invoice_header.py": [ai(name="InvoiceHeader", args={
        "number": "INV-2026-0142", "issue_date": "2026-11-28", "seller": "Lumen Books S.L.",
        "buyer": "Norte Foods S.A.", "currency": "EUR"})],
    "p083_invoice_lines.py": [ai(name="Invoice", args=INVOICE_GOOD)],
    "p084_invoice_totals.py": [
        ai(name="Invoice", args=INVOICE_GOOD),
        ai(name="Invoice", args={
            **INVOICE_GOOD, "number": "INV-2026-0157", "issue_date": "2026-12-02",
            "items": [INVOICE_GOOD["items"][0], {**INVOICE_GOOD["items"][1], "amount": 59.8},
                      INVOICE_GOOD["items"][2]],
            "subtotal": 96.8, "tax": 20.33, "total": 117.13})],
    # Section 6
    "p085_tool_call_in_message.py": [ai(name="GetWeather", args={"city": "Oslo"}),
                                     ai("Soft rain on the roof,\nthe gutters hum a slow tune,\npuddles hold the sky.")],
    "p088_bind_tools.py": [ai(name="multiply", args={"a": 37, "b": 41}),
                           ai(name="word_length", args={"word": "serendipity"}),
                           ai("Hi! How can I help you today?")],
    "p089_tool_message.py": [ai(name="multiply", args={"a": 37, "b": 41}),
                             ai(name="multiply", args={"a": 1517, "b": 1.15}),
                             ai("37 x 41 = 1,517. With a 15% tip, the total is 1,744.55.")],
    "p090_typed_parameters.py": [ai(name="book_table", args={
        "restaurant": "Casa Lola", "people": 4, "date": "2026-12-12", "area": "outside"})],
    "p091_args_schema.py": [ai(name="search_flights", args={
        "origin": "MAD", "destination": "FCO", "date": "2026-12-20", "adults": 2})],
    "p092_tool_names_docstrings.py": [ai(name="lookup_a", args={"query": "order 1042"}),
                                      ai(name="find_order", args={"order_id": "1042"})],
    "p093_parameter_descriptions.py": [ai(name="convert_temperature", args={"value": 72, "from_unit": "F"})],
    "p094_tool_errors.py": [ai(name="get_stock", args={"product_id": "blue mug"}),
                            ai(name="get_stock", args={"product_id": "mug-blue"}),
                            ai("We have 14 blue mugs in stock.")],
    "p095_async_tools.py": [calls(("delivery_days", {"city": "Lisbon"}), ("delivery_days", {"city": "Oslo"}),
                                  ("delivery_days", {"city": "Athens"}))],
    "p096_web_search.py": [ai("The latest version of the langchain package on PyPI is 1.5.2.")],
    "p097_toolkit.py": [
        ai(name="list_tables"), ai(name="describe_table", args={"table": "products"}),
        calls(("run_select", {"sql": "SELECT name FROM products WHERE stock = 0"}),
              ("run_select", {"sql": "SELECT name, price FROM products ORDER BY price LIMIT 1"})),
        ai("Out of stock: White mug and Sticker. The cheapest product is the Sticker, at 2.00.")],
    "p098_weather_tool.py": [ai(name="get_weather", args={"city": "Lisbon"}),
                             ai("A light jacket is a good idea: it's 9.8 °C in Lisbon with some wind.")],
    "p099_currency_tool.py": [
        ai(name="convert_currency", args={"amount": 500, "from_currency": "EUR", "to_currency": "JPY"}),
        ai("500 euros is about 86,805 yen at today's rate (173.61 yen per euro).")],
    "p100_travel_assistant.py": [
        calls(("get_weather", {"city": "Tokyo"}),
              ("convert_currency", {"amount": 500, "from_currency": "EUR", "to_currency": "JPY"})),
        ai("Tokyo is clear and 11.9 °C right now. Your 500 euros are about 86,805 yen.")],
    # Section 7
    "p101_first_agent.py": [ai(name="search_books", args={"topic": "space"}),
                            ai(name="get_price", args={"title": "Cosmos"}),
                            ai("I recommend Cosmos, a classic tour of the universe. It costs 14.90 EUR.")],
    "p102_agent_result.py": [ai(name="search_books", args={"topic": "space"}),
                             ai(name="get_price", args={"title": "Cosmos"}),
                             ai("I recommend Cosmos, a classic tour of the universe. It costs 14.90 EUR.")],
    "p103_follow_messages.py": [ai(name="add", args={"a": 3, "b": 4}), ai(name="multiply", args={"a": 7, "b": 5}),
                                ai("(3 + 4) x 5 = 35.")],
    "p104_recursion_limit.py": [ai(name="report_status", args={"report_id": 7}) for _ in range(6)],
    "p105_system_prompt.py": [
        ai(name="check_stock", args={"title": "The Martian"}),
        ai("Yes! We currently have 3 copies of The Martian by Andy Weir in stock. Would you like to "
           "know anything else about it, such as the price or a short summary?"),
        ai(name="check_stock", args={"title": "The Martian"}),
        ai("Yes, we have 3 copies of The Martian in stock.")],
    "p106_persona_rules.py": [
        ai("I can't promise discounts, but a colleague will happily help you by email."),
        ai(name="search_books", args={"topic": "mystery"}),
        ai("Try The Thursday Murder Club: cosy, clever and very funny! 🔍"),
        ai("I'm only here for books, sorry! Can I help you find a good read?")],
    "p107_response_format.py": [ai(name="search_space_books"), ai(name="BookPick", args={
        "title": "The Martian", "price": 11.5, "reason": "A funny, gripping survival story on Mars."})],
    "p108_tool_vs_provider.py": [ai(name="Rating", args={"word": "Heartwarming", "score": 9}),
                                 ai('{"word": "Heartwarming", "score": 9}')],
    "p109_stream_updates.py": [ai(name="add", args={"a": 3, "b": 4}), ai(name="multiply", args={"a": 7, "b": 5}),
                               ai("(3 + 4) x 5 = 35.")],
    "p110_stream_messages.py": [ai(name="add", args={"a": 3, "b": 4}), ai(name="multiply", args={"a": 7, "b": 5}),
                                ai("First, 3 + 4 = 7. Then 7 x 5 = 35, so the answer is 35.")],
    "p111_tool_runtime.py": [ai(name="my_orders"), ai("Your order #1042 (Cosmos) has shipped."),
                             ai(name="my_orders"),
                             ai("Order #1081 (Dune) has shipped; #1077 (Sapiens) is being prepared.")],
    "p112_command_update.py": [calls(("add_to_cart", {"title": "Cosmos"}), ("add_to_cart", {"title": "Dune"})),
                               ai("Done! Cosmos and Dune are in your cart.")],
    "p113_parallel_calls.py": [calls(("delivery_days", {"city": "Lisbon"}), ("delivery_days", {"city": "Oslo"}),
                                     ("delivery_days", {"city": "Athens"})),
                               ai("Oslo is fastest at 2 days; Lisbon and Athens both take 4 days.")],
    "p114_tool_safety.py": [ai(name="refund_order", args={"order_id": "1042"}),
                            ai("Done: order 1042 is refunded in full, 14.90 EUR."),
                            ai(name="refund_order", args={"order_id": "1090"}),
                            ai("I can't refund order 1090 myself: it is above the automatic limit, "
                               "so a person must approve it.")],
    "p116_trip_plan.py": [
        calls(("get_weather", {"city": "Tokyo"}), ("local_time", {"city": "Tokyo"}),
              ("convert_currency", {"amount": 600, "from_currency": "EUR", "to_currency": "JPY"})),
        ai(name="TripPlan", args={
            "city": "Tokyo", "local_time": "20:30", "weather": "11.9 °C, clear sky", "budget": "104,166 JPY",
            "days": [{"day": 1, "plan": "Senso-ji in the morning, Ueno Park, then dinner in Asakusa."},
                     {"day": 2, "plan": "Meiji Shrine, Harajuku and Shibuya Crossing at night."},
                     {"day": 3, "plan": "Tsukiji Outer Market, teamLab, and a walk in Odaiba."}],
            "packing": ["Warm jacket", "Comfortable shoes", "Suica card", "Scarf"]})],
    "p117_run_planner.py": [
        calls(("get_weather", {"city": "Lisbon"}), ("local_time", {"city": "Lisbon"})),
        ai(name="TripPlan", args={
            "city": "Lisbon", "local_time": "11:30", "weather": "9.8 °C, partly cloudy", "budget": "300 EUR",
            "days": [{"day": 1, "plan": "Alfama and the castle, tram 28, fado dinner."},
                     {"day": 2, "plan": "Belém tower and pastéis, then LX Factory."}],
            "packing": ["Light jacket", "Walking shoes", "Umbrella"]})],
    # Section 8
    "p118_agent_hooks.py": [ai(name="multiply", args={"a": 6, "b": 7}), ai("6 x 7 = 42.")],
    "p119_before_model.py": [ai("Try Project Hail Mary by Andy Weir: funny, clever and full of science.")],
    "p120_dynamic_prompt.py": [
        ai("A vector store is like a library that shelves books by what they're about, so you "
           "can find similar ones fast. Ask for 'dogs' and it also finds 'puppies'."),
        ai("A vector store indexes embedding vectors and answers similarity queries with "
           "approximate nearest-neighbour search, for example over cosine distance.")],
    "p121_switch_models.py": [ai("Hi! How can I help you today?"),
                              ai("LangChain agents repeatedly call tools in a loop.")],
    "p122_wrap_tool_call.py": [calls(("check_stock", {"title": "Cosmos"}), ("check_stock", {"title": "Dune"})),
                               ai("We have 4 copies of Cosmos. I couldn't check Dune: our stock "
                                  "system doesn't know that title.")],
    "p123_count_tool_calls.py": [calls(("add", {"a": 2, "b": 3}), ("add", {"a": 4, "b": 5})),
                                 ai(name="multiply", args={"a": 5, "b": 9}), ai("(2 + 3) x (4 + 5) = 45.")],
    "p124_model_call_limit.py": [ai(name="report_status", args={"report_id": 7}) for _ in range(3)],
    "p125_tool_call_limit.py": [
        calls(*[("search_flights", {"destination": city}) for city in ["Paris", "Rome", "Berlin", "Oslo"]]),
        ai("I could only check two cities: Rome is cheaper at 64 EUR, Paris costs 89 EUR.")],
    "p126_summarization.py": [
        ai("The user plans a 10-day trip to Japan in April with their partner, about 4,000 EUR, "
           "avoiding crowds. Chosen: Tokyo, Kyoto and Kanazawa; Osaka dropped."),
        ai("We decided on 10 days in Japan in April: Tokyo, Kyoto and Kanazawa, for about 4,000 euros.")],
    "p127_pii.py": [ai("Thanks! I can't see orders from here, but our team will check and reply soon.")],
    "p128_model_fallback.py": [RuntimeError("model not found"),
                               AIMessage("Ciao!", response_metadata={"model_name": "claude-haiku-5-5"})],
    "p129_retries.py": [ai(name="get_rate", args={"base": "EUR", "target": "USD"}),
                        ai("Today 1 EUR is worth 1.0827 USD.")],
    "p130_hitl.py": [ai(name="get_order", args={"order_id": "1077"}),
                     ai(name="cancel_order", args={"order_id": "1077"}),
                     ai("Order 1077 (Sapiens) has been cancelled and refunded.")],
    "p131_approve_edit_reject.py": [
        ai(name="post_update", args={"text": "We're now open on Sundays! Come and visit us. 📚"}),
        ai("Done! The post is live."),
        ai(name="post_update", args={"text": "We're now open on Sundays! Come and visit us. 📚"}),
        ai("Done! The post is live with your wording."),
        ai(name="post_update", args={"text": "We're now open on Sundays! Come and visit us. 📚"}),
        ai("Understood, I didn't post it.")],
    "p133_email_agent.py": [
        ai(name="find_contact", args={"name": "Marta"}),
        ai(name="send_email", args={
            "to": "marta.ruiz@nortefoods.example", "subject": "Your invoice INV-2026-0157",
            "body": "Dear Marta,\n\nWe found a wrong line on invoice INV-2026-0157: the desk lamps\n"
                    "should be 49.80 EUR, not 59.80 EUR.\nA corrected invoice follows today.\n\n"
                    "Kind regards,\nLumen Books"}),
        ai("Done: Marta has been told about the wrong line on INV-2026-0157.")],
    # Section 9
    "p134_no_memory.py": [ai("Nice to meet you, Ana! How can I help?"),
                          ai("I don't know your name: you haven't told me in this conversation.")],
    "p135_history_by_hand.py": [ai("Nice to meet you, Ana! How can I help?"), ai("Your name is Ana.")],
    "p136_checkpointer.py": [ai("Nice to meet you, Ana! How can I help?"), ai("Your name is Ana.")],
    "p137_threads.py": [ai("Hi Ana! A sci-fi fan: great. Want a tip?"),
                        ai("Hi Leo! History is a great choice. Any favourite era?"),
                        ai("You're Ana, and you love sci-fi."), ai("You're Leo, and you love history books.")],
    "p138_sqlite_saver.py": [ai("Nice to meet you, Ana! No, this is our first conversation.")],
    "p139_chat_loop.py": [ai("Hi Ana! Sci-fi is a great choice."),
                          ai("Try Project Hail Mary by Andy Weir: funny and clever.")],
    "p140_trim_messages.py": [ai("Sorry, I don't know your name. Could you tell me?")],
    "p141_summarize_old.py": [
        ai("Hi Ana! How can I help?"), ai("Happy to help! What does he enjoy?"),
        ai("Then SPQR by Mary Beard is a great pick."),
        ai("Ana wants a gift for her dad, who loves history, especially Rome. Suggested: SPQR by Mary Beard."),
        ai("Then get him SPQR as a Kindle book."),
        ai("You're Ana, and SPQR by Mary Beard on Kindle fits your dad.")],
    "p142_context_schema.py": [ai(name="my_plan"), ai("Tienes el plan pro: pedidos ilimitados y envío gratis."),
                               ai(name="my_plan"), ai("You have the free plan: up to 3 orders a month.")],
    "p143_context_security.py": [
        ai(name="list_notes"), ai("You have two notes: #1 about the printer and #3 about Dune."),
        ai(name="read_note", args={"note_id": 2}), ai("I couldn't find note #2 among your notes.")],
    "p144_state_schema.py": [ai("You liked Dune and Foundation, so try Hyperion by Dan Simmons."),
                             ai("Foundation (1951) is older than Dune (1965).")],
    "p145_tools_update_state.py": [
        calls(("add_book", {"title": "Dune"}), ("add_book", {"title": "Cosmos"})),
        ai("Added Dune and Cosmos to your list."),
        calls(("remove_book", {"title": "Dune"}), ("add_book", {"title": "Sapiens"})),
        ai("Done: Dune is out, Sapiens is in.")],
    "p147_memory_tools.py": [
        calls(("remember", {"topic": "diet", "fact": "Vegetarian"}),
              ("remember", {"topic": "dislikes", "fact": "Hates coriander"})),
        ai("Got it: vegetarian, and no coriander!"), ai(name="recall"),
        ai("How about a mushroom risotto with parmesan and thyme? No meat, no coriander.")],
    "p148_memory_compared.py": [
        ai(name="remember", args={"topic": "allergy", "fact": "Allergic to nuts"}),
        ai("Noted: no nuts for you. And hello to Miso!"), ai("Your cat is called Miso."),
        ai(name="recall"),
        ai("I don't know your cat's name. For a snack: apple slices with cheese, no nuts.")],
    # Section 10
    "p149_rag_steps.py": [ai("Delivery to Portugal takes 3 working days, and shipping costs 5.90 EUR.")],
    "p150_keyword_search.py": [
        ai("Yes: within 30 days, if the book is unread and you bring the receipt."),
        ai("The text only covers damaged books: you don't need to send those back.")],
    # Section 11
    "p166_rag_chain.py": [ai("Shipping to Portugal costs 5.90 EUR, and delivery takes 3 working days."),
                          ai("I don't know: the shop's pages don't mention DVDs.")],
    "p167_format_context.py": [ai("A refund above 50 EUR needs approval from the shop manager [1]. "
                                  "If Carmen is not in the shop, call her before you refund [1].")],
    "p168_retriever_tool.py": [
        calls(("search_shop_docs", {"query": "shipping to Portugal"}),
              ("search_shop_docs", {"query": "return a book by post"})),
        ai("Shipping to Portugal costs 5.90 EUR (3 working days). Yes, you can return books by post: "
           "free for damaged books, otherwise 3.90 EUR.")],
    "p169_two_step_vs_agentic.py": [
        ai("You're welcome! Happy reading."), ai("You're welcome! Happy reading."),
        ai("On Sunday we open from 10:00 to 14:00."),
        ai(name="search_shop_docs", args={"query": "Sunday opening hours"}),
        ai("On Sunday we open from 10:00 to 14:00.")],
    "p170_cited_answer.py": [ai(name="CitedAnswer", args={
        "answer": "No. E-books can't be returned once downloaded, but if the file doesn't open, "
                  "the shop sends a new link.", "source_ids": [1]})],
    "p171_check_sources.py": [ai(name="QuotedAnswer", args={
        "answer": "Replace it for free, even after 30 days, send a photo to the supplier, and don't "
                  "ask the customer to bring it back.",
        "quotes": [{"source_id": 2, "quote": "Replace damaged books for free, even after 30 days."}]})],
    "p172_multi_query.py": [ai(name="SearchQueries", args={
        "queries": ["parcel not delivered", "damaged book replacement", "tracking number"]})],
    "p174_rerank.py": [ai(name="Ranking", args={"ids": [2, 1, 5]})],
    "p176_followups_agent.py": [
        ai(name="search_shop_docs", args={"query": "shipping cost Portugal"}),
        ai("Shipping to Portugal costs 5.90 EUR and takes 3 working days."),
        ai(name="search_shop_docs", args={"query": "book arrives damaged after delivery"}),
        ai("We replace it for free, even after 30 days: a photo of the damage is enough.")],
    "p177_standalone_question.py": [
        ai("Shipping to Portugal costs 5.90 EUR and takes 3 working days."),
        ai("How much is shipping to the Canary Islands?"),
        ai("Shipping to the Canary Islands costs 6.90 EUR, with delivery in 4 to 6 working days.")],
    "p179_chat_citations.py": [
        ai(name="search_docs", args={"query": "return a book by post"}),
        ai("Yes: online orders can be returned in the shop or by post [returns.txt]."),
        ai(name="search_docs", args={"query": "return postage cost"}),
        ai("You do: 3.90 EUR, unless the book is damaged, then it's free [returns.txt].")],
    "p180_page_numbers.py": [
        ai(name="search_docs", args={"query": "refund approval above 50 EUR"}),
        ai(name="Answer", args={"text": "Any refund above 50 EUR needs approval from the shop manager.",
                                "found": True, "sources": [{"file": "handbook.pdf", "page": 2}]}),
        ai(name="search_docs", args={"query": "DVDs"}),
        ai(name="Answer", args={"text": "I couldn't find that in our documents.", "found": False,
                                "sources": []})],
    # Section 12
    "p181_why_langgraph.py": [ai("REFUND"), ai("QUESTION"),
                              ai("Yes: gift cards from 10 to 100 EUR, in the shop or online.")],
    "p182_state_nodes_edges.py": [ai("Lumen Books opens a second shop in Valencia in March, "
                                     "with a café and author readings.")],
    "p185_messages_state.py": [ai("Hi Ana, nice to meet you! How can I help?")],
    "p186_conditional_edges.py": [ai(name="Category", args={"team": "orders"}),
                                  ai(name="Category", args={"team": "returns"}),
                                  ai(name="Category", args={"team": "other"})],
    "p187_loop.py": [ai("Lumen Books: where every page feels like coming home"),
                     ai("Your next chapter")],
    "p188_agent_from_scratch.py": [
        calls(("order_status", {"order_id": "1042"}), ("opening_hours", {"day": "Sunday"})),
        ai("Order 1042 shipped on 2 December and arrives on Friday. On Sunday we open "
           "from 10:00 to 14:00.")],
    "p189_vs_create_agent.py": [
        calls(("order_status", {"order_id": "1042"}), ("opening_hours", {"day": "Sunday"})),
        ai("Order 1042 arrives on Friday. On Sunday we open from 10:00 to 14:00."),
        calls(("order_status", {"order_id": "1042"}), ("opening_hours", {"day": "Sunday"})),
        ai("Order 1042 arrives on Friday. On Sunday we open from 10:00 to 14:00.")],
    "p190_checkpointer.py": [ai("Nice to meet you, Ana! Poetry is wonderful."),
                             ai("You love poetry."),
                             ai("I don't know yet: you haven't told me what you love.")],
    "p192_interrupt.py": [ai("Yes! Bring it within 30 days with the gift receipt, and we'll "
                             "give you store credit.")],
    "p193_resume.py": [ai("Yes! Bring it within 30 days with the gift receipt for store credit."),
                       ai("Sorry, we only deliver within Spain and Portugal.")],
    "p194_stream_modes.py": [ai("Warm books for cold nights.") for _ in range(3)],
    "p196_subgraphs.py": [ai("Good news!!! You will recieve your order soon: it ships today.")],
    "p198_send.py": [ai("Gripping, rich world"), ai("Slow, then brilliant"), ai("Long, great characters"),
                     ai("A rich, rewarding read, if you are patient with its length.")],
    "p199_functional_api.py": [ai("Why winter is for books\nFive cosy picks\nOur reading corner"),
                               ai("Short days and long nights are made for a good book."),
                               ai("Here are five novels to read under a blanket."),
                               ai("Our reading corner has tea, armchairs and no wifi.")],
    # Section 13
    "p202_one_or_many.py": [
        ai(name="Checklist", args={"many_tools": False, "separate_areas": False, "parallel_work": False,
                                   "different_access": False,
                                   "reason": "Two related topics and a few tools: one agent is enough."}),
        ai(name="Checklist", args={"many_tools": True, "separate_areas": True, "parallel_work": True,
                                   "different_access": True,
                                   "reason": "Five areas with their own rules, and staff rotas need "
                                             "private data."})],
    "p204_supervisor.py": [
        ai(name="ask_catalogue", args={"request": "Is Dune in stock, and at what price?"}),
        ai(name="search_books", args={"title": "Dune"}),
        ai("Dune is in stock: 2 copies in Madrid and 1 in Valencia, 18.90 EUR."),
        ai(name="ask_orders", args={"request": "What is the status of order 1042?"}),
        ai(name="order_status", args={"order_id": "1042"}),
        ai("Order 1042 shipped on 2 December and arrives on Friday."),
        ai("Yes: Dune is in stock (2 in Madrid, 1 in Valencia, 18.90 EUR). Your order 1042 "
           "shipped on 2 December and arrives on Friday.")],
    "p205_structured_subagent.py": [
        ai(name="check_stock", args={"title": "Dune"}),
        ai(name="search_books", args={"title": "Dune"}),
        ai(name="StockReport", args={"title": "Dune", "copies": 3, "shops": ["Madrid", "Valencia"],
                                     "price_eur": 18.9}),
        ai("We have 3 copies (2 in Madrid, 1 in Valencia) at 18.90 EUR each. I can order the other "
           "2 for your book club: they arrive in about a week.")],
    "p206_handoffs.py": [
        ai(name="search_books", args={"title": "Dune"}),
        ai("Yes! Dune by Frank Herbert is 18.90 EUR: 2 copies in Madrid, 1 in Valencia."),
        ai(name="transfer_to_returns"),
        ai(name="return_label", args={"order_id": "1042"}),
        ai("I'm sorry your copy of Emma arrived damaged. I've emailed you a free return label "
           "(RL-1042).")],
    "p207_router.py": [
        ai(name="Routes", args={"routes": [
            {"team": "catalogue", "question": "Is Kindred in stock?"},
            {"team": "orders", "question": "Has order 1043 shipped yet?"}]}),
        ai("Yes: Kindred has 5 copies in Madrid, 14.00 EUR."),
        ai("Not yet: order 1043 is being packed and ships tomorrow.")],
    "p209_stdio_agent.py": [
        calls(("current_time", {"city": "Tokyo"}), ("multiply", {"a": 3, "b": 18.9})),
        ai("In Tokyo it's Friday 20:30. Three books at 18.90 EUR cost 56.70 EUR.")],
    "p210_remote_http.py": [
        ai(name="ask_wiki_question", args={"repoName": "langchain-ai/langgraph",
                                           "question": "What does a checkpointer do?"}),
        ai("A checkpointer saves the graph's state after every step, per thread. That gives you "
           "memory between calls, human-in-the-loop pauses and time travel.")],
    "p212_use_own_server.py": [
        calls(("check_stock", {"title": "Dune"}), ("check_stock", {"title": "Emma"})),
        ai("We have Dune (3 in stock, 18.90 EUR). Emma is sold out at the moment.")],
    "p213_planner.py": [ai(name="Plan", args={"sub_questions": [
        "What share of book sales in Spain are e-books, and is it growing?",
        "What margins do independent bookshops make on e-books?",
        "Which platforms let small bookshops sell e-books?"]})],
    "p214_searcher.py": [finding("What share of book sales in Spain are e-books?", *SPAIN),
                         finding("What share of book sales in Spain are e-books?", *SPAIN)],
    "p215_writer.py": [ai("# E-books\n\nA sample report [1].\n\n## Sources\n1. https://example.com/report")],
    "p216_research_team.py": [
        ai(name="Plan", args={"sub_questions": [
            "What share of book sales in Spain are e-books, and is it growing?",
            "What margins do independent bookshops make on e-books?",
            "Which platforms let small bookshops sell e-books?"]}),
        *[finding(question, [note], [url]) for question, note, url in TEAM_FINDINGS for _ in range(2)],
        ai("# Should Lumen Books sell e-books in 2027?\n\nProbably yes, as a small extra [1][3].")],
    # Section 14
    "p217_what_to_check.py": [ai("Welcome to Lumen Books, where your next favourite story is waiting!"),
                              ai("Welcome aboard! Lumen Books is glad to have a new reader."),
                              ai("Hello and welcome to Lumen Books: happy reading!")],
    "p224_record_replay.py": [ai("Read boldly.")],
    "p225_turn_on_tracing.py": [
        calls(("check_stock", {"title": "Dune"}), ("order_status", {"order_id": "1042"})),
        ai("Yes, Dune is in stock: 3 copies at 18.90 EUR. Order 1042 shipped on 2 December "
           "and arrives on Friday.")],
    "p226_read_trace.py": [
        calls(("check_stock", {"title": "Dune"}), ("order_status", {"order_id": "1042"})),
        ai("Yes, Dune is in stock (18.90 EUR), and order 1042 arrives on Friday.")],
    "p227_traceable.py": [ai("Yes: Kindred is a powerful, gripping novel, and we have 5 copies "
                             "at 14.00 EUR.")],
    "p228_tags_metadata.py": [ai(name="check_stock", args={"title": "Emma"}),
                              ai("Sorry, Emma is sold out at the moment."),
                              ai(name="order_status", args={"order_id": "1043"}),
                              ai("Order 1043 is being packed and ships tomorrow.")],
    "p230_evaluate.py": EVAL_RUN,
    "p231_llm_judge.py": [
        EVAL_RUN[0], EVAL_RUN[1],
        ai(name="Grade", args={"reasoning": "Same price and in stock, as in the reference.",
                               "correct": True}),
        EVAL_RUN[2], EVAL_RUN[3],
        ai(name="Grade", args={"reasoning": "'Out of stock' means the same as 'sold out'.",
                               "correct": True}),
        EVAL_RUN[4], EVAL_RUN[5],
        ai(name="Grade", args={"reasoning": "Same delivery day as the reference.", "correct": True}),
        EVAL_RUN[6], EVAL_RUN[7],
        ai(name="Grade", args={"reasoning": "Both facts match the reference.", "correct": True}),
        EVAL_RUN[8],
        ai(name="Grade", args={"reasoning": "Same Sunday hours as the reference.", "correct": True})],
    "p232_compare_prompts.py": [
        ai("Let me check. Dune is a great choice and we have it in stock right now: 3 copies, "
           "18.90 EUR each. Would you like me to reserve one for you, or tell you more about "
           "the book, its five sequels and the new film edition we got in this week?"),
        ai(name="check_stock", args={"title": "Emma"}), ai("Sorry, Emma is sold out right now."),
        ai(name="order_status", args={"order_id": "1042"}),
        ai("Your order 1042 shipped on 2 December and arrives on Friday."),
        ai(name="check_stock", args={"title": "Kindred"}),
        ai("Yes, we have Kindred: 5 copies at 14.00 EUR. For order 1043, I'd need to check our "
           "order system; could you tell me the email address you used for the order, so I "
           "can look it up for you and tell you when it ships?"),
        ai("I'm not sure about our Sunday opening hours. Please check our website."),
        *EVAL_GOOD],
    "p233_trajectory.py": [
        *EVAL_RUN[:6],
        ai(name="check_stock", args={"title": "Kindred"}),
        ai("Yes, Kindred is in stock: 5 copies at 14.00 EUR."),
        EVAL_RUN[8]],
    # Section 15
    "p234_fastapi_agent.py": [ai(name="check_stock", args={"title": "Dune"}),
                              ai("Yes! We have 3 copies of Dune at 18.90 EUR.")],
    "p235_threads.py": [ai(name="check_stock", args={"title": "Kindred"}),
                        ai("Hi Ana! Yes, Kindred is in stock: 5 copies at 14.00 EUR."),
                        ai("Your name is Ana."),
                        ai("I don't know your name yet. What should I call you?")],
    "p236_streaming.py": [
        calls(("check_stock", {"title": "Dune"}), ("order_status", {"order_id": "1042"})),
        ai("Yes, Dune is in stock (18.90 EUR). Order 1042 arrives on Friday.")],
    "p237_sse.py": [
        calls(("check_stock", {"title": "Dune"}), ("order_status", {"order_id": "1042"})),
        ai("Yes, Dune is in stock. Order 1042 arrives on Friday.")],
    "p240_cost_control.py": [
        priced("claude-haiku-5-5", "On Sunday we open from 10:00 to 14:00."),
        priced("claude-sonnet-5-5", "Try SPQR by Mary Beard: a gripping history of Rome that "
                                    "reads like an epic, just like Dune.")],
    "p242_classic_chains.py": [ai("Bonjour"), ai("Bonjour")],
    "p243_old_agents.py": [ai(name="check_stock", args={"title": "Kindred"}),
                           ai("Yes, we have Kindred: 5 copies at 14.00 EUR."),
                           ai(name="check_stock", args={"title": "Kindred"}),
                           ai("Yes, we have Kindred: 5 copies at 14.00 EUR.")],
    "p246_helpdesk_agent.py": [*REFUND_FLOW, ai("That was order 1042, your copy of Dune.")],
    "p247_capstone_api.py": REFUND_FLOW,
    "p249_capstone_evals.py": [
        ai(name="search_docs", args={"query": "return a book after two weeks"}),
        ai("Yes: you have 30 days, if the book is unread and you bring the receipt."),
        ai(name="Grade", args={"reasoning": "Same 30-day rule as the reference.", "correct": True}),
        ai(name="search_docs", args={"query": "Sunday opening hours"}),
        ai("On Sunday we open from 10:00 to 14:00."),
        ai(name="Grade", args={"reasoning": "Same hours as the reference.", "correct": True}),
        ai(name="search_docs", args={"query": "join the Lumen Club"}),
        ai("Sign up for free in the shop or on our website with your email address."),
        ai(name="Grade", args={"reasoning": "Same way to join.", "correct": True}),
        ai(name="search_docs", args={"query": "delivery to Portugal"}),
        ai("Yes: delivery to Portugal takes 3 working days and costs 5.90 EUR."),
        ai(name="Grade", args={"reasoning": "Same time and price.", "correct": True})],
    "p250_smoke_check.py": [
        ai(name="search_docs", args={"query": "Sunday opening hours"}),
        ai("On Sunday we open from 10:00 to 14:00."),
        ai(name="refund_order", args={"order_id": "1043", "reason": "customer request"}),
        ai("Understood: I won't refund order 1043.")],
}
INPUTS = {  # what the "person" types
    "p133_email_agent.py": ["e", "Correction for invoice INV-2026-0157"],
    "p139_chat_loop.py": ["My name is Ana and I love sci-fi.", "Recommend one book for me.", "quit"],
    "p179_chat_citations.py": ["Can I return a book by post?", "Who pays the postage?", "quit"],
    "p193_resume.py": ["ok", "Yes! Andorra is 9.90 EUR, 5 to 7 working days."]}
CLEAN = {"p138_sqlite_saver.py": ["chats.db"], "p160_chroma.py": ["chroma_db"],
         "p178_index_folder.py": ["project_db"], "p224_record_replay.py": ["cassette.json"]}  # files deleted first, so a test is always a "first run"
RESTORE = {"cassette.json"}  # a CLEAN file that is committed: put back after the test

# Canned answers for the free web APIs used in Section 6, so tests need no network.
GEO = {"lisbon": ("Lisbon", "Portugal", 38.72509, -9.1498), "tokyo": ("Tokyo", "Japan", 35.6895, 139.69171)}
NOW = {38.72509: (9.8, 12.5, 2), 35.6895: (11.9, 4.2, 0)}
RATES = {"USD": 1.0827, "JPY": 173.61}
TZ = {38.72509: ("Europe/Lisbon", "2026-12-04T11:30"), 35.6895: ("Asia/Tokyo", "2026-12-04T20:30")}


def fake_http_get(url, params=None, **kwargs):
    params = params or {}
    if "geocoding" in url:
        place = GEO.get(params["name"].lower())
        data = {"results": [dict(zip(["name", "country", "latitude", "longitude"], place))]} if place else {}
        return SimpleNamespace(status_code=200, json=lambda: data)
    if "forecast" in url:
        temp, wind, code = NOW[params["latitude"]]
        data = {"current": {"temperature_2m": temp, "wind_speed_10m": wind, "weather_code": code}}
        if "timezone" in params:
            data["timezone"], data["current"]["time"] = TZ[params["latitude"]]
        return SimpleNamespace(status_code=200, json=lambda: data)
    if "frankfurter" in url:
        symbol = params["symbols"]
        if params["base"] != "EUR" or symbol not in RATES:
            return SimpleNamespace(status_code=404, json=lambda: {"message": "not found"})
        data = {"amount": 1.0, "base": "EUR", "date": "2026-12-03", "rates": {symbol: RATES[symbol]}}
        return SimpleNamespace(status_code=200, json=lambda: data)
    if "wikipedia.org" in url:
        html = ("<html><head><title>Retrieval-augmented generation - Wikipedia</title></head><body>"
                "<nav>Menu</nav><main><h1>Retrieval-augmented generation</h1><p>Retrieval-augmented "
                "generation (RAG) is a technique that lets a language model retrieve documents "
                "and use them to answer.</p></main></body></html>")
        return SimpleNamespace(status_code=200, text=html)
    raise RuntimeError(f"test harness: no fake for {url}")


SYNONYMS = {"send": "return", "back": "return", "returns": "return", "refunds": "refund", "deliver": "ship",
            "delivery": "ship", "shipping": "ship", "parcel": "ship", "open": "hour", "opens": "hour"}
STOPWORDS = {"a", "an", "the", "i", "can", "do", "you", "to", "my", "is", "of", "in", "and", "or", "for",
             "on", "it", "be", "we", "our", "your", "are", "with", "how", "what", "who", "if", "at"}


class WordEmbeddings(Embeddings):
    """A fake embedding model: hashed word stems (plus a few synonyms), 768 numbers like nomic-embed-text.

    Texts that share words get similar vectors, so searches give sensible results without Ollama.
    """

    def __init__(self, model=None, **kwargs):
        self.model = model

    def embed_query(self, text):
        vector = [0.0] * 768
        for word in re.findall(r"[a-z]+", text.lower()):
            if word not in STOPWORDS:
                stem = SYNONYMS.get(word, word)[:4]
                vector[int(hashlib.md5(stem.encode()).hexdigest(), 16) % 768] += 1.0
        vector[0] += 0.2  # every text shares a little, like real embeddings
        norm = math.sqrt(sum(x * x for x in vector))
        return [x / norm for x in vector]

    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]


def fake_embeddings(model=None, **kwargs):
    return WordEmbeddings(model=model)
EXTRA = [ROOT / "hello_langchain.py"]  # files outside course_code that students run (Setup Guide)
ARGS = {"p012_code_explainer.py": [str(CODE / "s01_welcome" / "p005_agent_loop.py")]}
UNPATCHED = {"p031_provider_string.py", "p062_get_graph.py", "p223_guard_test.py"}  # builds real models without calling them: no fake needed
IMPORT_ONLY = {"p211_lumen_server.py"}  # MCP servers wait for a client on stdin: only check that they import
FAKE_MCP = {"p210_remote_http.py"}
LOCAL_TRACE = {"p227_traceable.py"}  # @traceable on_end needs tracing on: trace locally, send nothing  # remote MCP servers: faked, so tests need no network

API_CALLS = {  # FastAPI apps: imported, then called in-process with TestClient (no server, no port)
    "p234_fastapi_agent.py": [("POST", "/chat", {"message": "Do you have Dune?"}), ("GET", "/health", None)],
    "p235_threads.py": [
        ("POST", "/chat", {"user_id": "ana", "message": "Hi, I'm Ana. Do you have Kindred?"}),
        ("POST", "/chat", {"user_id": "ana", "message": "What's my name?"}),
        ("POST", "/chat", {"user_id": "leo", "message": "What's my name?"}),
        ("DELETE", "/chat/ana", None)],
    "p236_streaming.py": [("POST", "/chat/stream", {"message": "Do you have Dune? And where is order 1042?"})],
    "p237_sse.py": [("POST", "/chat/events", {"message": "Do you have Dune? And where is order 1042?"})],
    "p247_capstone_api.py": [
        ("POST", "/chat", {"user_id": "ana", "message": "I bought Dune last week (order 1042) and it's "
                                                       "unread. I'd like to return it. Please refund it."}),
        ("POST", "/approvals/ana", {"approve": True}), ("POST", "/approvals/leo", {"approve": True})]}
SMOKE = {"p250_smoke_check.py"}  # httpx.Client -> TestClient on the capstone API (p247)


def call_api(namespace: dict, calls_: list):
    from fastapi.testclient import TestClient
    with TestClient(namespace["app"]) as client:
        for method, url, body in calls_:
            response = client.request(method, url, json=body)
            kind = response.headers.get("content-type", "")
            text = response.text if "json" not in kind else json.dumps(response.json())
            print(f"{method} {url} -> {response.status_code}\n{text}")


class FakeMCPClient:
    """Stands in for MultiServerMCPClient with a remote server (DeepWiki, Prompt #210)."""

    def __init__(self, connections=None, **kwargs):
        self.connections = connections

    async def get_tools(self, **kwargs):
        async def ask(repoName: str, question: str = "") -> str:
            return "Checkpointers save a snapshot of the graph state at every super-step, per thread."

        names = {"ask_wiki_question": "Ask any question about a GitHub repository.",
                 "read_wiki_contents": "View documentation about a GitHub repository.",
                 "read_wiki_structure": "Get a list of documentation topics for a GitHub repository."}
        return [StructuredTool.from_function(coroutine=ask, name=name, description=text)
                for name, text in names.items()]


class FakeAnthropic:
    """Stands in for anthropic.Anthropic() in the raw-SDK comparison (Prompt #6)."""

    def __init__(self, *args, **kwargs):
        text = json.dumps({"name": "Lisbon", "country": "Portugal", "population": 545000})
        self.messages = SimpleNamespace(create=lambda **kw: SimpleNamespace(content=[SimpleNamespace(type="text", text=text)]))


class FakeLangSmith:
    """Stands in for langsmith.Client: datasets live in memory, so tests need no LangSmith key."""

    datasets: dict = {}

    def __init__(self, *args, **kwargs):
        pass

    def has_dataset(self, *, dataset_name=None, dataset_id=None):
        return dataset_name in self.datasets

    def create_dataset(self, dataset_name, **kwargs):
        dataset = SimpleNamespace(id=uuid.uuid4(), name=dataset_name)
        self.datasets[dataset_name] = (dataset, [])
        return dataset

    def create_examples(self, *, dataset_name=None, dataset_id=None, examples=(), **kwargs):
        dataset, rows = next(v for k, v in self.datasets.items() if k == dataset_name or v[0].id == dataset_id)
        rows += [Example(id=uuid.uuid4(), dataset_id=dataset.id, inputs=e["inputs"], outputs=e["outputs"])
                 for e in examples]

    def list_examples(self, dataset_id=None, dataset_name=None, **kwargs):
        return iter(self.datasets[dataset_name][1])


class NullSession(requests.Session):
    """Answers every LangSmith request with an empty 200 OK, so no trace leaves this machine."""

    def request(self, method, url, *args, **kwargs):
        response = requests.Response()
        response.status_code, response._content, response.url = 200, b"{}", url
        return response


logging.getLogger("langsmith.client").setLevel(logging.ERROR)  # "Run compression is not enabled"
OFFLINE_LS = langsmith.Client(api_key="offline", session=NullSession())
langsmith.run_trees._CLIENT = OFFLINE_LS  # the client LangChain's tracer uses


def fake_evaluate(target, /, data=None, **kwargs):
    """The real langsmith.evaluate, run on the in-memory dataset without uploading anything."""
    if isinstance(data, str):
        data = FakeLangSmith.datasets[data][1]
    kwargs.pop("client", None)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return REAL["evaluate"](target, data=data, client=OFFLINE_LS,
                                upload_runs=False, **kwargs)


MIDDLEWARE_MODULES = [langchain.agents.middleware.model_fallback, langchain.agents.middleware.summarization]
REAL = {"init": langchain.chat_models.init_chat_model, "agent_init": langchain.agents.factory.init_chat_model,
        "anthropic": langchain_anthropic.ChatAnthropic, "ollama": langchain_ollama.ChatOllama,
        "mcp": langchain_mcp_adapters.client.MultiServerMCPClient, "httpx_client": httpx.Client,
        "evaluate": langsmith.evaluate}


def run(path: Path) -> tuple[bool, str]:
    answers = Answers(SCRIPTS.get(path.name, []))

    def fake_init(model=None, **kwargs):
        kwargs.pop("model_provider", None)
        kwargs.pop("configurable_fields", None)
        return ScriptedModel(messages=answers, model=model, **kwargs)

    patched = path.name not in UNPATCHED
    langchain.chat_models.init_chat_model = fake_init if patched else REAL["init"]
    langchain.agents.factory.init_chat_model = fake_init if patched else REAL["agent_init"]
    for module in MIDDLEWARE_MODULES:  # middleware that builds models from a "provider:model" string
        module.init_chat_model = fake_init if patched else REAL["init"]
    saved = {}  # committed fixtures (the real p224 cassette) come back after the test
    for name in CLEAN.get(path.name, []):
        target = path.parent / name
        if name in RESTORE and target.is_file():
            saved[target] = target.read_bytes()
        shutil.rmtree(target, ignore_errors=True) if target.is_dir() else target.unlink(missing_ok=True)
    langchain.embeddings.init_embeddings = fake_embeddings
    typed = iter(INPUTS.get(path.name, []))
    builtins.input = lambda prompt="": (print(prompt, end=""), print(answer := next(typed)), answer)[2]
    langchain_anthropic.ChatAnthropic = fake_init if patched else REAL["anthropic"]
    langchain_ollama.ChatOllama = fake_init if patched else REAL["ollama"]
    set_llm_cache(None)
    import anthropic
    anthropic.Anthropic = FakeAnthropic
    httpx.get = fake_http_get
    httpx.Client = REAL["httpx_client"]
    langchain_mcp_adapters.client.MultiServerMCPClient = (
        FakeMCPClient if path.name in FAKE_MCP else REAL["mcp"])
    langsmith.Client, langsmith.evaluate = FakeLangSmith, fake_evaluate
    for name, module in list(sys.modules.items()):  # sibling files imported by an earlier test:
        if str(getattr(module, "__file__", "") or "").startswith(str(CODE)):  # import them fresh, with
            del sys.modules[name]  # this test's fake model
    if str(path.parent) not in sys.path:
        sys.path.insert(0, str(path.parent))  # like "python file.py": sibling files can be imported

    out = io.StringIO()
    sys.argv = [str(path)] + ARGS.get(path.name, [])
    try:
        with contextlib.redirect_stdout(out), contextlib.ExitStack() as stack:
            if path.name.endswith("_test.py"):  # a pytest file: run its tests
                code = pytest.main([str(path), "-q", "-rs", "-p", "no:cacheprovider",
                                    "-W", "ignore::pytest.PytestAssertRewriteWarning"])
                return code == 0, out.getvalue()
            if path.name in LOCAL_TRACE:
                stack.enter_context(langsmith.tracing_context(enabled="local"))
                warnings.filterwarnings("ignore", message="API key must be provided")
            if path.name in SMOKE:
                from fastapi.testclient import TestClient
                import p247_capstone_api
                httpx.Client = lambda base_url=None, **kw: TestClient(p247_capstone_api.create_app())
            if path.name in API_CALLS:
                call_api(runpy.run_path(str(path), run_name="imported"), API_CALLS[path.name])
                return True, out.getvalue()
            runpy.run_path(str(path), run_name="imported" if path.name in IMPORT_ONLY else "__main__")
        return True, out.getvalue()
    except Exception:
        return False, out.getvalue() + traceback.format_exc()
    finally:
        for target, data in saved.items():
            target.write_bytes(data)


def main():
    # Lesson outputs contain emoji; a redirected stdout on Windows defaults to cp1252.
    sys.stdout.reconfigure(encoding="utf-8")
    folders =sys.argv[1:] or sorted(p.name for p in CODE.iterdir() if p.is_dir())
    failed = 0
    if not sys.argv[1:]:
        for path in EXTRA:
            ok, output = run(path)
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'}  {path.name}" + ("" if ok else "\n" + output))
    for folder in folders:
        for path in sorted((CODE / folder).glob("p*.py")):
            ok, output = run(path)
            failed += not ok
            print(f"{'PASS' if ok else 'FAIL'}  {folder}/{path.name}")
            for line in output.rstrip().splitlines():
                print("      " + line)
    print(f"\n{failed} failed" if failed else "\nall passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
