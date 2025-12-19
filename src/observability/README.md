# Part 3 — Observability Stack (Langfuse self-host)

This folder provides a **minimal** self-hosted stack for Langfuse.

Why Langfuse:
- Tracing & debugging for LLM apps
- Prompt management/versioning
- Token + latency + cost analytics
- Works as an OpenTelemetry backend too (OTLP endpoint)

Docs:
- https://langfuse.com/docs
- https://github.com/langfuse/langfuse

## Start
```bash
docker compose up -d
```

Open:
- http://localhost:3000
