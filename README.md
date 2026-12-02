# CS471-Agent

## Run
Use python 3.12.10

```bash
py -3.12 -m venv .venv 
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
python main.py           # try: "Is this line a threat: Failed password for root"
```
From there, the agent is running and you can input an intelligence report.

To edit the LLM used:
  Change FAIR_LLM_DEMO_MODEL inside of .env.example to an LLM on hugging face.
```bash
cp .env.example .env
python main.py
```
