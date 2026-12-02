# CS471-Agent

## What is this
IntelAIgence is an intelligence analysis agent made to take intelligence reports and provide an analysis of them.

## Run
Use python 3.12.10

```bash
py -3.12 -m venv .venv 
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
python main.py
```
From there, the agent is running and you can input an intelligence report.

To edit the LLM used:
  Change FAIR_LLM_DEMO_MODEL inside of .env to an LLM on hugging face.

