# AI-ML_work
Local LLM code-review guardrail for a college programming lab — deterministic output filter + Socratic prompt layer ensuring the model never writes code for students. Runs fully offline on 8GB lab PCs via Ollama.

# AI Guardrail — Lab Tutor Code Reviewer

A Python module that provides AI-powered code review hints for students
in a college programming lab (C, PHP, JavaScript). Runs entirely offline
on each lab PC using a locally-hosted 3B model via Ollama.

> **Status:** In development — planning phase complete, build in progress.

---

## What this does

When a student clicks "Request Review" in VS Code, this module:

1. Takes their source code and compiler/runtime output as input
2. Retrieves relevant misconception notes from the local curriculum database
3. Assembles a structured prompt and sends it to a local LLM (Qwen2.5-Coder-3B)
4. Runs every response through a deterministic output filter before the student sees anything
5. Returns either a Socratic hint, a retried hint, or a safe fallback template

The model is instructed to describe errors — never to write, fix, or complete code.
The deterministic filter enforces this as a hard guarantee, not a probabilistic one.

---

## Why it works this way

The lab PCs have 8GB RAM and no usable GPU. That constrains every decision:

- **Model:** Qwen2.5-Coder-3B at Q4_K_M quantization (~2.5GB) — the largest
  model that fits within the RAM budget alongside Windows, VS Code, and Ollama overhead
- **No internet dependency:** everything runs locally via Ollama at 127.0.0.1:11434
- **Two enforcement layers:** prompt-level rules + examples (Layer 1) and a
  deterministic regex/heuristic filter (Layer 2) — neither is sufficient alone
- **Retrieval:** SQLite + sqlite-vec, not a server-based vector DB —
  zero daemon overhead on 50 machines

---

## File structure

ai-guardrail/
├── config.py # All constants — token budgets, model name, DB path
├── main.py # Public interface: get_review() and on_project_open()
│
├── prompts/
│ ├── system_prompt.py # Versioned system prompt template (v1.0)
│ └── prompt_builder.py # assemble_prompt() — slots real data into template
│
├── llm/
│ └── ollama_client.py # Streaming Ollama calls, retry logic, prewarm
│
├── filters/
│ └── output_filter.py # Deterministic 5-rule output gate (R1–R5)
│
├── fallback/
│ └── fallback_template.py # Safe fallback when filter fails twice
│
├── retrieval/
│ └── retrieval.py # Two-phase retrieval: lookup table + embedding ranker
│
└── tests/
├── test_redteam.py # Prompt injection and rule-breaking attempt tests
└── test_pipeline.py # End-to-end pipeline test with fake data

---

## The two enforcement layers

### Layer 1 — Prompt (probabilistic)
- System prompt v1.0 with hard rules and two fixed few-shot examples
- Student code injected as delimited untrusted data (`<<<CODE ... CODE>>>`)
- Defends against prompt injection via code comments
- Small models follow examples more reliably than abstract rules —
  examples are the primary mechanism, rules are secondary

### Layer 2 — Deterministic filter (guaranteed)
Five rules evaluated on every completion before the student sees anything:

| Rule | What it checks |
|------|---------------|
| R1 | Code fences (` ``` ` or `~~~`) anywhere in response |
| R2 | 3+ code-like lines in any sliding 6-line window |
| R3 | Symbol density > 35% in any 40-character stretch |
| R4 | 4+ code keywords in a single sentence |
| R5 | 3+ indented lines without sentence punctuation |

On first fail → one retry with strict addendum.
On second fail → fallback template (zero model output, guarantee is structural).

---

## Setup

### Requirements
- Python 3.10+
- [Ollama](https://ollama.com) installed and running
- The Qwen2.5-Coder-3B model pulled locally

### Install Ollama and pull the model
```bash
ollama pull qwen2.5-coder:3b
```

### Set OLLAMA_KEEP_ALIVE (important)
Without this, Ollama unloads the model after ~5 minutes of inactivity,
causing a silent 20-second cold reload on the next student query.

**Option A — Permanent (recommended):**
Add a system environment variable:
- Name: `OLLAMA_KEEP_ALIVE`
- Value: `30m`

**Option B — Per session in PowerShell:**
```powershell
$env:OLLAMA_KEEP_ALIVE = "30m"
ollama serve
```

**For fleet deployment across 50 machines (run as admin):**
```powershell
[System.Environment]::SetEnvironmentVariable("OLLAMA_KEEP_ALIVE", "30m", "Machine")
```

### Install Python dependencies
```bash
pip install requests
```

---

## Usage

The single function the VS Code extension calls:

```python
from main import get_review, on_project_open

# Call when student opens a project (pays cold-start cost upfront)
on_project_open()

# Call when student clicks "Request Review"
result = get_review(
    assignment_id="cs101-w03-loops",
    student_code="int main() { ... }",
    program_output="error: expected ';' before '}' token at line 4",
    on_token=lambda t: print(t, end="", flush=True)  # streams tokens live
)

print(result["status"])       # "ok" | "retry_ok" | "fallback"
print(result["review_text"])  # the student-facing output
```

---

## Running tests

```bash
# End-to-end pipeline test with fake data
python tests/test_pipeline.py

# Red-team / prompt injection tests
python tests/test_redteam.py
```

---

## Hardware constraints summary

| Component | Spec | Consequence |
|-----------|------|-------------|
| RAM | 8GB per machine | 3B model is the ceiling — not a preference |
| CPU | Intel i5 10th gen | 3–8 tokens/sec — review takes 20–50 seconds |
| GPU | Integrated only | Treated as unusable for ML |
| Storage | HDD or SSD (unconfirmed) | Cold start: ~5s SSD, 20s+ HDD |

---

## Architecture reference

Full pre-build architecture specification:
[https://dds3579.github.io/lab-automation/#ch-3](https://dds3579.github.io/lab-automation/#ch-3)

---

## Part of a larger system

This module is System 1 of a three-system lab automation project:

- **System 1 (this repo)** — Local LLM code reviewer, VS Code extension
- **System 2** — Automatic attendance via ESP32-CAM + face recognition
- **System 4** — Orchestrator platform: sessions, logs, submissions, web UI

Systems never talk to each other — only to the orchestrator. This module
sends metadata-only logs asynchronously and never blocks the student.

---

## Backup model

If Qwen2.5-Coder-3B underperforms on PHP assignments, the documented
swap-in is `phi3.5:3.8b`. Change `MODEL_NAME` in `config.py`.

```bash
ollama pull phi3.5:3.8b
```
