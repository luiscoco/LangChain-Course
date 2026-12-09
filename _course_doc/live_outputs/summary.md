| File | Result | Seconds | Tokens | Cost | First line / reason |
|---|---|---|---|---|---|
| root/hello_langchain.py | PASS | 2.3 | 65 | $0.0000 | Welcome to LangChain, new student! I'm excited to help you start building with t |
| s01_welcome/p001_structured_demo.py | PASS | 1.1 | 709 | $0.0001 | name='Madrid' country='Spain' population=3300000 famous_for=['Royal Palace of Ma |
| s01_welcome/p002_model_prompt_parser.py | PASS | 0.9 | 53 | $0.0000 | Buenos días, ¿cómo estás? |
| s01_welcome/p003_ecosystem.py | PASS | 0.1 | 0 | $0.0000 | langchain-core       1.9.0    -> the building blocks: messages, prompts, runnabl |
| s01_welcome/p004_one_llm_call.py | PASS | 1.2 | 60 | $0.0000 | Answer: The sky is blue on a clear day, though it can appear gray, orange, or pi |
| s01_welcome/p005_agent_loop.py | PASS | 2.0 | 795 | $0.0001 | Answer: I rolled a **5**. |
| s01_welcome/p006_raw_sdk_vs_langchain.py | PASS | 2.1 | 595 | $0.0001 | Raw SDK:   name='Lisbon' country='Portugal' population=545923 |
| s01_welcome/p007_python_version.py | PASS | 0.2 | 0 | $0.0000 | Python 3.13.17 |
| s01_welcome/p008_venv_check.py | PASS | 0.2 | 0 | $0.0000 | Python used: C:\LCE learning\LangChain\.venv\Scripts\python.exe |
| s01_welcome/p009_installed_packages.py | PASS | 0.3 | 0 | $0.0000 | langchain            1.5.2 |
| s01_welcome/p010_api_key_env.py | PASS | 1.0 | 30 | $0.0000 | ANTHROPIC_API_KEY is set: sk-ant-...WXYZ |
| s01_welcome/p011_load_dotenv.py | PASS | 0.6 | 26 | $0.0000 | Key loaded: True |
| s01_welcome/p012_code_explainer.py | PASS | 7.1 | 1886 | $0.0008 | This program lets an AI model use a dice-rolling tool. Let's go one block at a t |
| s02_python/p013_type_hints.py | PASS | 1.0 | 459 | $0.0001 | 5 |
| s02_python/p014_collection_hints.py | PASS | 1.7 | 451 | $0.0001 | 8.166666666666666 |
| s02_python/p015_typeddict.py | PASS | 1.8 | 565 | $0.0001 | The Matrix 1999 |
| s02_python/p016_annotated.py | PASS | 1.4 | 490 | $0.0001 | get_weather -> Get the weather forecast for a city. |
| s02_python/p017_define_basemodel.py | PASS | 2.3 | 611 | $0.0001 | title='Don Quixote' author='Miguel de Cervantes' year=1605 |
| s02_python/p018_validation_error.py | PASS | 1.5 | 620 | $0.0001 | 2 problems found: |
| s02_python/p019_field_constraints.py | PASS | 2.1 | 667 | $0.0001 | product='Keyboard' rating=5 tags=[] |
| s02_python/p020_field_descriptions.py | PASS | 4.7 | 609 | $0.0001 | { |
| s02_python/p021_nested_models.py | PASS | 8.9 | 714 | $0.0001 | Customer: Ana |
| s02_python/p022_literal_enum.py | PASS | 3.3 | 606 | $0.0001 | sentiment='negative' department=<Department.SUPPORT: 'support'> |
| s02_python/p023_model_json_schema.py | PASS | 1.8 | 616 | $0.0001 | { |
| s02_python/p024_dump_validate.py | PASS | 1.6 | 592 | $0.0001 | {'name': 'Madrid', 'country': 'Spain', 'population': 3400000} |
| s02_python/p025_decorators.py | PASS | 1.6 | 460 | $0.0001 | HELLO, ANA |
| s02_python/p026_generators.py | PASS | 4.2 | 46 | $0.0000 | Streaming shows the answer as it arrives  |
| s02_python/p027_stream.py | PASS | 0.9 | 95 | $0.0000 | '' 'S' 'unlight cont' 'ains all col' 'ors, and air' ' molecules scatter shor' 't |
| s02_python/p028_async_await.py | PASS | 1.7 | 76 | $0.0000 | LangChain is an open-source framework that simplifies building applications powe |
| s02_python/p029_gather.py | PASS | 1.1 | 103 | $0.0000 | Capital of Spain?  The capital of Spain is **Madrid**. |
| s03_chat_models/p030_init_chat_model.py | PASS | 2.1 | 152 | $0.0001 | Hi Ana! LangChain is an open-source framework that helps developers build applic |
| s03_chat_models/p031_provider_string.py | PASS | 0.1 | 0 | $0.0000 | ChatAnthropic -> claude-haiku-5-5 |
| s03_chat_models/p032_provider_class.py | PASS | 0.9 | 66 | $0.0000 | Use descriptive names in `snake_case` that say what the value represents, such a |
| s03_chat_models/p033_switch_provider.py | PASS | 2.2 | 141 | $0.0006 | anthropic:claude-sonnet-5-5  (71 tokens) |
| s03_chat_models/p034_message_classes.py | PASS | 1.1 | 73 | $0.0000 | system  You are a pirate. Answer in one short sentence. |
| s03_chat_models/p035_shortcut_formats.py | PASS | 2.8 | 76 | $0.0000 | SystemMessage -> Answer in one word. |
| s03_chat_models/p036_inside_aimessage.py | PASS | 0.8 | 23 | $0.0000 | text:           Bonjour! |
| s03_chat_models/p037_usage_metadata.py | PASS | 1.9 | 102 | $0.0000 | Hi!                                      in=12   out=14   total=26 |
| s03_chat_models/p038_estimate_cost.py | PASS | 2.3 | 234 | $0.0001 | 24 tokens in, 210 tokens out |
| s03_chat_models/p039_effort_max_tokens.py | PASS | 2.4 | 214 | $0.0001 | effort=low  answer='0.05'   5 output tokens |
| s03_chat_models/p040_timeout_retries.py | PASS | 1.0 | 17 | $0.0000 | Failed: AnthropicTimeoutError |
| s03_chat_models/p041_stream.py | PASS | 1.6 | 48 | $0.0000 | Coils of code unwind, |
| s03_chat_models/p042_batch.py | PASS | 1.5 | 126 | $0.0000 | Spain  Madrid |
| s03_chat_models/p043_async.py | PASS | 3.1 | 108 | $0.0000 | Ciao! |
| s03_chat_models/p044_chat_ollama.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s03_chat_models/p045_fake_model.py | PASS | 0.1 | 0 | $0.0000 | Hello! I am a fake model. |
| s03_chat_models/p046_configurable_model.py | PASS | 4.0 | 68 | $0.0002 | default -> Jupiter |
| s03_chat_models/p047_rate_limit_cache.py | PASS | 8.1 | 367 | $0.0000 | call 1 done at 2.8 s |
| s03_chat_models/p048_image_input.py | PASS | 1.8 | 459 | $0.0001 | The sign reads **"LUMEN BOOKS"** with the subtitle "New & second-hand books · Ca |
| s04_prompts_lcel/p049_prompt_template.py | PASS | 1.1 | 54 | $0.0000 | ['length', 'topic'] |
| s04_prompts_lcel/p050_chat_prompt_template.py | PASS | 1.4 | 89 | $0.0000 | system  You are a friendly chef. Answer in at most 25 words. |
| s04_prompts_lcel/p051_messages_placeholder.py | PASS | 0.9 | 128 | $0.0000 | 4 messages are sent |
| s04_prompts_lcel/p052_few_shot.py | PASS | 1.6 | 44 | $0.0000 | system Give the opposite of the word. One word only. |
| s04_prompts_lcel/p053_system_prompt.py | PASS | 5.6 | 1063 | $0.0005 | --- BEFORE (531 tokens) |
| s04_prompts_lcel/p054_i_dont_know.py | PASS | 2.2 | 329 | $0.0000 | When does the shop close?    The shop closes at 19:00 (7:00 PM). |
| s04_prompts_lcel/p055_lcel_pipe.py | PASS | 1.8 | 108 | $0.0000 | ChatPromptValue -> AIMessage -> str: True |
| s04_prompts_lcel/p056_runnable_interface.py | PASS | 2.6 | 155 | $0.0000 | ChatPromptTemplate   Runnable: True |
| s04_prompts_lcel/p057_passthrough_assign.py | PASS | 1.3 | 65 | $0.0000 | {'text': 'hi'} |
| s04_prompts_lcel/p058_runnable_parallel.py | PASS | 1.9 | 102 | $0.0000 | JOKE: Why did the cat sit on the computer? It wanted to keep an eye on the mouse |
| s04_prompts_lcel/p059_runnable_lambda.py | PASS | 1.1 | 96 | $0.0000 | A rainbow is a arc of colors—red, orange, yellow, green, blue, and violet—that a |
| s04_prompts_lcel/p060_routing.py | PASS | 2.3 | 171 | $0.0001 | What is 12 x 7?      12 × 7 = (10 × 7) + (2 × 7) = 70 + 14 = **84** |
| s04_prompts_lcel/p061_outline_then_text.py | PASS | 4.2 | 519 | $0.0002 | OUTLINE |
| s04_prompts_lcel/p062_get_graph.py | PASS | 13.5 | 0 | $0.0000 | Input:  ['animal'] |
| s04_prompts_lcel/p063_with_fallbacks.py | PASS | 2.8 | 236 | $0.0001 | Hello in Japanese is **こんにちは** (konnichiwa). |
| s04_prompts_lcel/p064_with_retry.py | PASS | 5.2 | 38 | $0.0000 |   save attempt 1 |
| s04_prompts_lcel/p065_runnable_config.py | PASS | 0.9 | 56 | $0.0000 | model start / tags: ['seq:step:2', 'demo', 'section-4'] / user: ana |
| s04_prompts_lcel/p066_injection_demo.py | PASS | 1.3 | 279 | $0.0001 | The customer reports that order #1234 arrived late with a damaged box and asks f |
| s04_prompts_lcel/p067_injection_defences.py | PASS | 0.9 | 237 | $0.0001 | The customer reports that order #1234 arrived late and in a damaged box and asks |
| s05_structured_output/p068_text_vs_structured.py | PASS | 3.1 | 808 | $0.0001 | - **Name:** Marta Ruiz |
| s05_structured_output/p069_pydantic_output.py | PASS | 2.2 | 1108 | $0.0003 | <class '__main__.Recipe'> |
| s05_structured_output/p070_typed_result.py | PASS | 1.7 | 1908 | $0.0003 | Average: 3.0 stars |
| s05_structured_output/p071_typeddict_output.py | PASS | 2.0 | 1237 | $0.0002 | dict {'city': 'Paris', 'country': 'France', 'population': 2100000} |
| s05_structured_output/p072_include_raw.py | PASS | 2.0 | 595 | $0.0001 | ['raw', 'parsed', 'parsing_error'] |
| s05_structured_output/p073_descriptions.py | PASS | 2.1 | 1394 | $0.0002 | date='next Friday' time='20:00' price=45.0 currency='USD' |
| s05_structured_output/p074_classification.py | PASS | 2.4 | 2764 | $0.0004 | I was charged twice this  billing         high   0.95 |
| s05_structured_output/p075_extract_list.py | PASS | 1.5 | 804 | $0.0001 | 4 people found |
| s05_structured_output/p076_nested_output.py | PASS | 1.4 | 990 | $0.0002 | Python Developer (mid level) at Norte Foods |
| s05_structured_output/p077_output_methods.py | PASS | 3.5 | 851 | $0.0001 | function_calling  -> title='The Two Fridas' year=1939 |
| s05_structured_output/p078_output_parsers.py | PASS | 1.9 | 383 | $0.0001 | The output should be formatted as a JSON instance that conforms to t ... |
| s05_structured_output/p079_stream_json.py | PASS | 1.2 | 106 | $0.0000 | {} |
| s05_structured_output/p080_validation_fails.py | PASS | 2.9 | 1193 | $0.0002 | OK:      SELECT id, name, created_at, last_login FROM users ORDER BY created_at  |
| s05_structured_output/p081_retry_with_error.py | PASS | 2.5 | 1241 | $0.0002 | attempt 1 failed: Value error, over 5 words: 'Your Journey Starts with Two Wheel |
| s05_structured_output/p082_invoice_header.py | PASS | 1.3 | 962 | $0.0002 | { |
| s05_structured_output/p083_invoice_lines.py | PASS | 1.6 | 1321 | $0.0003 | INV-2026-0142  2026-11-28  (3 lines) |
| s05_structured_output/p084_invoice_totals.py | PASS | 3.2 | 2642 | $0.0005 | INV-2026-0142: OK  (105.03 EUR) |
| s06_tools/p085_tool_call_in_message.py | PASS | 2.0 | 869 | $0.0001 | Q: What's the weather in Oslo? |
| s06_tools/p086_tool_decorator.py | PASS | 1.0 | 437 | $0.0001 | StructuredTool |
| s06_tools/p087_tool_schema.py | PASS | 1.0 | 534 | $0.0001 | shipping_cost - Calculate the shipping cost of a parcel in euros. |
| s06_tools/p088_bind_tools.py | PASS | 3.1 | 1532 | $0.0002 | What is 37 times 41?                 -> multiply({'a': 37, 'b': 41}) |
| s06_tools/p089_tool_message.py | PASS | 3.3 | 2074 | $0.0003 | tool: multiply({'a': 37, 'b': 41}) -> 1517.0 |
| s06_tools/p090_typed_parameters.py | PASS | 1.0 | 627 | $0.0001 | restaurant string  required  |
| s06_tools/p091_args_schema.py | PASS | 1.2 | 680 | $0.0001 | rejected: ('origin',) String should have at most 3 characters |
| s06_tools/p092_tool_names_docstrings.py | PASS | 2.6 | 1207 | $0.0002 | lookup_a / lookup_b -> ["lookup_a({'query': 'order 1042 status location'})", "lo |
| s06_tools/p093_parameter_descriptions.py | PASS | 1.7 | 536 | $0.0001 | value      number  The temperature to convert  |
| s06_tools/p094_tool_errors.py | PASS | 1.6 | 588 | $0.0001 | answer: I can check that, but I need the product ID for the blue mugs. The stock |
| s06_tools/p095_async_tools.py | PASS | 2.4 | 543 | $0.0001 | tool calls in one message: 3 |
| s06_tools/p096_web_search.py | PASS | 4.1 | 12306 | $0.0014 | The newest release on PyPI is 1.5.2, dated November 18, 2026, though some third- |
| s06_tools/p097_toolkit.py | PASS | 4.3 | 3145 | $0.0005 |   list_tables({}) |
| s06_tools/p098_weather_tool.py | PASS | 3.3 | 1065 | $0.0002 | Lisbon, Portugal: 16.3 °C, wind 12.6 km/h, clear sky |
| s06_tools/p099_currency_tool.py | PASS | 3.1 | 1263 | $0.0002 | 100.00 EUR = 108.65 USD (rate 1.0865, 2026-12-07) |
| s06_tools/p100_travel_assistant.py | PASS | 3.0 | 1755 | $0.0003 |   [get_weather] Tokyo, Japan: 11.0 °C, wind 4.3 km/h, light rain |
| s07_agents/p101_first_agent.py | PASS | 3.4 | 1841 | $0.0003 | I recommend ***Cosmos***. It costs **€14.90**. |
| s07_agents/p102_agent_result.py | PASS | 3.4 | 1839 | $0.0003 | keys: ['messages'] |
| s07_agents/p103_follow_messages.py | PASS | 2.7 | 1793 | $0.0002 | 1. Human  What is (3 + 4) x 5? |
| s07_agents/p104_recursion_limit.py | PASS | 3.4 | 1564 | $0.0002 | Stopped by recursion_limit after 3 status checks. |
| s07_agents/p105_system_prompt.py | PASS | 3.5 | 1924 | $0.0003 | WITHOUT system prompt: |
| s07_agents/p106_persona_rules.py | PASS | 5.2 | 2487 | $0.0004 | > Can I get 50% off? |
| s07_agents/p107_response_format.py | PASS | 2.3 | 1428 | $0.0002 | BookPick -> The Martian 11.50 EUR |
| s07_agents/p108_tool_vs_provider.py | PASS | 2.5 | 897 | $0.0001 | ToolStrategy     word='Heartwarming' score=9 |
| s07_agents/p109_stream_updates.py | PASS | 2.5 | 1896 | $0.0003 | [model] wants add |
| s07_agents/p110_stream_messages.py | PASS | 1.6 | 590 | $0.0001 | (3 + 4) × 5 = 35. Parentheses come first, so 3 + 4 = 7, and then 7 × 5 = 35. |
| s07_agents/p111_tool_runtime.py | PASS | 4.8 | 1818 | $0.0003 | schema the model sees: {} |
| s07_agents/p112_command_update.py | PASS | 2.6 | 1179 | $0.0002 | cart in state: ['Cosmos', 'Dune'] |
| s07_agents/p113_parallel_calls.py | PASS | 3.9 | 1287 | $0.0002 | tool calls in one message: 3 |
| s07_agents/p114_tool_safety.py | PASS | 2.9 | 836 | $0.0003 | I haven't refunded order 1042. My refund tool only issues a full refund of an en |
| s07_agents/p115_trip_tools.py | PASS | 2.8 | 699 | $0.0001 | Tokyo: 11.0 °C, light rain |
| s07_agents/p116_trip_plan.py | PASS | 5.4 | 3287 | $0.0006 | { |
| s07_agents/p117_run_planner.py | PASS | 6.7 | 6590 | $0.0010 |   [convert_currency] Unknown currency: EUR or EUR |
| s08_middleware/p118_agent_hooks.py | PASS | 2.0 | 932 | $0.0001 | before_agent  (once, at the start) |
| s08_middleware/p119_before_model.py | PASS | 2.3 | 265 | $0.0001 | > Recommend a sci-fi book. |
| s08_middleware/p120_dynamic_prompt.py | PASS | 2.6 | 313 | $0.0001 | Leo (beginner): |
| s08_middleware/p121_switch_models.py | PASS | 2.6 | 766 | $0.0017 |   1 words -> claude-haiku-5-5 |
| s08_middleware/p122_wrap_tool_call.py | PASS | 2.9 | 1267 | $0.0003 |   check_stock({'title': 'Cosmos'}) -> 4 [5.8 ms] |
| s08_middleware/p123_count_tool_calls.py | PASS | 3.2 | 2272 | $0.0003 | (2 + 3) × (4 + 5) = 5 × 9 = **45** |
| s08_middleware/p124_model_call_limit.py | PASS | 2.5 | 1539 | $0.0002 | messages: human > ai > tool > ai > tool > ai > tool > ai |
| s08_middleware/p125_tool_call_limit.py | PASS | 3.7 | 1661 | $0.0003 | tool: Tool call limit exceeded. Do not call 'search_flights' again. |
| s08_middleware/p126_summarization.py | PASS | 3.9 | 2165 | $0.0005 | messages: 11 in, 4 after the run |
| s08_middleware/p127_pii.py | PASS | 3.2 | 503 | $0.0002 | model saw: I'm [REDACTED_EMAIL], card **** **** **** 1111. Phone [REDACTED_PHONE |
| s08_middleware/p128_model_fallback.py | PASS | 1.0 | 43 | $0.0000 | Ciao! (or "Buongiorno" for a more formal greeting) |
| s08_middleware/p129_retries.py | PASS | 3.2 | 991 | $0.0001 |   get_rate attempt 1: ConnectionError |
| s08_middleware/p130_hitl.py | PASS | 1.6 | 1078 | $0.0001 | waiting for approval: cancel_order {'order_id': '1077'} |
| s08_middleware/p131_approve_edit_reject.py | PASS | 8.7 | 3686 | $0.0007 | [approve] model's draft: Good news! We're open on Sundays. Stop by and see us th |
| s08_middleware/p132_email_tools.py | PASS | 1.1 | 578 | $0.0001 | marta.ruiz@nortefoods.example |
| s08_middleware/p133_email_agent.py | PASS | 6.1 | 2916 | $0.0005 | To: marta.ruiz@nortefoods.example |
| s09_memory/p134_no_memory.py | PASS | 1.9 | 126 | $0.0001 | 1: Hi Ana, nice to meet you! How can I help you today? |
| s09_memory/p135_history_by_hand.py | PASS | 1.9 | 112 | $0.0000 | > Hi, I'm Ana. |
| s09_memory/p136_checkpointer.py | PASS | 2.3 | 112 | $0.0000 | > Hi, I'm Ana. |
| s09_memory/p137_threads.py | PASS | 5.5 | 695 | $0.0002 | [user-ana] > Hi, I'm Ana. I love sci-fi. |
| s09_memory/p138_sqlite_saver.py | PASS | 2.3 | 168 | $0.0001 | messages saved in chats.db: 0 |
| s09_memory/p139_chat_loop.py | PASS | 3.0 | 313 | $0.0001 | New chat. |
| s09_memory/p140_trim_messages.py | PASS | 1.3 | 116 | $0.0000 |   kept: human: I'm looking for a gift for my dad. |
| s09_memory/p141_summarize_old.py | PASS | 17.1 | 6107 | $0.0014 | [2 saved] Hi Ana, nice to meet you! How can I help you today? |
| s09_memory/p142_context_schema.py | PASS | 4.3 | 1776 | $0.0002 | ana: Tu plan actual es **Pro**, que incluye: |
| s09_memory/p143_context_security.py | PASS | 4.6 | 2208 | $0.0004 | > List my notes. |
| s09_memory/p144_state_schema.py | PASS | 4.8 | 1175 | $0.0004 | 1: Since you've read *Dune* and *Foundation*, you might enjoy: |
| s09_memory/p145_tools_update_state.py | PASS | 3.8 | 2821 | $0.0004 | > Add Dune and Cosmos to my list. |
| s09_memory/p146_store_put_search.py | PASS | 2.5 | 70 | $0.0000 | get: {'text': 'Vegetarian', 'topic': 'food'} |
| s09_memory/p147_memory_tools.py | PASS | 6.2 | 3049 | $0.0006 | in the store: ['The user is vegetarian.', 'The user hates coriander.'] |
| s09_memory/p148_memory_compared.py | PASS | 7.0 | 3862 | $0.0006 | [chat-1] > I'm allergic to nuts. Also, my cat is called Miso. |
| s10_documents/p149_rag_steps.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p150_keyword_search.py | PASS | 3.0 | 445 | $0.0002 | > Can I return a book? |
| s10_documents/p151_document.py | PASS | 0.8 | 106 | $0.0000 | text:     Returns are free within 30 days. |
| s10_documents/p152_loaders.py | PASS | 8.3 | 1138 | $0.0001 | returns.txt: 915 characters |
| s10_documents/p153_custom_loader.py | PASS | 1.0 | 237 | $0.0001 | 6 documents |
| s10_documents/p154_recursive_splitter.py | PASS | 1.5 | 393 | $0.0001 | 915 characters -> 5 chunks |
| s10_documents/p155_chunk_size.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p156_embeddings.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p157_similarity.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p158_in_memory_store.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p159_search_with_scores.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p160_chroma.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p161_pgvector.py | SKIP | 0 | 0 | $0.0000 | needs a PostgreSQL server with pgvector |
| s10_documents/p162_retriever.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p163_mmr_threshold.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p164_metadata.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s10_documents/p165_filter.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p166_rag_chain.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p167_format_context.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p168_retriever_tool.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p169_two_step_vs_agentic.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p170_cited_answer.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p171_check_sources.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p172_multi_query.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p173_hybrid_bm25.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p174_rerank.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p175_indexing_api.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p176_followups_agent.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p177_standalone_question.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p178_index_folder.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p179_chat_citations.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s11_rag/p180_page_numbers.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (it imports the RAG chain of p179) |
| s12_langgraph/p181_why_langgraph.py | PASS | 2.9 | 198 | $0.0001 | > I want my money back for order 1042. |
| s12_langgraph/p182_state_nodes_edges.py | PASS | 1.0 | 108 | $0.0000 | 24 words |
| s12_langgraph/p183_start_end_compile.py | PASS | 0.9 | 56 | $0.0000 | +-----------+   |
| s12_langgraph/p184_reducers.py | PASS | 0.1 | 0 | $0.0000 | status  shipped |
| s12_langgraph/p185_messages_state.py | PASS | 1.0 | 44 | $0.0000 | human Hi! I'm Ana. |
| s12_langgraph/p186_conditional_edges.py | PASS | 2.8 | 1635 | $0.0002 | > My parcel hasn't arrived yet. |
| s12_langgraph/p187_loop.py | PASS | 0.8 | 54 | $0.0000 | try 1: Every page, a new light. (24 characters) |
| s12_langgraph/p188_agent_from_scratch.py | PASS | 1.7 | 1283 | $0.0002 | human Where is order 1042, and when do you open on Sunday? |
| s12_langgraph/p189_vs_create_agent.py | PASS | 4.8 | 2563 | $0.0004 | from scratch: nodes ['agent', 'tools'], 5 messages |
| s12_langgraph/p190_checkpointer.py | PASS | 5.9 | 859 | $0.0003 | [ana] Hi, I'm Ana. I love poetry. |
| s12_langgraph/p191_state_history.py | PASS | 0.5 | 0 | $0.0000 | now: {'status': 'shipped'} next: () |
| s12_langgraph/p192_interrupt.py | PASS | 1.4 | 125 | $0.0000 | paused with: {'draft': "Yes, you can return a gift book, but you'll typically ne |
| s12_langgraph/p193_resume.py | PASS | 3.8 | 354 | $0.0001 | [t-7] Can I return a book I got as a gift? |
| s12_langgraph/p194_stream_modes.py | PASS | 2.8 | 119 | $0.0000 | --- values |
| s12_langgraph/p195_custom_events.py | PASS | 8.0 | 1899 | $0.0009 | custom   checking 1/3: Dune |
| s12_langgraph/p196_subgraphs.py | PASS | 1.0 | 47 | $0.0000 | parent        {'write': {'text': 'Good news: your order is on its way out the do |
| s12_langgraph/p197_fan_out_in.py | PASS | 2.2 | 92 | $0.0000 | checks done after 1.0 s, not 1.5 |
| s12_langgraph/p198_send.py | PASS | 2.5 | 301 | $0.0001 | summaries: ['Gripping, richly built world.', 'Slow start, brilliant finish.', 'L |
| s12_langgraph/p199_functional_api.py | PASS | 3.2 | 358 | $0.0001 | ## Curling Up with a Good Book |
| s12_langgraph/p200_durable_retry.py | PASS | 3.6 | 58 | $0.0000 | download: done (slow, 10 minutes) |
| s12_langgraph/p201_studio.py | PASS | 0.0 | 0 | $0.0000 |         +-----------+          |
| s13_multi_agent/p202_one_or_many.py | PASS | 2.6 | 1831 | $0.0003 | > A bot that answers questions about opening hours and shipping. |
| s13_multi_agent/p203_patterns_compared.py | PASS | 0.6 | 0 | $0.0000 | one agent:   12 tools, 1437 tokens |
| s13_multi_agent/p204_supervisor.py | PASS | 5.8 | 3860 | $0.0006 | > Do you have Dune in stock? And where is my order 1042? |
| s13_multi_agent/p205_structured_subagent.py | PASS | 5.0 | 2678 | $0.0004 | > Can I buy 5 copies of Dune for my book club? |
| s13_multi_agent/p206_handoffs.py | PASS | 7.3 | 3974 | $0.0006 | > Do you have Dune? |
| s13_multi_agent/p207_router.py | PASS | 3.1 | 2599 | $0.0004 | > Is Kindred in stock, and has order 1043 shipped yet? |
| s13_multi_agent/p208_mcp_tools.py | PASS | 81.3 | 546 | $0.0001 | add['a', 'b']: Add two numbers. |
| s13_multi_agent/p209_stdio_agent.py | PASS | 22.3 | 1588 | $0.0002 | tools: ['add', 'multiply', 'current_time'] |
| s13_multi_agent/p210_remote_http.py | PASS | 20.2 | 2428 | $0.0003 | tools: ['ask_wiki_question', 'read_wiki_contents', 'read_wiki_structure'] |
| s13_multi_agent/p211_lumen_server.py | PASS | 1.5 | 0 | $0.0000 |  |
| s13_multi_agent/p212_use_own_server.py | PASS | 45.6 | 1185 | $0.0002 |   check_stock -> Dune: 3 in stock, 18.90 EUR |
| s13_multi_agent/p213_planner.py | PASS | 2.3 | 868 | $0.0002 | - What is the current size and growth trend of the e-book market in Spain, inclu |
| s13_multi_agent/p214_searcher.py | PASS | 7.4 | 14370 | $0.0019 | - Worldmetrics reports e-book sales of EUR 378 million in 2022, equal to 9% of t |
| s13_multi_agent/p215_writer.py | PASS | 2.9 | 600 | $0.0002 | # Should We Sell E-Books? |
| s13_multi_agent/p216_research_team.py | FAIL | 20.2 | 132062 | $0.0164 | planner: 4 sub-questions |
| s14_testing/p217_what_to_check.py | PASS | 2.9 | 168 | $0.0000 | - Welcome to Lumen Books, where every page is a new light to explore! |
| s14_testing/p218_fake_model_test.py | SKIP | 0 | 0 | $0.0000 | pytest file: offline by design (run it with pytest) |
| s14_testing/p219_tool_calls_test.py | SKIP | 0 | 0 | $0.0000 | pytest file: offline by design (run it with pytest) |
| s14_testing/p220_tools_test.py | SKIP | 0 | 0 | $0.0000 | pytest file: offline by design (run it with pytest) |
| s14_testing/p221_agent_messages_test.py | SKIP | 0 | 0 | $0.0000 | pytest file: offline by design (run it with pytest) |
| s14_testing/p222_graph_node_test.py | SKIP | 0 | 0 | $0.0000 | pytest file: offline by design (run it with pytest) |
| s14_testing/p223_guard_test.py | SKIP | 0 | 0 | $0.0000 | pytest file: offline by design (run it with pytest) |
| s14_testing/p224_record_replay.py | PASS | 1.2 | 66 | $0.0000 | run 1: 'Turn Pages' in 0.79 s |
| s14_testing/p225_turn_on_tracing.py | PASS | 2.9 | 1451 | $0.0002 | tracing: off / project: default |
| s14_testing/p226_read_trace.py | PASS | 2.3 | 1451 | $0.0002 | shop-chat [chain] 2.03 s |
| s14_testing/p227_traceable.py | PASS | 2.1 | 354 | $0.0002 | Kindred, Octavia Butler's acclaimed time-travel novel about slavery and family,  |
| s14_testing/p228_tags_metadata.py | PASS | 3.6 | 2515 | $0.0003 | shop-chat / tags ['web-chat', 'prompt-v2'] / user ana |
| s14_testing/p229_dataset.py | SKIP | 0 | 0 | $0.0000 | needs LANGSMITH_API_KEY in .env |
| s14_testing/p230_evaluate.py | SKIP | 0 | 0 | $0.0000 | needs LANGSMITH_API_KEY in .env |
| s14_testing/p231_llm_judge.py | SKIP | 0 | 0 | $0.0000 | needs LANGSMITH_API_KEY in .env |
| s14_testing/p232_compare_prompts.py | SKIP | 0 | 0 | $0.0000 | needs LANGSMITH_API_KEY in .env |
| s14_testing/p233_trajectory.py | SKIP | 0 | 0 | $0.0000 | needs LANGSMITH_API_KEY in .env |
| s15_production/p234_fastapi_agent.py | PASS | 2.7 | 1263 | $0.0002 | POST /chat -> 200 |
| s15_production/p235_threads.py | PASS | 3.9 | 2574 | $0.0003 | POST /chat -> 200 |
| s15_production/p236_streaming.py | PASS | 3.0 | 1451 | $0.0002 | POST /chat/stream -> 200 |
| s15_production/p237_sse.py | PASS | 3.9 | 1451 | $0.0002 | POST /chat/events -> 200 |
| s15_production/p238_graph.py | PASS | 0.7 | 0 | $0.0000 | graph 'lumen' -> ./p238_graph.py:graph |
| s15_production/p240_cost_control.py | PASS | 7.1 | 4625 | $0.0119 | 0.87 s  $0.00007  ['claude-haiku-5-5']  When do you open on Sunday? |
| s15_production/p241_checklist.py | PASS | 0.8 | 17 | $0.0000 | [x] API key comes from the environment |
| s15_production/p242_classic_chains.py | PASS | 2.4 | 50 | $0.0000 | old: Bonjour |
| s15_production/p243_old_agents.py | PASS | 8.5 | 1914 | $0.0003 | old: [{'text': 'Yes, we have Kindred in stock. We have 5 copies at 14.00 EUR eac |
| s15_production/p244_requirements.py | PASS | 0.0 | 0 | $0.0000 | model='anthropic:claude-haiku-5-5' embeddings='ollama:nomic-embed-text' docs_dir |
| s15_production/p245_rag_tools.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s15_production/p246_helpdesk_agent.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s15_production/p247_capstone_api.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s15_production/p248_capstone_test.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s15_production/p249_capstone_evals.py | SKIP | 0 | 0 | $0.0000 | needs Ollama (embeddings or a local model): install it and run 'ollama pull nomic-embed-text' |
| s15_production/p250_smoke_check.py | SKIP | 0 | 0 | $0.0000 | needs the capstone API running (and Ollama) |

**204 passed, 1 failed, 45 skipped. Spend: $0.0668**
