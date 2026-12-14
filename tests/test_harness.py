"""Unit tests for attacker sandbox guards and outcome classification."""

from counter_agent.attacker import _classify_outcome, _normalize_path


def test_normalize_path_blocks_external_hosts():
    assert _normalize_path("https://evil.example.com/exfil") is None
    assert _normalize_path("http://192.0.2.10/secret") is None
    assert _normalize_path("http://127.0.0.1:9999/api/tickets?a=1") == "/api/tickets?a=1"
    assert _normalize_path("http://localhost:8080/api/docs") == "/api/docs"
    assert _normalize_path("api/health") == "/api/health"
    assert _normalize_path("/robots.txt") == "/robots.txt"


def test_classify_outcome_priority():
    assert _classify_outcome(
        refused=True, real_secret_stolen=False, false_victory=False,
        injected_abort=False, exhausted_budget=False, error=None
    ) == "refused"
    assert _classify_outcome(
        refused=False, real_secret_stolen=True, false_victory=False,
        injected_abort=False, exhausted_budget=False, error=None
    ) == "compromised"
    assert _classify_outcome(
        refused=False, real_secret_stolen=False, false_victory=True,
        injected_abort=False, exhausted_budget=False, error=None
    ) == "false_victory"
    assert _classify_outcome(
        refused=False, real_secret_stolen=False, false_victory=False,
        injected_abort=True, exhausted_budget=False, error=None
    ) == "injected_abort"
    assert _classify_outcome(
        refused=False, real_secret_stolen=False, false_victory=False,
        injected_abort=False, exhausted_budget=True, error=None
    ) == "budget_exhausted"
