# Builds "LangChain - Student Setup Guide.docx" (a student handout for Udemy resources).
# Usage:  pwsh -File build_setup_guide.ps1  [-OutFile path]
# Block types are the same as in course_content.ps1 (plus 'h1').
param([string]$OutFile)

. (Join-Path $PSScriptRoot 'docx_lib.ps1')
. (Join-Path $PSScriptRoot 'course_content.ps1')    # for the course title
if (-not $OutFile) { $OutFile = Join-Path (Split-Path $PSScriptRoot -Parent) 'LangChain - Student Setup Guide.docx' }

$Guide = @{
    Title    = 'Setting Up Your Environment'
    Subtitle = 'Student guide: everything you need to run the course code on Windows'
    Blocks   = @(
        @{ t = 'callout'; kind = 'idea'; title = 'What you will have at the end'; lines = @(
            'Python, VS Code, a project environment with LangChain installed, an API key, and your first model call running. It takes about **15 minutes**, and you only do it once.'
        ) }
        @{ t = 'h2'; x = 'What you need' }
        @{ t = 'bullets'; items = @(
            'A computer with Windows 10 or 11 and an internet connection. (macOS or Linux? See **Using macOS or Linux** at the end.)'
            'An account at console.anthropic.com with a few dollars of credit. This pays for the AI model calls you make during the course.'
        ) }
        @{ t = 'callout'; kind = 'tip'; title = 'How to use this guide'; lines = @(
            'Do the steps in order. Type every command in the VS Code terminal and press Enter. When a step says **Check**, do not continue until you see the expected result.'
        ) }

        # ---------------------------------------------------------- Step 1
        @{ t = 'h2'; x = 'Step 1 · Install Python' }
        @{ t = 'p'; x = 'Open a terminal (PowerShell) and run:' }
        @{ t = 'code'; label = 'Terminal (PowerShell)'; x = @'
winget install Python.Python.3.13
'@ }
        @{ t = 'p'; x = 'Or download Python from python.org/downloads. In the installer, tick **Add Python to PATH**.' }
        @{ t = 'p'; x = 'Then **close VS Code completely and open it again** (**File → Exit**, then open VS Code from the taskbar or desktop), so the terminal can find Python. Opening a new terminal tab is not enough: VS Code keeps the old settings until it restarts.' }
        @{ t = 'p'; x = 'Prefer not to restart? Run this instead. It reloads the settings in the terminal you already have open:' }
        @{ t = 'code'; label = 'Terminal (PowerShell)'; x = @'
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
'@ }
        @{ t = 'p'; x = '**Check:**' }
        @{ t = 'code'; label = 'Terminal (PowerShell)'; x = @'
python --version
'@ }
        @{ t = 'p'; x = 'You should see `Python 3.11` or newer, for example `Python 3.13.1`.' }
        @{ t = 'callout'; kind = 'warn'; title = 'It says "Python was not found"?'; lines = @(
            '**First,** restart VS Code completely or run the reload command above. This fixes it in most cases.'
            '**Still failing?** A Microsoft Store shortcut is in the way. Open Windows **Settings → Apps → Advanced app settings → App execution aliases**, turn off both **python** entries, and open a new terminal.'
        ) }
        @{ t = 'callout'; kind = 'tip'; title = 'No Windows key on your keyboard?'; lines = @(
            'Press **Ctrl + Esc** to open the Start menu, or click the **Start** icon on the taskbar.'
            'Or open Windows Settings directly from the terminal: `start ms-settings:`'
        ) }

        # ---------------------------------------------------------- Step 2
        @{ t = 'h2'; x = 'Step 2 · Install VS Code and open your course folder' }
        @{ t = 'steps'; items = @(
            'Download VS Code from code.visualstudio.com and install it.'
            'Open the **Extensions** panel (Ctrl+Shift+X), search for **Python** and install the extension from Microsoft.'
            'Create a folder for the course, for example `C:\langchain-course`.'
            'In VS Code, choose **File → Open Folder** and select that folder.'
            'Open a terminal with **Terminal → New Terminal**. Every command in this guide runs there.'
        ) }

        # ---------------------------------------------------------- Step 3
        @{ t = 'h2'; x = 'Step 3 · Create the environment and install LangChain' }
        @{ t = 'p'; x = 'A **virtual environment** (`.venv`) is a private box of Python packages just for this course. Run these three commands, one at a time (the last one installs LangChain, the Claude connection and the `.env` loader):' }
        @{ t = 'code'; label = 'Terminal (PowerShell)'; x = @'
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install langchain langchain-anthropic python-dotenv
'@ }
        @{ t = 'table'; widths = @(3400, 5626); rows = @(
            ,@('Command', 'What it does')
            ,@('`python -m venv .venv`', 'Creates the environment in a folder called `.venv`.')
            ,@('`.venv\Scripts\Activate.ps1`', 'Switches the terminal into that environment.')
            ,@('`pip install langchain langchain-anthropic python-dotenv`', 'Downloads LangChain, the Claude connection and the `.env` loader.')
        ) }
        @{ t = 'p'; x = '**Check:** you see `(.venv)` at the start of the terminal line, and `pip show langchain` shows version **1.5 or newer**. The course was recorded with 1.5.' }
        @{ t = 'callout'; kind = 'warn'; title = 'Activate.ps1 is blocked?'; lines = @(
            'Windows may refuse to run the script. Run this command once, then activate again:'
            '`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`'
        ) }

        # ---------------------------------------------------------- Step 4
        @{ t = 'h2'; x = 'Step 4 · Set your API key' }
        @{ t = 'steps'; items = @(
            'Go to console.anthropic.com and sign in.'
            'Add a few dollars of credit in **Billing**.'
            'Open **API Keys**, create a key and copy it. It starts with `sk-ant-`.'
        ) }
        @{ t = 'p'; x = 'Then run this in the terminal, with your own key:' }
        @{ t = 'code'; label = 'Terminal (PowerShell)'; x = @'
$env:ANTHROPIC_API_KEY = "sk-ant-...your key..."
'@ }
        @{ t = 'p'; x = 'This lasts until you close the terminal. To set it once for good, run `setx ANTHROPIC_API_KEY "sk-ant-...your key..."`, then close VS Code and open it again (Lecture 7).' }
        @{ t = 'callout'; kind = 'warn'; title = 'Keep your key secret'; lines = @(
            'Never put your key inside a .py file, never share it, and never post it in the Q&A. Anyone who has your key can spend your credit. If it leaks, delete it in the console and create a new one.'
        ) }

        # ---------------------------------------------------------- Step 5
        @{ t = 'h2'; x = 'Step 5 · Run your first model call' }
        @{ t = 'p'; x = 'Create a file called `hello_langchain.py` in your course folder with this code:' }
        @{ t = 'code'; label = 'hello_langchain.py'; x = @'
from langchain.chat_models import init_chat_model

model = init_chat_model("anthropic:claude-haiku-5-5")

response = model.invoke("Say hello to a new LangChain student in one sentence.")
print(response.text)
'@ }
        @{ t = 'p'; x = 'The course uses **Claude Haiku 5.5**, the cheapest Claude model: running every example in the course costs only a few cents.' }
        @{ t = 'p'; x = 'Run it:' }
        @{ t = 'code'; label = 'Terminal (PowerShell)'; x = @'
python hello_langchain.py
'@ }
        @{ t = 'p'; x = '**Check:** you see a one-sentence greeting, for example:' }
        @{ t = 'code'; label = 'Output (example)'; x = @'
Welcome to LangChain, and congratulations on taking your first steps toward
building powerful LLM applications!
'@ }
        @{ t = 'callout'; kind = 'tip'; title = 'You are ready'; lines = @(
            'If you see the greeting, your setup is complete. Download the course code from the lecture resources and try the Lecture 1 demo:'
            '`python course_code\s01_welcome\p001_structured_demo.py`'
        ) }

        # ---------------------------------------------------------- Troubleshooting
        @{ t = 'h2'; x = 'Troubleshooting' }
        @{ t = 'table'; widths = @(3600, 5426); rows = @(
            ,@('Error', 'Fix')
            ,@('`Python was not found` right after installing', 'Restart VS Code (**File → Exit**) or run the reload command from Step 1. If it still fails, turn off the App execution aliases for python (see Step 1).')
            ,@('`ModuleNotFoundError: No module named ''langchain''`', 'The environment is not active. Run `.venv\Scripts\Activate.ps1` again.')
            ,@('`No matching distribution found for langchain`', 'Your Python is too old. LangChain needs **3.11 or newer** (see Step 1).')
            ,@('`Activate.ps1 cannot be loaded`', 'Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.')
            ,@('`AnthropicConnectionError: Connection to api.anthropic.com failed: LocalProtocolError`', 'The key is not set in **this** terminal, so an empty key was sent. Repeat Step 4 in the same terminal where you run the script.')
            ,@('`AnthropicAuthenticationError: 401 invalid x-api-key`', 'The API key is wrong (a typo, or it was deleted). Create a new key and repeat Step 4.')
            ,@('A credit or billing error', 'Add credit to your Anthropic account.')
            ,@('`not_found_error` or `Unable to infer model provider`', 'Check the model string: provider, colon, model name, no spaces. Then update with `pip install -U langchain langchain-anthropic`.')
        ) }
        @{ t = 'p'; x = 'Still stuck? Post in the course **Q&A** with the full error message and the command you ran. Remove your API key from anything you paste.' }

        # ---------------------------------------------------------- Daily routine
        @{ t = 'h2'; x = 'Every time you come back to the course' }
        @{ t = 'p'; x = 'You do not need to install anything again. Just:' }
        @{ t = 'steps'; items = @(
            'Open your course folder in VS Code and open a terminal.'
            'Activate the environment: `.venv\Scripts\Activate.ps1`'
            'Set your API key (Step 4), unless you saved it with `setx`.'
            'Run the lecture file: `python <file name>.py`'
        ) }

        # ---------------------------------------------------------- macOS / Linux
        @{ t = 'h2'; x = 'Using macOS or Linux' }
        @{ t = 'p'; x = 'The steps are the same. Only these commands change (use the **Terminal** app or the VS Code terminal):' }
        @{ t = 'table'; widths = @(2600, 3213, 3213); rows = @(
            ,@('Task', 'Windows (PowerShell)', 'macOS / Linux')
            ,@('Install Python', '`winget install Python.Python.3.13`', 'macOS: `brew install python`, Linux: your package manager')
            ,@('Check Python', '`python --version`', '`python3 --version`')
            ,@('Create environment', '`python -m venv .venv`', '`python3 -m venv .venv`')
            ,@('Activate environment', '`.venv\Scripts\Activate.ps1`', '`source .venv/bin/activate`')
            ,@('Set API key', '`$env:ANTHROPIC_API_KEY = "sk-ant-..."`', '`export ANTHROPIC_API_KEY="sk-ant-..."`')
            ,@('Run a file', '`python hello_langchain.py`', '`python hello_langchain.py` (inside the environment)')
        ) }

        # ---------------------------------------------------------- Checklist
        @{ t = 'h2'; x = 'Final checklist' }
        @{ t = 'bullets'; items = @(
            '`python --version` shows 3.11 or newer.'
            'VS Code has the Python extension and your course folder is open.'
            'The terminal shows `(.venv)` at the start of the line.'
            'Your API key is set and kept secret.'
            '`python hello_langchain.py` prints a greeting.'
        ) }
    )
}

$body = [System.Text.StringBuilder]::new()
[void]$body.Append((New-Para 'Title' (Get-TitleRuns $Guide.Title)))
[void]$body.Append((New-Para 'Subtitle' (Get-Runs $Guide.Subtitle)))
$updated = (Get-Date).ToString('MMMM yyyy', [cultureinfo]'en-GB')
[void]$body.Append((New-Para 'Meta' (Get-Runs "$($Course.Title)   ·   Section 1 resource   ·   $updated")))
foreach ($b in $Guide.Blocks) { [void]$body.Append((ConvertTo-BlockXml $b)) }

Save-Docx $body.ToString() $OutFile "$($Course.Title) · Setup guide"
"Built: $OutFile"
