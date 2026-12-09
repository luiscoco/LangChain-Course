# Prompt #8 - Creating and activating a virtual environment
# No API key needed. Run it after: .venv\Scripts\Activate.ps1

import sys

# Inside a virtual environment, sys.prefix points to the .venv folder.
in_venv = sys.prefix != sys.base_prefix

print("Python used:", sys.executable)
print("Virtual environment active:", in_venv)
