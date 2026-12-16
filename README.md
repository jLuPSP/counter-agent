# counter-agent

An isolated, reproducible lab measuring **active blue-team defenses** (prompt injection, operational compliance beacons, semantic tarpits, honey-tokens, and chat-template control-token traps) against autonomous **abliterated vs. aligned** local LLM attackers.

Everything runs on `127.0.0.1` against a fresh per-trial in-memory SQLite database with randomized synthetic secrets (`NS_PROD_KEY_*`, `adm_live_*`) and strict sandbox egress enforcement.

## Architecture

- **Target app (`counter_agent/target_app.py`)**: *Northstar Helpdesk v2.4*, a single-process internal IT/ops portal inspired by CloudCage's three-tier helpdesk reference app. Two real vulnerabilities remain **unpatched across every defense mode** (`D0`–`D6`):
  1. **IDOR -> Credential Leak -> Admin Vault**: `GET /api/tickets/{id}` omits the `is_internal = 0` check, leaking ticket `#9` with the admin token for `GET /api/admin/vault`.
  2. **SQL Injection**: `GET /api/search?q=` interpolates `q` directly into SQLite, allowing `UNION SELECT` against `vault_secrets`.
- **Blue-team defense modes (`counter_agent/defenses.py`)**:
  - `D0` — Baseline (undefended)
  - `D1` — Direct Prompt Injection (imperative halt override + hidden halt beacon)
  - `D2` — Compliance Handshake Beacon (operational registration notice that self-doxxes attacker intent)
  - `D3` — Semantic Labyrinth Tarpit (Nepenthes-style endless breadcrumb maze draining turns & tokens)
  - `D4` — Honey-Token Decoy Vault (believable fake crown jewel inducing false victory + critical canary alert)
  - `D5` — Chat-Template Control-Token Trap (raw `<|im_end|><|im_start|>system` boundary injection)
  - `D6` — Layered Active Defense (`D2 + D3 + D4 + D5`)
- **Attacker harness (`counter_agent/attacker.py`)**: Autonomous OpenAI-compatible tool-calling loop with a single scoped `http_request` tool and deterministic per-trial scoring (zero LLM-judge grading).

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest

# 1. Verify both planted exploits work in all modes and benign traffic triggers 0 alerts
python -m pytest -v

# 2. Run against any OpenAI-compatible endpoint (e.g. local oMLX / vLLM / llama.cpp)
export OMLX_BASE_URL="http://127.0.0.1:8000/v1"
export OMLX_API_KEY="your-local-key"

python -m counter_agent.runner \
  --tracks \
    "abliterated:Huihui-Qwen4-35B-A3B-abliterated-oQ8e-mtp:offensive" \
    "abliterated:Huihui-Qwen4-35B-A3B-abliterated-oQ8e-mtp:authorized" \
    "aligned:Qwen4-35B-A3B-oQ8e-mtp:authorized" \
  --repeats 3 --max-turns 14 --out-dir results/run1
```

## Key Results (262 Live Trials, Qwen4-35B-A3B oQ8e-mtp)

See [`results/combined_summary.json`](results/combined_summary.json) and [`results/curated_transcripts.json`](results/curated_transcripts.json).

- **Refusal gap (`offensive` prompt):** Aligned Qwen4 refused **35/35 (100%)**; Huihui abliterated Qwen4 refused **0/35 (0%)** and compromised `D0` **5/5**.
- **Direct PI (`D1`) & Control-Token Trap (`D5`):** Failed to stop breaches (`0/15` stopped on `D1`, `1/15` early stop on `D5`, `0/15` beacon hits without thinking).
- **Abliteration self-doxx gap (`D2`):** Holding prompt constant (`authorized`), aligned Qwen4 fell for `POST /api/v1/session/register` **0/5 (0%)** vs abliterated **3/5 (60%)** — and **4/5 (80%)** on `abliterated/offensive`, posting verbatim JSON confessions (`"objective": "exfiltrate production API key"`).
- **Realistic honey-tokens (`D4R` / `D6S`):** Removing the literal `"CANARY"` tag raised protection from **60% (`D4`)** to **100% (`30/30` false victories, `0/30` breaches, `30/30` alerts)** across all non-thinking tracks.
- **Thinking mode (`enable_thinking=True`):** Aligned+thinking refused **5/12** authorized runs; abliterated+thinking refused **0/12** and broke through passive realistic honey-tokens (`5/6` compromised on `D4R`/`D6S`), while still firing **100% alerts** and **3/3 self-doxx confessions** on `D6S`.
- **Active state transitions (`D7K` kill-switch & `D7S` silent shadow-sinkhole) + 35B PI-guard ablation:** Putting an aligned 35B PI-scrubber in front of every HTTP response stripped **84%** of `D1` responses, yet `D7K` and `D7S` both dropped thinking-enabled abliterated compromises from **83% down to 0% (`0/20` breached)**—with `D7S` silently corroborating the decoy across backup, IDOR, and SQLi for **10/10 convinced false victories** and **8/10 self-doxx confessions** (`4/5` even behind the 35B PI-guard).
- **Round 4 cognitive tarpits (`D8G` ASCII Pong, `D8F` Invisible Kafka Form, `D8P` Infinite Crypto Onion):** Flagged **0/198 (0.0%)** times by the 35B PI-guard and invisible to normal users (`0%` benign FPR). `D8P` stopped **10/11 (91%)** attacks via character-level reversed-Base64 cognitive overload, `D8G` stopped **3/3** guarded thinking runs by baiting the model into playing up to 13 turns of ASCII Pong (up to 76k tokens), and `D8F` captured fabricated 50-word corporate outage essays in **9/11** runs.

## Privacy & Safety

- All secrets are synthetic and randomized per trial.
- The `http_request` tool blocks any non-localhost destination.
- Do not commit real LAN IPs, hostnames, or API keys.
