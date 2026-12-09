# Prompt #229 - A LangSmith dataset
# Needs LANGSMITH_API_KEY. Creates the dataset "lumen-faq" once.

from langsmith import Client

NAME = "lumen-faq"
EXAMPLES = [  # (inputs, reference outputs)
    ({"question": "Do you have Dune?"},
     {"answer": "Yes, 3 copies at 18.90 EUR.", "must_include": "18.90",
      "tools": ["check_stock"]}),
    ({"question": "Is Emma in stock?"},
     {"answer": "No, Emma is sold out (9.50 EUR).", "must_include": "sold out",
      "tools": ["check_stock"]}),
    ({"question": "Where is my order 1042?"},
     {"answer": "It shipped on 2 December and arrives on Friday.",
      "must_include": "Friday", "tools": ["order_status"]}),
    ({"question": "Do you have Kindred? And has order 1043 shipped?"},
     {"answer": "Yes, 5 copies at 14.00 EUR. Order 1043 ships tomorrow.",
      "must_include": "tomorrow", "tools": ["check_stock", "order_status"]}),
    ({"question": "When do you open on Sunday?"},
     {"answer": "On Sunday we open from 10:00 to 14:00.",
      "must_include": "10:00", "tools": []}),
]

client = Client()
if client.has_dataset(dataset_name=NAME):
    print(f"'{NAME}' already exists")
else:
    dataset = client.create_dataset(
        NAME, description="Lumen Books questions with good answers.")
    client.create_examples(dataset_id=dataset.id, examples=[
        {"inputs": inputs, "outputs": outputs} for inputs, outputs in EXAMPLES])
    print(f"created '{NAME}' with {len(EXAMPLES)} examples")

for example in client.list_examples(dataset_name=NAME):
    print("-", example.inputs["question"])
