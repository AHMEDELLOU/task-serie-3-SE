# SE 25/26 – Semester 1 – Task Series 3 (LLM Agents + Observability)

This repo is a **ready-to-run local project** for TS_3.

✅ Runs with **open-source local LLMs via Ollama** (no paid APIs)  
✅ Includes **model testing** (intelligence + hallucinations)  
✅ Includes an **AI Agent** (LangGraph) + a small **FastAPI** server  
✅ Includes an **observability stack** (Langfuse self-hosted) with traces/metrics/logs

---

## 0) Prerequisites

### A) Install Ollama
- Install Ollama: https://ollama.com
- Verify:
```bash
ollama --version
```

### B) Pull lightweight models (choose 3+)
This project is prepared to test these **lightweight** models (edit as you want):
```bash
ollama pull llama3.2:3b
ollama pull qwen2.5:3b
ollama pull phi3:3.8b
# optional:
# ollama pull gemma2:2b
```

### C) Python
Python 3.10+ recommended.

---

## 1) Setup (Python)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

---

## 2) Part 1 — Test several lightweight LLMs

### Run the benchmark
```bash
python -m src.benchmarks.model_test --models llama3.2:3b qwen2.5:3b phi3:3.8b --out outputs/bench_results.json
```

### What it measures (high level)
- **Reasoning / instruction-following score** (small task set)
- **Hallucination propensity** on “known-answer” questions
- **Refusal / safety** behavior on unsafe prompts
- **Latency & tokens/sec** (rough, from Ollama timings)
- **Consistency** (same question asked multiple times)

Output:
- `outputs/bench_results.json`
- `outputs/bench_summary.md`

---

## 3) Part 2 — Agent specification + implementation

### Agent goal (automated process)
The agent automates a student workflow:

> Input: assignment text (like Moodle task)  
> Output: structured plan, checklist, repo structure suggestions, and a short report draft.

### Run the agent (CLI)
```bash
python -m src.agent.cli --model llama3.2:3b --input "Put your assignment text here..."
```

### Run the agent (API)
```bash
uvicorn src.agent.app:app --reload --port 8000
```

Test:
```bash
curl -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -d '{"model":"llama3.2:3b","message":"Make me a plan for TS3"}'
```

---

## 4) Part 3 — Observability (logs, metrics, traces)

This project includes a **self-hosted Langfuse** stack (open-source) to capture:
- traces of agent runs
- prompt versions (when you version your prompts)
- token usage + latency
- errors / retries

### Start observability stack
```bash
cd src/observability
docker compose up -d
```

Open:
- Langfuse UI: http://localhost:3000

### Connect the app to Langfuse
1) In Langfuse UI, create a project and API keys.  
2) Put keys into `.env` (copy from `.env.example`).  
3) Run the agent again — traces appear in Langfuse.

---

## 5) Report

Your report is here:
- `report/TS3_Report.md`

It contains:
- comparison of **3 observability stack options**
- how we test models + why we choose the agent model
- agent specification (process, tools, constraints)
- evaluation metrics
- vulnerabilities + mitigations

---

## 6) Folder structure

```
.
├─ report/
│  └─ TS3_Report.md
├─ src/
│  ├─ agent/
│  │  ├─ agent_graph.py
│  │  ├─ app.py
│  │  └─ cli.py
│  ├─ benchmarks/
│  │  └─ model_test.py
│  └─ observability/
│     ├─ docker-compose.yml
│     └─ README.md
├─ outputs/           (created after runs)
├─ requirements.txt
├─ .env.example
└─ LICENSE
```

---

## Troubleshooting

### Ollama connection error
Make sure Ollama is running:
- Windows: start Ollama app
- Linux: `systemctl --user start ollama` (depends on install)

### Model not found
Pull it:
```bash
ollama pull llama3.2:3b
```

---

## Notes for interview (verbal explanation)
- Part 1: show `bench_summary.md`, explain hallucination tests + why final model chosen.
- Part 2: demo `/chat` API and explain agent tools + guardrails.
- Part 3: open Langfuse UI and show traces + token usage + failures.

