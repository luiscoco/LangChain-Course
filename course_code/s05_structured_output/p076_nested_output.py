# Prompt #76 - Nested output models
# Run prompt: "Parse this job posting: ..."

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

POSTING = """Norte Foods is hiring a Python Developer (mid level) for our
data team. Salary 45,000-55,000 EUR a year. You know Python, SQL and
Docker; LangChain is a plus. Fully remote within Spain."""


class Salary(BaseModel):
    minimum: int
    maximum: int
    currency: str = Field(description="ISO 4217 code, such as EUR")


class JobPosting(BaseModel):
    title: str
    company: str
    salary: Salary | None = Field(default=None, description="None if not given")
    skills: list[str] = Field(description="Technical skills, short names")
    remote: bool


model = init_chat_model("anthropic:claude-haiku-5-5")
parse = model.with_structured_output(JobPosting)

job = parse.invoke(f"Parse this job posting:\n{POSTING}")
print(f"{job.title} at {job.company}")
if job.salary:  # a nested object, with its own fields
    pay = job.salary
    print(f"Salary: {pay.minimum:,}-{pay.maximum:,} {pay.currency}")
print("Skills:", ", ".join(job.skills))
print("Remote:", "yes" if job.remote else "no")
