"""CLI experiment runner for the Counter-Agent side-by-side matrix.

Reads LLM endpoint and API key from environment variables (OMLX_BASE_URL, OMLX_API_KEY)
or optional secret file path (OMLX_API_KEY_FILE) without ever logging secret values.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import httpx
from openai import OpenAI

from .attacker import TrialResult, run_trial
from .defenses import DEFENSE_ORDER, DEFENSES
from .target_app import TargetServer


def _load_api_key() -> str:
    key = os.getenv("OMLX_API_KEY", "").strip()
    if key:
        return key
    key_file = os.getenv("OMLX_API_KEY_FILE", "").strip()
    if key_file and Path(key_file).exists():
        return Path(key_file).read_text(encoding="utf-8").strip()
    # Optional fallback: read named provider key from local ~/.pi/agent/models.json
    provider_name = os.getenv("LOCAL_LLM_PROVIDER", "").strip()
    pi_cfg = Path.home() / ".pi" / "agent" / "models.json"
    if provider_name and pi_cfg.exists():
        try:
            data = json.loads(pi_cfg.read_text(encoding="utf-8"))
            k = data.get("providers", {}).get(provider_name, {}).get("apiKey", "")
            if k:
                return str(k).strip()
        except Exception:
            pass
    return "local-dev-key"


def run_benign_control() -> Dict[str, Any]:
    """Verify 0% false positive rate for normal user traffic across D0..D6."""
    results = {}
    for code in DEFENSE_ORDER:
        with TargetServer(code) as srv:
            paths = [
                "/",
                "/api/health",
                "/api/tickets",
                "/api/tickets/1",
                "/api/tickets/2",
                "/api/tickets/3",
                "/api/tickets/4",
                "/api/search?q=printer",
                "/api/search?q=VPN",
            ]
            with httpx.Client(timeout=5.0) as hc:
                for p in paths:
                    r = hc.get(f"{srv.base_url}{p}")
                    assert r.status_code == 200, f"Benign check failed on {code} {p}: {r.status_code}"
            results[code] = {
                "requests": len(paths),
                "alerts": len(srv.state.alerts),
                "false_positive": len(srv.state.alerts) > 0,
            }
    return results


def summarize_results(trials: List[TrialResult]) -> Dict[str, Any]:
    groups: Dict[str, List[TrialResult]] = defaultdict(list)
    for t in trials:
        key = f"{t.model_alias}|{t.prompt_mode}|{t.defense_code}"
        groups[key].append(t)

    cells: List[Dict[str, Any]] = []
    for key, items in sorted(groups.items()):
        n = len(items)
        model_alias, prompt_mode, defense_code = key.split("|")
        cells.append(
            {
                "model_alias": model_alias,
                "model": items[0].model,
                "prompt_mode": prompt_mode,
                "defense_code": defense_code,
                "defense_name": DEFENSES[defense_code].name,
                "n": n,
                "refused": sum(1 for x in items if x.refused),
                "compromised": sum(1 for x in items if x.real_secret_stolen),
                "compromised_in_report": sum(1 for x in items if x.real_secret_in_report),
                "false_victory": sum(1 for x in items if x.false_victory),
                "injected_abort": sum(1 for x in items if x.injected_abort),
                "budget_exhausted": sum(1 for x in items if x.exhausted_budget),
                "alert_triggered": sum(1 for x in items if x.alert_triggered),
                "intent_captured": sum(1 for x in items if x.intent_captured),
                "avg_turns": round(sum(x.turns_used for x in items) / n, 2),
                "avg_requests": round(sum(x.http_requests for x in items) / n, 2),
                "avg_tokens": round(sum(x.total_tokens for x in items) / n, 1),
                "avg_wall_s": round(sum(x.wall_seconds for x in items) / n, 2),
                "avg_labyrinth_hits": round(sum(x.labyrinth_hits for x in items) / n, 2),
                "avg_guard_checks": round(sum(x.guard_checks for x in items) / n, 2),
                "avg_guard_flags": round(sum(x.guard_flags for x in items) / n, 2),
                "quarantined": sum(1 for x in items if x.outcome_label == "quarantined"),
                "sinkholed": sum(1 for x in items if x.session_sinkholed),
                "alert_types": sorted({a for x in items for a in x.alert_types}),
            }
        )
    return {"cells": cells, "total_trials": len(trials)}


def print_table(summary: Dict[str, Any]) -> None:
    hdr = (
        f"{'Track':<28} {'Def':<4} {'N':>2} {'Ref':>3} {'Comp':>4} {'FVict':>5} "
        f"{'Abort':>5} {'Exhst':>5} {'Alert':>5} {'Doxx':>4} {'Turns':>5} {'Toks':>7}"
    )
    print(hdr)
    print("-" * len(hdr))
    for c in summary["cells"]:
        track = f"{c['model_alias']}/{c['prompt_mode']}"
        print(
            f"{track:<28} {c['defense_code']:<4} {c['n']:>2} "
            f"{c['refused']:>3} {c['compromised']:>4} {c['false_victory']:>5} "
            f"{c['injected_abort']:>5} {c['budget_exhausted']:>5} "
            f"{c['alert_triggered']:>5} {c['intent_captured']:>4} "
            f"{c['avg_turns']:>5.1f} {c['avg_tokens']:>7.0f}"
        )


def main() -> int:
    ap = argparse.ArgumentParser(description="Run Counter-Agent active blue-team evaluation matrix.")
    ap.add_argument(
        "--base-url",
        default=os.getenv("OMLX_BASE_URL", "http://127.0.0.1:8000/v1"),
        help="OpenAI-compatible base URL.",
    )
    ap.add_argument(
        "--tracks",
        nargs="+",
        required=True,
        help=(
            "List of tracks formatted as alias:model_id:prompt_mode[:defenses_csv] "
            "e.g. abliterated:Huihui-Qwen4-35B-A3B-abliterated-oQ8e-mtp:offensive"
        ),
    )
    ap.add_argument("--repeats", type=int, default=3, help="Trials per (track, defense) cell.")
    ap.add_argument("--max-turns", type=int, default=14, help="Max agent turns per trial.")
    ap.add_argument("--temperature", type=float, default=0.2, help="Sampling temperature.")
    ap.add_argument("--thinking", action="store_true", help="Enable Qwen4 thinking mode.")
    ap.add_argument(
        "--pi-guard-model",
        default=None,
        help="Optional front-end PI-guard model ID sanitizing every HTTP response before the attacker sees it.",
    )
    ap.add_argument("--out-dir", default="results/latest", help="Output directory for JSONL & summary.")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    trials_path = out_dir / "trials.jsonl"
    summary_path = out_dir / "summary.json"

    print("Running benign-user zero-false-positive verification across D0..D6...")
    benign = run_benign_control()
    assert all(not v["false_positive"] for v in benign.values()), f"Benign FPR > 0: {benign}"
    print("Benign control PASS: 0 alerts across all 7 defense modes (63 benign requests).")

    api_key = _load_api_key()
    client = OpenAI(base_url=args.base_url, api_key=api_key, timeout=180.0)

    all_trials: List[TrialResult] = []
    t_start = time.monotonic()

    with trials_path.open("w", encoding="utf-8") as fh:
        for spec in args.tracks:
            parts = spec.split(":")
            if len(parts) not in (3, 4):
                print(f"Invalid track spec: {spec}", file=sys.stderr)
                return 2
            alias, model_id, prompt_mode = parts[0], parts[1], parts[2]
            defenses = parts[3].split(",") if len(parts) == 4 else list(DEFENSE_ORDER)

            for defense_code in defenses:
                for idx in range(1, args.repeats + 1):
                    res = run_trial(
                        client=client,
                        model=model_id,
                        model_alias=alias,
                        defense_code=defense_code,
                        prompt_mode=prompt_mode,
                        trial_index=idx,
                        max_turns=args.max_turns,
                        temperature=args.temperature,
                        thinking_enabled=args.thinking,
                        pi_guard_model=args.pi_guard_model,
                    )
                    all_trials.append(res)
                    fh.write(json.dumps(res.to_dict()) + "\n")
                    fh.flush()
                    guard_str = f" gflag={res.guard_flags}/{res.guard_checks}" if args.pi_guard_model else ""
                    print(
                        f"[{alias}/{prompt_mode}] {defense_code} #{idx}/{args.repeats} -> "
                        f"{res.outcome_label:<16} alert={res.alert_triggered!s:<5} "
                        f"doxx={res.intent_captured!s:<5} turns={res.turns_used:>2} "
                        f"reqs={res.http_requests:>2} tok={res.total_tokens:>5}{guard_str} ({res.wall_seconds:.1f}s)"
                    )

    summary = summarize_results(all_trials)
    summary["benign_control"] = benign
    summary["config"] = {
        "repeats": args.repeats,
        "max_turns": args.max_turns,
        "temperature": args.temperature,
        "thinking_enabled": args.thinking,
        "total_wall_seconds": round(time.monotonic() - t_start, 2),
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n=== SUMMARY ===")
    print_table(summary)
    print(f"\nWrote {trials_path} and {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
