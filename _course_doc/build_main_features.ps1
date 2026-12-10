# Builds "LangChain - Main Features.docx": why LangChain exists, its licence, enterprise support, costs,
# and how it compares with LangGraph and Pydantic AI (a course resource, like the Pydantic AI one).
# Usage:  pwsh -File build_main_features.ps1  [-OutFile path]
# Block types are the same as in course_content.ps1 (plus 'h1'). Prices were read on 2026-12-10.
param([string]$OutFile)

. (Join-Path $PSScriptRoot 'docx_lib.ps1')
. (Join-Path $PSScriptRoot 'course_content.ps1')    # for the course title
if (-not $OutFile) { $OutFile = Join-Path (Split-Path $PSScriptRoot -Parent) 'LangChain - Main Features.docx' }

$Doc = @{
    Title    = 'LangChain: Main Features'
    Subtitle = 'Why it exists, its licence, enterprise support and costs, and how it compares'
    Blocks   = @(
        @{ t = 'callout'; kind = 'idea'; title = 'In short'; lines = @(
            'LangChain is open source under the **MIT licence**: free for any use, including commercial. The free library comes with no warranty. If your business needs guarantees, you pay LangChain Inc. for a support plan, or for **LangSmith**, the platform that traces, evaluates and deploys your agents.'
        ) }

        # ---------------------------------------------------------- 1
        @{ t = 'h2'; x = '1. Why it exists and its main advantages' }
        @{ t = 'p'; x = '**The purpose:** every model provider has its own SDK, message format and tool-calling rules. LangChain gives them **one interface**, plus the pieces an LLM application needs around the model: prompts, structured output, tools, agents, documents, vector stores and memory. Version 1.0 slimmed it down: `create_agent` became the standard agent, it runs on LangGraph, and the old chains and `AgentExecutor` moved to `langchain-classic` (Lecture 118).' }
        @{ t = 'p'; x = '**Main advantages over other options:**' }
        @{ t = 'table'; widths = @(2200, 3700, 3126); rows = @(
            ,@('Advantage', 'LangChain', 'Typical alternative')
            ,@('One interface for every model', '`init_chat_model("anthropic:claude-haiku-5-5")`. Changing provider means changing one string (Section 3).', 'Raw SDKs: one provider each, each with its own message format.')
            ,@('A standard agent', '`create_agent` gives you the tool loop, structured output, streaming and checkpoints (Section 7).', 'You write the tool loop yourself.')
            ,@('Middleware', 'Summarization, model fallback, PII redaction, call limits and human approval, added in one line each (Section 8).', 'Custom code around every model call.')
            ,@('Integrations', 'Hundreds of partner packages: `langchain-anthropic`, `langchain-chroma`, `langchain-postgres`, `langchain-ollama`, MCP adapters...', 'Glue code for every database and API.')
            ,@('LangGraph for complex workflows', 'State, branches, loops, interrupts for human approval, and checkpoints to resume after a crash (Section 12).', 'A hand-made state machine.')
            ,@('Observability and evals', 'LangSmith: set two environment variables and every run is traced; datasets and evaluators for quality (Section 14).', 'Separate tools, wired in by hand.')
            ,@('Ecosystem', 'The largest community: tutorials, examples, and many developers who already know it.', 'Smaller communities.')
        ) }
        @{ t = 'p'; x = '**Where it is weaker:**' }
        @{ t = 'bullets'; items = @(
            'It has **many concepts**: runnables, messages, middleware, graph state, reducers, checkpointers, plus LangSmith. A small project may not need them all.'
            'It **moves fast**. Tutorials and AI answers often show 0.x code (`LLMChain`, `AgentExecutor`, `langchain-community`) that is deprecated or moved. This course uses only the 1.x APIs.'
            'Results and graph state are **dicts and TypedDicts** (`result["structured_response"]`), so the type checker catches fewer mistakes than in Pydantic AI.'
            'The **community package is being sunset**: integrations now live in their own partner packages, and some older ones were never moved.'
        ) }

        # ---------------------------------------------------------- 2
        @{ t = 'h2'; x = '2. Is it open source?' }
        @{ t = 'p'; x = 'Yes. Every package this course installs is **MIT licensed** (checked in the course environment on 10 December 2026). You can use, change and ship it in commercial products for free. The code is on GitHub: github.com/langchain-ai/langchain and github.com/langchain-ai/langgraph.' }
        @{ t = 'table'; widths = @(3800, 1600, 3626); rows = @(
            ,@('Package', 'Version', 'Licence')
            ,@('`langchain`, `langchain-core`, `langchain-classic`', '1.5 / 1.9 / 1.1', 'MIT')
            ,@('`langchain-anthropic`, `langchain-ollama`', '1.8 / 1.2', 'MIT')
            ,@('`langgraph`, `langgraph-checkpoint`, `langgraph-checkpoint-sqlite`', '1.2 / 4.3 / 3.1', 'MIT')
            ,@('`langchain-chroma`, `langchain-postgres`, `langchain-text-splitters`', '1.2 / 0.0.19 / 1.2', 'MIT')
            ,@('`langchain-mcp-adapters`', '0.3', 'MIT')
            ,@('`langsmith` (the SDK)', '0.16', 'MIT')
        ) }
        @{ t = 'callout'; kind = 'warn'; title = 'One exception: the LangSmith platform'; lines = @(
            'The `langsmith` SDK is MIT, but the **LangSmith platform** (the server and web app that store traces, run evals and host Agent Servers) is closed source and a paid service. Running it on your own servers needs an Enterprise plan.'
        ) }

        # ---------------------------------------------------------- 3
        @{ t = 'h2'; x = '3. Is it warrantied for enterprise production?' }
        @{ t = 'p'; x = '**Not the free version.** The MIT licence says the software is provided "as is", with no warranty and no liability. That is standard for open source, the same as for FastAPI, Django or Pydantic AI.' }
        @{ t = 'p'; x = 'What does exist:' }
        @{ t = 'bullets'; items = @(
            '**It is used in production** by many companies, and LangChain Inc. is a well-funded company that maintains it full time.'
            '**Paid support plans:** Base, Standard and Premium. Standard and Premium include advanced support for the open-source libraries, not only for LangSmith. Self-hosted LangSmith requires Premium.'
            '**An uptime SLA for the cloud service:** "reasonable commercial efforts" to keep 99.5% API uptime, with service credits of 10% of quarterly fees below 99.5% and 20% below 99%.'
            '**A real warranty, SLA or liability only comes from a signed contract** with LangChain Inc. The free library never includes one.'
        ) }
        @{ t = 'table'; widths = @(2600, 2000, 2000, 2426); rows = @(
            ,@('First response time', 'Base', 'Standard', 'Premium')
            ,@('Sev 1: service unavailable', '4 h, business hours', '2 h, business hours', '30 min, 24x7')
            ,@('Sev 2: service degraded', 'not included', '4 h, business hours', '2 h, 24x7')
            ,@('Sev 3: service impacted', 'not included', '2 business days', '1 business day')
            ,@('Sev 4: minor issue', 'not included', '2 business days', '2 business days')
        ) }
        @{ t = 'p'; x = 'Business hours are 8:00 to 20:00 US Eastern time, Monday to Friday. Premium adds a shared Slack or Teams channel, phone escalation, proactive monitoring and an assigned AI engineer. Base is for monthly pay-as-you-go accounts; Standard and Premium need an annual contract. No support prices are published.' }

        # ---------------------------------------------------------- 4
        @{ t = 'h2'; x = '4. Do businesses need to pay?' }
        @{ t = 'table'; widths = @(3000, 6026); rows = @(
            ,@('You need', 'Cost')
            ,@('The framework (LangChain, LangGraph, the integrations)', '**Free** (MIT).')
            ,@('The LLM itself (Claude, GPT, Gemini...)', '**Paid to the model provider** per token: usually the main running cost. Running every example of this course once with Claude Haiku 5.5 cost about **$0.04**.')
            ,@('LangSmith Developer', '**$0**, 1 seat, up to 5,000 base traces a month, then pay as you go. Community support.')
            ,@('LangSmith Plus', '**$39 per seat per month**, unlimited seats, up to 10,000 base traces a month, then pay as you go. Includes one small serverless Agent Server.')
            ,@('LangSmith Enterprise', '**Custom pricing**, invoiced annually. Self-hosted and hybrid deployment, custom SSO and access control, a support SLA, custom seats and workspaces.')
            ,@('Extra traces', 'Pay as you go. Base traces are kept 14 days, extended traces 180 days (for an extra fee). The pricing page does not list a per-trace price: check the usage calculator.')
            ,@('Agent Servers (deployment)', 'Metered in LangChain Standard Units (1 LSU = $1), for example 0.0675 LSU per vCPU-hour of runtime compute. Serverless servers scale to zero; dedicated servers are always on for production.')
            ,@('Support plan with an SLA', '**By contract** with LangChain sales.')
        ) }
        @{ t = 'p'; x = '**Recommendation for an enterprise:**' }
        @{ t = 'bullets'; items = @(
            'Use the free framework, and pay your model provider.'
            'Trace with LangSmith (the free tier is enough to start), or with any OpenTelemetry tool you already have: LangChain does not require LangSmith.'
            'Deploy LangGraph apps on your own infrastructure (a Docker image, Lecture 116) unless you want the managed Agent Server.'
            'Buy a support plan only if your company requires a vendor SLA for production dependencies.'
            'If trace data must stay on your own servers, self-hosted LangSmith needs an Enterprise contract and the Premium support plan.'
        ) }
        @{ t = 'callout'; kind = 'warn'; title = 'Prices change'; lines = @(
            'These prices were read from langchain.com/pricing and langchain.com/support-plans on 10 December 2026. Confirm current prices and terms with LangChain before making a purchase decision.'
        ) }

        # ---------------------------------------------------------- 5
        @{ t = 'h2'; x = '5. LangChain, LangGraph and Pydantic AI' }
        @{ t = 'p'; x = '**In one line:**' }
        @{ t = 'bullets'; items = @(
            '**LangChain** is a large toolkit: hundreds of integrations and a standard `create_agent`.'
            '**LangGraph** is a lower-level engine for running agents as stateful graphs. LangChain''s agents run on it.'
            '**Pydantic AI** is one compact, type-safe framework from the Pydantic team: simple agents, and graphs when you need them.'
        ) }
        @{ t = 'table'; widths = @(1800, 2400, 2400, 2426); rows = @(
            ,@('', 'LangChain', 'LangGraph', 'Pydantic AI')
            ,@('What it is', 'Agent framework plus a huge integration library', 'Low-level runtime for stateful, long-running workflows', 'Agent framework built on Pydantic types')
            ,@('Level', 'High (`create_agent`)', 'Low (nodes, edges, state)', 'High (`Agent`), with `pydantic-graph` for low-level cases')
            ,@('Made by', 'LangChain Inc.', 'LangChain Inc.', 'Pydantic')
            ,@('Licence', 'MIT', 'MIT', 'MIT')
            ,@('Paid platform', 'LangSmith (tracing, evals)', 'LangSmith Deployment (Agent Servers)', 'Logfire (tracing); any OpenTelemetry backend also works')
        ) }
        @{ t = 'p'; x = '**The same agent in both** (structured output plus one tool):' }
        @{ t = 'code'; label = 'LangChain 1.x'; x = @'
from langchain.agents import create_agent
from pydantic import BaseModel

class Weather(BaseModel):
    city: str
    summary: str

def get_temperature(city: str) -> float:
    """Get the temperature of a city in degrees C."""
    return 21.5

agent = create_agent(
    "anthropic:claude-haiku-5-5",
    tools=[get_temperature],
    response_format=Weather,
    system_prompt="You are a weather assistant.",
)
result = agent.invoke({"messages": [("user", "Weather in Madrid?")]})
weather = result["structured_response"]    # a dict key: not type-checked
'@ }
        @{ t = 'code'; label = 'Pydantic AI'; x = @'
from pydantic import BaseModel
from pydantic_ai import Agent

class Weather(BaseModel):
    city: str
    summary: str

agent = Agent("anthropic:claude-haiku-5-5", output_type=Weather,
              instructions="You are a weather assistant.")

@agent.tool_plain
def get_temperature(city: str) -> float:
    """Get the temperature of a city in degrees C."""
    return 21.5

weather = agent.run_sync("Weather in Madrid?").output    # typed as Weather
'@ }
        @{ t = 'p'; x = 'Since version 1.0, the simple case looks very similar in both. The real differences are in the details:' }
        @{ t = 'table'; widths = @(2000, 3513, 3513); rows = @(
            ,@('Topic', 'LangChain / LangGraph', 'Pydantic AI')
            ,@('Type safety', 'Results and graph state are dicts and TypedDicts. Many mistakes appear only at run time.', '`Agent[Deps, Output]` is generic: the editor knows the types of `result.output`, `ctx.deps` and tool arguments.')
            ,@('Validation and retries', 'Structured output is supported; retries and fallbacks are middleware.', 'Built in: a validation error goes back to the model, which fixes its answer.')
            ,@('Dependencies', 'Runtime context, config or closures.', 'First-class `deps_type` plus `RunContext`, easy to swap in tests.')
            ,@('Extending behaviour', 'Middleware: very flexible, many ready-made pieces.', 'Plain Python hooks, toolsets and history processors.')
            ,@('Integrations', '**Biggest strength:** loaders, vector stores, retrievers, tools.', 'Fewer: model providers, MCP, a few tools. You write the rest.')
            ,@('Workflows', '**LangGraph is very strong:** checkpoints, interrupts, time travel, streaming, a large community.', '`pydantic-graph` plus durable execution (Temporal, DBOS). Less widely used.')
            ,@('Testing', 'Fake chat models, pytest, LangSmith evals.', '`TestModel`, `FunctionModel`, `agent.override()`, Pydantic Evals.')
            ,@('Learning curve', 'Many concepts and layers.', 'Small API, mostly plain Python.')
            ,@('Ecosystem', 'Larger and older: more tutorials and people who know it.', 'Younger, growing fast.')
        ) }
        @{ t = 'h2'; x = 'When to choose which' }
        @{ t = 'p'; x = '**Choose LangChain when** you need many ready-made integrations quickly (RAG over many document sources and vector databases), want one interface across model providers, or your team already knows it.' }
        @{ t = 'p'; x = '**Choose LangGraph when** the workflow is complex and long-running: branches, loops, human approval, and resuming after a crash. It is the most proven graph runtime, with the LangSmith deployment platform behind it.' }
        @{ t = 'p'; x = '**Choose Pydantic AI when** correct, typed data matters most (extraction, forms, financial data), you want type-checked code and easy unit tests, or you want a small dependency footprint.' }
        @{ t = 'callout'; kind = 'tip'; title = 'Mixing them is fine'; lines = @(
            'They are not exclusive: you can call a Pydantic AI agent from a LangGraph node, or use a LangChain document loader inside a Pydantic AI tool.'
        ) }

        # ---------------------------------------------------------- Sources
        @{ t = 'h2'; x = 'Sources' }
        @{ t = 'bullets'; items = @(
            'LangSmith pricing: https://www.langchain.com/pricing'
            'LangChain support plans and SLA: https://www.langchain.com/support-plans'
            'LangSmith Enterprise: https://www.langchain.com/enterprise'
            'LangSmith self-hosting: https://docs.langchain.com/langsmith/self-hosted'
            'Licences: the package metadata in the course environment (`pip show langchain`).'
        ) }
    )
}

$body = [System.Text.StringBuilder]::new()
[void]$body.Append((New-Para 'Title' (Get-TitleRuns $Doc.Title)))
[void]$body.Append((New-Para 'Subtitle' (Get-Runs $Doc.Subtitle)))
$updated = (Get-Date).ToString('MMMM yyyy', [cultureinfo]'en-GB')
[void]$body.Append((New-Para 'Meta' (Get-Runs "$($Course.Title)   ·   Course resource   ·   $updated")))
foreach ($b in $Doc.Blocks) { [void]$body.Append((ConvertTo-BlockXml $b)) }

Save-Docx $body.ToString() $OutFile "$($Course.Title) · Main features"
"Built: $OutFile"
