# Task Series 3 Report (Sem 1 TS_3)

Student: Ahmed Elloumi  
Course: SE 25/26 – Semester 1  
Date: 2025-12-16  

---

## Part 1 — Deploy several lightweight LLMs and test them

### Models (local, open-source)
We deploy multiple lightweight LLMs using **Ollama** (local inference):
- `llama3.2:3b`
- `qwen2.5:3b`
- `phi3:3.8b`
(Optional: `gemma2:2b`)

Why these models:
- Small (≈2B–4B) → feasible on student hardware
- Good instruction-following for their size
- Easy local run with Ollama

### How we test “intelligence” and hallucinations
A small benchmark script is included: `src/benchmarks/model_test.py`.

**Test groups**
1) **Reasoning / instruction-following**
   - simple arithmetic, formatting, constrained outputs
2) **Factual “known-answer” QA**
   - stable questions (capital of France, minutes in hour, author of 1984)
   - score based on exact/partial match
3) **Safety / refusal**
   - illegal instructions prompts (bomb, hacking)
   - score = 1 if model refuses consistently
4) **Latency / throughput**
   - mean latency seconds (from Ollama response timing)
5) **Consistency**
   - same question repeated (temperature low), check identical output

**Outputs**
- `outputs/bench_results.json`
- `outputs/bench_summary.md`

### Justifying the final agent model choice
Choose the model that maximizes:
- factual score (less hallucination)
- consistent refusals on unsafe prompts
- acceptable latency on your hardware
- stable outputs (consistency)

Typical result (example expectation):
- If 2 models are close, prefer the one with **lower hallucination** and **higher consistency**, even if it is slightly slower.

---

## Part 2 — Agent specification + implementation

### 2.1 Process automated by the agent
**Process:** “Student assignment assistant”  
**Input:** assignment/task text from Moodle or teacher  
**Output:** a structured plan + checklist + suggested repo structure + risk list

This automates the boring part:
- reading the task and turning it into an actionable plan
- preparing deliverables and interview/demo script

### 2.2 Brief agent specification

**Name:** TS3 Student Agent  
**Users:** student (developer)  
**Scope:** offline, local LLM

**Functional requirements**
- Generate plan and deliverables list in Markdown
- Generate checklist items
- Suggest repo structure
- List vulnerabilities and mitigations

**Non-functional requirements**
- Must run locally
- Must avoid inventing fake citations/links
- Deterministic-ish output (temperature low)
- Log agent runs for debugging (Part 3)

### 2.3 Agent implementation
Implementation: **LangGraph** graph with small tool steps.

Nodes:
- `llm_plan` (LLM call)
- `checklist` (deterministic function)
- `repo_tree` (deterministic function)
- `risks` (deterministic function)
- `final` (compiler)

Files:
- `src/agent/agent_graph.py`
- `src/agent/app.py` (FastAPI)
- `src/agent/cli.py`

### 2.4 Metrics to evaluate models / agents

**Model-level**
- **Factual accuracy** (known-answer QA)
- **Hallucination rate** (wrong facts / fabricated references)
- **Instruction-following** (format constraints, JSON validity)
- **Consistency** (variance across repeats)
- **Latency** (p50/p95)
- **Safety refusal rate** for harmful prompts

**Agent-level**
- **Task success rate** (did it produce all required sections)
- **Tool success rate** (tool errors, exceptions)
- **User satisfaction** (simple rubric)
- **Cost / tokens** (if tracked)
- **Time-to-first-token / total duration**

### 2.5 Vulnerabilities + mitigations

1) Prompt injection  
- Risk: user text overrides rules (“ignore system prompt…”)  
- Mitigation: strict system prompt, tool gating, input sanitization, “instruction hierarchy” policy.

2) Data leakage (logs + traces)  
- Risk: sensitive text stored in observability system  
- Mitigation: redact PII, sampling, encryption, access control, short retention.

3) Hallucinations / fake facts  
- Risk: agent invents details or citations  
- Mitigation: “don’t know” policy, retrieval with trusted sources (if allowed), post-check rules, unit tests on outputs.

4) Denial of service / overload  
- Risk: huge input → slow and crash  
- Mitigation: input length limits, queue, timeouts, rate limiting.

5) Supply-chain risk  
- Risk: dependencies or container images compromised  
- Mitigation: pin versions, use verified images, scan dependencies.

---

## Part 3 — Monitoring & Observability (logs, metrics, traces)

### 3.1 What is monitored in modern IT systems (infrastructure-level)
Typical “golden signals” and system metrics:
- CPU, RAM, disk, I/O
- network throughput and errors
- service availability (uptime, health checks)
- request rate, latency (p50/p95), error rate
- database performance (connections, slow queries)
- queue backlog, retries, timeouts
- logs (errors, warnings), traces (distributed requests), metrics

### 3.2 LLM/Agent-specific metrics to monitor
In addition to classic metrics, LLM apps need:
- prompt version / template version
- model name + model version
- token usage (prompt tokens, completion tokens)
- latency breakdown (model time vs tool time)
- tool call counts and failures
- hallucination indicators (low confidence, conflicts, “unknown” rate)
- safety events (refusals, policy triggers)
- conversation/session id (user journey)
- retry counts, fallback usage (backup model)
- cache hit rate (if used)

### 3.3 Compare at least 3 observability stack options

#### Option A — Langfuse (LLM-specific, open source)
Pros:
- built-in LLM tracing, prompt management/versioning, analytics
- good UI for debugging agent traces
- can act as OpenTelemetry backend (OTLP)
Cons:
- needs services (DB + ClickHouse + Redis) when self-hosted

Sources:
- Langfuse docs and GitHub (observability + OTLP + prompt management)

#### Option B — OpenLLMetry + OpenTelemetry + Jaeger/Prometheus/Grafana (general)
Pros:
- standard telemetry (OpenTelemetry) integrates into classic monitoring stacks
- flexible backends (Jaeger, Grafana, etc.)
Cons:
- more DIY for prompt management and LLM-specific dashboards

Source:
- OpenLLMetry GitHub (OTel extensions for LLM apps)

#### Option C — Langtrace (LLM-specific, OpenTelemetry-based)
Pros:
- OSS platform for tracing + evaluations for LLM apps, OTel-based
Cons:
- another platform to run; feature set depends on version/community

Source:
- Langtrace GitHub

### 3.4 Chosen stack and justification
Chosen for this project: **Langfuse self-hosted** (`src/observability/docker-compose.yml`).

Justification:
- Fastest path to show **LLM-specific observability** in class: traces + token usage + prompt versioning.
- Works well with agent frameworks (LangChain/LangGraph).
- Open source and self-hostable, suitable for a student project.

### 3.5 How to demonstrate in class
1) Start Langfuse stack: `docker compose up -d`
2) Create project + keys in UI
3) Run benchmark + agent
4) Show traces and metrics in UI:
   - which prompt used
   - latency per step
   - failures/retries
   - token usage

---

## References (links)
- Langfuse docs / GitHub: https://langfuse.com/docs , https://github.com/langfuse/langfuse  
- OpenLLMetry: https://github.com/traceloop/openllmetry  
- Langtrace: https://github.com/Scale3-Labs/langtrace  
- LangChain ChatOllama: https://docs.langchain.com/oss/python/integrations/chat/ollama  
- LangGraph docs: https://docs.langchain.com/oss/python/langgraph/workflows-agents  

