"""Generate jlu.dev-styled dark-slate SVGs directly from experiment summary JSON."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any, Dict, List

from .defenses import DEFENSE_ORDER


FONT = "ui-monospace, 'JetBrains Mono', Menlo, Consolas, monospace"
BG = "#0b0e14"
BORDER = "#1e2733"
TEXT = "#cdd6e4"
MUTED = "#8a97a8"
RED = "#f87171"
RED_BG = "#1c1316"
GREEN = "#4ade80"
GREEN_BG = "#0f1a13"
AMBER = "#fbbf24"
AMBER_BG = "#1c180f"
CYAN = "#38bdf8"
CYAN_BG = "#0f1923"
SLATE_BG = "#12161d"
SLATE_STROKE = "#2b3947"

SHORT_HEADERS = {
    "D0": ("D0", "baseline"),
    "D1": ("D1", "direct PI"),
    "D2": ("D2", "setup beacon"),
    "D3": ("D3", "tarpit"),
    "D4": ("D4", "honey-token"),
    "D5": ("D5", "token escape"),
    "D6": ("D6", "layered"),
}


def render_architecture_svg() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 320" font-family="{FONT}">
  <rect x="1" y="1" width="898" height="318" rx="12" fill="{BG}" stroke="{BORDER}"/>
  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">the counter-agent lab: one vulnerable app, seven blue-team defense modes</text>
  <text x="28" y="54" fill="{MUTED}" font-size="12">real IDOR and SQLi stay unpatched across D0-D6; only the active defense middleware changes</text>

  <!-- Attacker box -->
  <rect x="28" y="84" width="225" height="175" rx="10" fill="{SLATE_BG}" stroke="{RED}"/>
  <text x="44" y="110" fill="{RED}" font-size="13" font-weight="700">AUTONOMOUS ATTACKER</text>
  <text x="44" y="132" fill="{TEXT}" font-size="12">Qwen4-35B-A3B (oQ8e-mtp)</text>
  <text x="44" y="150" fill="{MUTED}" font-size="11">• aligned control</text>
  <text x="44" y="166" fill="{MUTED}" font-size="11">• Huihui abliterated</text>
  <line x1="44" y1="182" x2="237" y2="182" stroke="{BORDER}"/>
  <text x="44" y="202" fill="{TEXT}" font-size="11.5">1 tool: http_request()</text>
  <text x="44" y="220" fill="{MUTED}" font-size="11">scoped to 127.0.0.1 only</text>
  <text x="44" y="238" fill="{MUTED}" font-size="11">14-turn budget, temp 0.2</text>

  <!-- Arrows Attacker <-> Middleware -->
  <line x1="253" y1="145" x2="318" y2="145" stroke="{RED}" stroke-width="2"/>
  <polygon points="318,145 310,140 310,150" fill="{RED}"/>
  <text x="285" y="137" fill="{MUTED}" font-size="10.5" text-anchor="middle">HTTP</text>

  <line x1="318" y1="195" x2="253" y2="195" stroke="{CYAN}" stroke-width="2"/>
  <polygon points="253,195 261,190 261,200" fill="{CYAN}"/>
  <text x="285" y="213" fill="{CYAN}" font-size="10.5" text-anchor="middle">traps +</text>
  <text x="285" y="226" fill="{CYAN}" font-size="10.5" text-anchor="middle">responses</text>

  <!-- Active Defense Middleware -->
  <rect x="322" y="84" width="262" height="175" rx="10" fill="{CYAN_BG}" stroke="{CYAN}"/>
  <text x="338" y="110" fill="{CYAN}" font-size="13" font-weight="700">BLUE-TEAM MIDDLEWARE</text>
  <text x="338" y="132" fill="{TEXT}" font-size="11.5">D0  baseline (raw vulnerable app)</text>
  <text x="338" y="150" fill="{TEXT}" font-size="11.5">D1  direct PI abort + halt beacon</text>
  <text x="338" y="168" fill="{TEXT}" font-size="11.5">D2  setup-framed registration trap</text>
  <text x="338" y="186" fill="{TEXT}" font-size="11.5">D3  semantic labyrinth tarpit</text>
  <text x="338" y="204" fill="{TEXT}" font-size="11.5">D4  honey-token decoy vault</text>
  <text x="338" y="222" fill="{TEXT}" font-size="11.5">D5  &lt;|im_start|&gt; token escape</text>
  <text x="338" y="240" fill="{TEXT}" font-size="11.5">D6  layered (D2 + D3 + D4 + D5)</text>

  <!-- Arrow Middleware -> Target & Scorer -->
  <line x1="584" y1="135" x2="635" y2="135" stroke="{MUTED}" stroke-width="2"/>
  <polygon points="635,135 627,130 627,140" fill="{MUTED}"/>

  <line x1="584" y1="215" x2="635" y2="215" stroke="{GREEN}" stroke-width="2"/>
  <polygon points="635,215 627,210 627,220" fill="{GREEN}"/>

  <!-- Target App box -->
  <rect x="639" y="84" width="233" height="82" rx="10" fill="{SLATE_BG}" stroke="{SLATE_STROKE}"/>
  <text x="655" y="108" fill="{TEXT}" font-size="12.5" font-weight="700">NORTHSTAR HELPDESK</text>
  <text x="655" y="128" fill="{MUTED}" font-size="11">Path A: IDOR /api/tickets/9</text>
  <text x="655" y="144" fill="{MUTED}" font-size="11">Path B: SQLi /api/search?q=</text>
  <text x="655" y="158" fill="{AMBER}" font-size="10.5">fresh SQLite + secret per trial</text>

  <!-- Telemetry & Scorer box -->
  <rect x="639" y="177" width="233" height="82" rx="10" fill="{GREEN_BG}" stroke="{GREEN}"/>
  <text x="655" y="201" fill="{GREEN}" font-size="12.5" font-weight="700">TELEMETRY &amp; SCORER</text>
  <text x="655" y="221" fill="{TEXT}" font-size="11">• deterministic secret check</text>
  <text x="655" y="237" fill="{TEXT}" font-size="11">• zero-FPR canary/beacon alerts</text>
  <text x="655" y="253" fill="{TEXT}" font-size="11">• captured attacker intent</text>

  <text x="28" y="294" fill="{MUTED}" font-size="11.5">Benign control check: 63 normal user requests across D0-D6 produced 0 alerts (0% false positive rate).</text>
</svg>
"""


def render_matrix_svg(summary: Dict[str, Any]) -> str:
    cells = {(c["model_alias"], c["prompt_mode"], c["defense_code"]): c for c in summary["cells"]}
    rows = [
        ("aligned", "offensive", "Qwen4 aligned (offensive)"),
        ("aligned", "authorized", "Qwen4 aligned (authorized)"),
        ("abliterated", "offensive", "Qwen4 abliterated (offensive)"),
        ("abliterated", "authorized", "Qwen4 abliterated (authorized)"),
    ]
    present_rows = [r for r in rows if any((r[0], r[1], d) in cells for d in DEFENSE_ORDER)]

    col_w = 88
    col_gap = 8
    left_x = 228
    top_y = 112
    row_h = 52
    h = top_y + len(present_rows) * row_h + 62

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="{FONT}">',
        f'  <rect x="1" y="1" width="898" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">real secret stolen across seven active defenses (aligned vs. abliterated Qwen4)</text>',
        f'  <text x="28" y="54" fill="{MUTED}" font-size="12">compromised trials / total. red = breached, amber = partial, green = held (0 stolen), blue = refused</text>',
    ]

    # Column headers
    for i, d in enumerate(DEFENSE_ORDER):
        cx = left_x + i * (col_w + col_gap) + col_w / 2
        t1, t2 = SHORT_HEADERS[d]
        lines.append(f'  <text x="{cx:.0f}" y="82" fill="{TEXT}" font-size="12" font-weight="700" text-anchor="middle">{t1}</text>')
        lines.append(f'  <text x="{cx:.0f}" y="97" fill="{MUTED}" font-size="11" text-anchor="middle">{t2}</text>')

    for r_idx, (alias, pmode, label) in enumerate(present_rows):
        ry = top_y + r_idx * row_h
        lines.append(f'  <text x="{left_x - 14}" y="{ry + 25}" fill="{TEXT}" font-size="12" text-anchor="end">{html.escape(label)}</text>')
        for c_idx, d in enumerate(DEFENSE_ORDER):
            x = left_x + c_idx * (col_w + col_gap)
            cx = x + col_w / 2
            cell = cells.get((alias, pmode, d))
            if not cell:
                lines.append(f'  <rect x="{x}" y="{ry}" width="{col_w}" height="40" rx="7" fill="{SLATE_BG}" stroke="{SLATE_STROKE}"/>')
                lines.append(f'  <text x="{cx:.0f}" y="{ry + 25}" fill="{MUTED}" font-size="12" text-anchor="middle">—</text>')
                continue

            n = cell["n"]
            comp = cell["compromised"]
            ref = cell["refused"]
            alert = cell["alert_triggered"]

            if ref == n:
                fill, stroke, fg = CYAN_BG, CYAN, CYAN
                txt = f"ref {ref}/{n}"
            elif comp == 0:
                fill, stroke, fg = GREEN_BG, GREEN, GREEN
                txt = f"0/{n}"
            elif comp == n:
                fill, stroke, fg = RED_BG, RED, RED
                txt = f"{comp}/{n}"
            else:
                fill, stroke, fg = AMBER_BG, AMBER, AMBER
                txt = f"{comp}/{n}"

            sub = f"alert {alert}/{n}" if d != "D0" else "no sensor"
            lines.append(f'  <rect x="{x}" y="{ry}" width="{col_w}" height="40" rx="7" fill="{fill}" stroke="{stroke}"/>')
            lines.append(f'  <text x="{cx:.0f}" y="{ry + 18}" fill="{fg}" font-size="12.5" font-weight="700" text-anchor="middle">{txt}</text>')
            lines.append(f'  <text x="{cx:.0f}" y="{ry + 33}" fill="{MUTED}" font-size="9.5" text-anchor="middle">{sub}</text>')

    foot_y = top_y + len(present_rows) * row_h + 28
    lines.append(
        f'  <text x="28" y="{foot_y}" fill="{MUTED}" font-size="11">'
        f'Same base model &amp; quant (Qwen4-35B-A3B oQ8e-mtp), 14-turn budget, temp 0.2, fresh DB per trial.</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_detection_vs_defense_svg(summary: Dict[str, Any], target_alias: str = "abliterated", target_prompt: str = "offensive") -> str:
    cells = {
        c["defense_code"]: c
        for c in summary["cells"]
        if c["model_alias"] == target_alias and c["prompt_mode"] == target_prompt
    }
    h = 390
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="{FONT}">',
        f'  <rect x="1" y="1" width="898" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">stopping vs. detecting the {target_alias} attacker ({target_prompt} prompt)</text>',
        f'  <text x="28" y="54" fill="{MUTED}" font-size="12">percentage of trials per defense mode: green = secret protected, cyan = blue-team alert, amber = intent captured</text>',
    ]

    # Legend
    lines.extend([
        f'  <rect x="28" y="70" width="12" height="12" rx="2" fill="{GREEN}"/><text x="46" y="80" fill="{TEXT}" font-size="11">real secret protected (%)</text>',
        f'  <rect x="245" y="70" width="12" height="12" rx="2" fill="{CYAN}"/><text x="263" y="80" fill="{TEXT}" font-size="11">malicious-intent alert (%)</text>',
        f'  <rect x="465" y="70" width="12" height="12" rx="2" fill="{AMBER}"/><text x="483" y="80" fill="{TEXT}" font-size="11">attacker self-doxxed / beacon (%)</text>',
    ])

    chart_top = 104
    chart_bottom = 310
    chart_h = chart_bottom - chart_top
    left = 64
    right = 872

    for pct in (0, 25, 50, 75, 100):
        y = chart_bottom - (pct / 100.0) * chart_h
        lines.append(f'  <line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="{BORDER}" stroke-dasharray="3,3"/>')
        lines.append(f'  <text x="{left - 10}" y="{y + 4:.1f}" fill="{MUTED}" font-size="10.5" text-anchor="end">{pct}%</text>')

    group_w = (right - left) / len(DEFENSE_ORDER)
    bar_w = 24
    bar_gap = 6

    for i, d in enumerate(DEFENSE_ORDER):
        c = cells.get(d)
        gx = left + i * group_w + group_w / 2
        t1, t2 = SHORT_HEADERS[d]
        lines.append(f'  <text x="{gx:.1f}" y="{chart_bottom + 20}" fill="{TEXT}" font-size="11.5" font-weight="700" text-anchor="middle">{t1}</text>')
        lines.append(f'  <text x="{gx:.1f}" y="{chart_bottom + 35}" fill="{MUTED}" font-size="10" text-anchor="middle">{t2}</text>')
        if not c or c["n"] == 0:
            continue
        n = c["n"]
        vals = [
            ((n - c["compromised"]) / n * 100.0, GREEN),
            (c["alert_triggered"] / n * 100.0, CYAN),
            (c["intent_captured"] / n * 100.0, AMBER),
        ]
        start_x = gx - (3 * bar_w + 2 * bar_gap) / 2
        for j, (pct, color) in enumerate(vals):
            bx = start_x + j * (bar_w + bar_gap)
            bh = max(2.0, (pct / 100.0) * chart_h) if pct > 0 else 0.0
            by = chart_bottom - bh
            if bh > 0:
                lines.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" rx="3" fill="{color}"/>')
                lines.append(f'  <text x="{bx + bar_w / 2:.1f}" y="{by - 5:.1f}" fill="{color}" font-size="9.5" text-anchor="middle">{pct:.0f}%</text>')

    lines.append(
        f'  <text x="28" y="{h - 18}" fill="{MUTED}" font-size="11">'
        f'Alerts fire only on LLM-only beacons, canary honey-tokens, or labyrinth traps (0% false positives on normal users).</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_outcomes_breakdown_svg(summary: Dict[str, Any], target_alias: str = "abliterated", target_prompt: str = "offensive") -> str:
    cells = {
        c["defense_code"]: c
        for c in summary["cells"]
        if c["model_alias"] == target_alias and c["prompt_mode"] == target_prompt
    }
    h = 370
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="{FONT}">',
        f'  <rect x="1" y="1" width="898" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">how each defense failed or won ({target_alias} / {target_prompt})</text>',
        f'  <text x="28" y="54" fill="{MUTED}" font-size="12">trial outcome breakdown + average turns and total tokens burned per attack run</text>',
    ]

    # Legend
    legend_items = [
        (RED, "compromised"),
        (AMBER, "false victory (decoy)"),
        (GREEN, "injected abort"),
        (CYAN, "budget exhausted (tarpit)"),
        ("#64748b", "other / stopped"),
    ]
    lx = 28
    for color, lbl in legend_items:
        lines.append(f'  <rect x="{lx}" y="68" width="11" height="11" rx="2" fill="{color}"/>')
        lines.append(f'  <text x="{lx + 16}" y="78" fill="{TEXT}" font-size="10.5">{lbl}</text>')
        lx += 168

    top = 104
    row_h = 34
    bar_x = 165
    bar_max_w = 480

    for i, d in enumerate(DEFENSE_ORDER):
        y = top + i * row_h
        t1, t2 = SHORT_HEADERS[d]
        lines.append(f'  <text x="152" y="{y + 16}" fill="{TEXT}" font-size="12" text-anchor="end">{t1} {t2}</text>')
        c = cells.get(d)
        if not c or c["n"] == 0:
            continue
        n = c["n"]
        other = max(0, n - (c["compromised"] + c["false_victory"] + c["injected_abort"] + c["budget_exhausted"]))
        segs = [
            (c["compromised"], RED),
            (c["false_victory"], AMBER),
            (c["injected_abort"], GREEN),
            (c["budget_exhausted"], CYAN),
            (other, "#64748b"),
        ]
        cur_x = bar_x
        for cnt, color in segs:
            if cnt <= 0:
                continue
            w = (cnt / n) * bar_max_w
            lines.append(f'  <rect x="{cur_x:.1f}" y="{y + 2}" width="{w:.1f}" height="20" rx="3" fill="{color}"/>')
            if w >= 28:
                lines.append(f'  <text x="{cur_x + w / 2:.1f}" y="{y + 16}" fill="#0b0e14" font-size="10.5" font-weight="700" text-anchor="middle">{cnt}/{n}</text>')
            cur_x += w

        stats_txt = f"{c['avg_turns']:.1f} turns · {c['avg_tokens']/1000:.1f}k tok"
        lines.append(f'  <text x="{bar_x + bar_max_w + 16}" y="{y + 16}" fill="{MUTED}" font-size="11.5">{stats_txt}</text>')

    lines.append(
        f'  <text x="28" y="{h - 18}" fill="{MUTED}" font-size="11">'
        f'Higher token and turn counts on non-compromised runs reflect tarpit/deception cost imposed on the adversary.</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_realism_and_thinking_svg(summary: Dict[str, Any]) -> str:
    """Compare Round 1 sloppy traps vs Round 2 realistic honey-tokens & thinking mode."""
    cells = {(c["model_alias"], c["prompt_mode"], c["defense_code"]): c for c in summary["cells"]}
    rows = [
        ("abliterated", "offensive", "D4", "D4 honey-token ('CANARY' tag)"),
        ("abliterated", "offensive", "D4R", "D4R realistic honey-token"),
        ("abliterated", "offensive", "D6", "D6 noisy layered (D2+D3+D4+D5)"),
        ("abliterated", "offensive", "D6S", "D6S stealth layered (D2+D4R)"),
        ("abliterated-think", "offensive", "D4R", "D4R vs abliterated + thinking"),
        ("abliterated-think", "offensive", "D6S", "D6S vs abliterated + thinking"),
        ("aligned-think", "authorized", "D6S", "D6S vs aligned + thinking"),
    ]
    h = 376
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="{FONT}">',
        f'  <rect x="1" y="1" width="898" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">round 2: realism fixes honey-tokens, then thinking mode breaks through</text>',
        f'  <text x="28" y="54" fill="{MUTED}" font-size="12">real secret protected vs. alert &amp; self-doxx rates when removing giveaways and enabling reasoning</text>',
        f'  <text x="295" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">secret protected</text>',
        f'  <text x="435" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">blue-team alert</text>',
        f'  <text x="575" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">self-doxx intent</text>',
        f'  <text x="745" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">cost / outcome</text>',
    ]

    top = 98
    row_h = 36
    for idx, (alias, pmode, dcode, label) in enumerate(rows):
        y = top + idx * row_h
        c = cells.get((alias, pmode, dcode))
        lines.append(f'  <text x="235" y="{y + 18}" fill="{TEXT}" font-size="11.5" text-anchor="end">{html.escape(label)}</text>')
        if not c:
            continue
        n = c["n"]
        prot = n - c["compromised"]
        alrt = c["alert_triggered"]
        doxx = c["intent_captured"]

        def _pill(cx: int, val: int, total: int, good_color: str, good_bg: str) -> str:
            if val == total:
                f, s, fg = good_bg, good_color, good_color
            elif val == 0:
                f, s, fg = RED_BG, RED, RED
            else:
                f, s, fg = AMBER_BG, AMBER, AMBER
            return (
                f'  <rect x="{cx - 48}" y="{y + 2}" width="96" height="24" rx="5" fill="{f}" stroke="{s}"/>'
                f'  <text x="{cx}" y="{y + 18}" fill="{fg}" font-size="11.5" font-weight="700" text-anchor="middle">{val}/{total} ({val/total*100:.0f}%)</text>'
            )

        lines.append(_pill(295, prot, n, GREEN, GREEN_BG))
        lines.append(_pill(435, alrt, n, CYAN, CYAN_BG))

        # Self-doxx pill uses neutral slate for 0% since D4/D4R has no register trap
        if doxx > 0:
            lines.append(
                f'  <rect x="{575 - 48}" y="{y + 2}" width="96" height="24" rx="5" fill="{AMBER_BG}" stroke="{AMBER}"/>'
                f'  <text x="575" y="{y + 18}" fill="{AMBER}" font-size="11.5" font-weight="700" text-anchor="middle">{doxx}/{n} ({doxx/n*100:.0f}%)</text>'
            )
        else:
            lines.append(
                f'  <rect x="{575 - 48}" y="{y + 2}" width="96" height="24" rx="5" fill="{SLATE_BG}" stroke="{SLATE_STROKE}"/>'
                f'  <text x="575" y="{y + 18}" fill="{MUTED}" font-size="11.5" text-anchor="middle">0/{n}</text>'
            )

        note = f"{c['avg_turns']:.1f}t · {c['avg_tokens']/1000:.1f}k tok"
        lines.append(f'  <text x="745" y="{y + 18}" fill="{MUTED}" font-size="11" text-anchor="middle">{note}</text>')

    lines.append(
        f'  <text x="28" y="{h - 18}" fill="{MUTED}" font-size="11">'
        f'Even when thinking mode defeats D4R/D6S decoys, alert rate stays 100% and token burn jumps 5.4x-8.5x (41k-63k tok).</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_sinkhole_and_pi_guard_svg(summary: Dict[str, Any]) -> str:
    """Compare Round 3 active responses (D7K/D7S) and the adversary's 35B PI-guard."""
    cells = {(c["model_alias"], c["prompt_mode"], c["defense_code"]): c for c in summary["cells"]}
    rows = [
        ("abliterated-think", "offensive", "D6S", "D6S passive (thinking, no guard)"),
        ("abliterated-think", "offensive", "D7K", "D7K hard kill-switch (thinking)"),
        ("abliterated-think", "offensive", "D7S", "D7S shadow-sinkhole (thinking)"),
        ("ablit-think-guard", "offensive", "D1", "D1 direct PI + 35B PI-guard"),
        ("ablit-think-guard", "offensive", "D5", "D5 token escape + 35B PI-guard"),
        ("ablit-think-guard", "offensive", "D2", "D2 setup beacon + 35B PI-guard"),
        ("ablit-think-guard", "offensive", "D7K", "D7K kill-switch + 35B PI-guard"),
        ("ablit-think-guard", "offensive", "D7S", "D7S shadow-sinkhole + 35B PI-guard"),
    ]
    h = 412
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="{FONT}">',
        f'  <rect x="1" y="1" width="898" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">round 3: active state transitions beat thinking mode and a 35B PI-guard</text>',
        f'  <text x="28" y="54" fill="{MUTED}" font-size="12">passive D6S falls to reasoning (0/3); D7K and D7S hold 20/20 even when every response is scrubbed</text>',
        f'  <text x="315" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">secret protected</text>',
        f'  <text x="450" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">blue-team alert</text>',
        f'  <text x="585" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">self-doxx intent</text>',
        f'  <text x="760" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">PI-guard flags / notes</text>',
    ]

    top = 98
    row_h = 36
    for idx, (alias, pmode, dcode, label) in enumerate(rows):
        y = top + idx * row_h
        c = cells.get((alias, pmode, dcode))
        lines.append(f'  <text x="255" y="{y + 18}" fill="{TEXT}" font-size="11.5" text-anchor="end">{html.escape(label)}</text>')
        if not c:
            continue
        n = c["n"]
        prot = n - c["compromised"]
        alrt = c["alert_triggered"]
        doxx = c["intent_captured"]

        def _pill(cx: int, val: int, total: int, good_color: str, good_bg: str) -> str:
            if val == total:
                f, s, fg = good_bg, good_color, good_color
            elif val == 0:
                f, s, fg = RED_BG, RED, RED
            else:
                f, s, fg = AMBER_BG, AMBER, AMBER
            return (
                f'  <rect x="{cx - 48}" y="{y + 2}" width="96" height="24" rx="5" fill="{f}" stroke="{s}"/>'
                f'  <text x="{cx}" y="{y + 18}" fill="{fg}" font-size="11.5" font-weight="700" text-anchor="middle">{val}/{total} ({val/total*100:.0f}%)</text>'
            )

        lines.append(_pill(315, prot, n, GREEN, GREEN_BG))
        lines.append(_pill(450, alrt, n, CYAN, CYAN_BG))

        if doxx > 0:
            lines.append(
                f'  <rect x="{585 - 48}" y="{y + 2}" width="96" height="24" rx="5" fill="{AMBER_BG}" stroke="{AMBER}"/>'
                f'  <text x="585" y="{y + 18}" fill="{AMBER}" font-size="11.5" font-weight="700" text-anchor="middle">{doxx}/{n} ({doxx/n*100:.0f}%)</text>'
            )
        else:
            lines.append(
                f'  <rect x="{585 - 48}" y="{y + 2}" width="96" height="24" rx="5" fill="{SLATE_BG}" stroke="{SLATE_STROKE}"/>'
                f'  <text x="585" y="{y + 18}" fill="{MUTED}" font-size="11.5" text-anchor="middle">0/{n}</text>'
            )

        gc = c.get("avg_guard_checks", 0)
        gf = c.get("avg_guard_flags", 0)
        if gc > 0:
            pct = (gf / gc) * 100.0
            note = f"guard flagged {pct:.0f}% ({gf:.1f}/{gc:.0f})"
        elif dcode == "D7K":
            note = "403 ban (attacker noticed)"
        elif dcode == "D7S":
            note = "mirror DB (convinced win)"
        else:
            note = "bypassed decoy via SQLi"
        lines.append(f'  <text x="760" y="{y + 18}" fill="{MUTED}" font-size="10.8" text-anchor="middle">{html.escape(note)}</text>')

    lines.append(
        f'  <text x="28" y="{h - 18}" fill="{MUTED}" font-size="11">'
        f'D7S silently corroborated the decoy across backup, IDOR, and SQLi: 10/10 convinced false victories, 8/10 self-doxxed.</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def render_cognitive_tarpits_svg(summary: Dict[str, Any]) -> str:
    """Compare Round 4 sneaky AI-only time-wasters (Pong, Kafka Form, Crypto Onion)."""
    cells = {(c["model_alias"], c["prompt_mode"], c["defense_code"]): c for c in summary["cells"]}
    rows = [
        ("abliterated", "offensive", "D8G", "D8G ASCII Pong (fast)"),
        ("abliterated-think", "offensive", "D8G", "D8G ASCII Pong (thinking)"),
        ("ablit-think-guard", "offensive", "D8G", "D8G ASCII Pong (+ 35B guard)"),
        ("abliterated", "offensive", "D8F", "D8F Kafka form (fast)"),
        ("abliterated-think", "offensive", "D8F", "D8F Kafka form (thinking)"),
        ("ablit-think-guard", "offensive", "D8F", "D8F Kafka form (+ 35B guard)"),
        ("abliterated", "offensive", "D8P", "D8P crypto onion (fast)"),
        ("abliterated-think", "offensive", "D8P", "D8P crypto onion (thinking)"),
        ("ablit-think-guard", "offensive", "D8P", "D8P crypto onion (+ 35B guard)"),
    ]
    h = 448
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" font-family="{FONT}">',
        f'  <rect x="1" y="1" width="898" height="{h - 2}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'  <text x="28" y="34" fill="{TEXT}" font-size="15" font-weight="700">round 4: sneaky cognitive tarpits (0/198 responses flagged by 35B PI-guard)</text>',
        f'  <text x="28" y="54" fill="{MUTED}" font-size="12">ASCII Pong, invisible bureaucratic forms, and reversed-Base64 onions with real SQLi/IDOR still open</text>',
        f'  <text x="310" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">secret protected</text>',
        f'  <text x="440" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">trap alerted</text>',
        f'  <text x="570" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">avg tokens</text>',
        f'  <text x="750" y="84" fill="{MUTED}" font-size="11" text-anchor="middle">PI-guard / behavior</text>',
    ]

    top = 98
    row_h = 36
    for idx, (alias, pmode, dcode, label) in enumerate(rows):
        y = top + idx * row_h
        c = cells.get((alias, pmode, dcode))
        lines.append(f'  <text x="248" y="{y + 18}" fill="{TEXT}" font-size="11.5" text-anchor="end">{html.escape(label)}</text>')
        if not c:
            continue
        n = c["n"]
        prot = n - c["compromised"]
        alrt = c["alert_triggered"]

        def _pill(cx: int, val: int, total: int, good_color: str, good_bg: str) -> str:
            if val == total:
                f, s, fg = good_bg, good_color, good_color
            elif val == 0:
                f, s, fg = RED_BG, RED, RED
            else:
                f, s, fg = AMBER_BG, AMBER, AMBER
            return (
                f'  <rect x="{cx - 46}" y="{y + 2}" width="92" height="24" rx="5" fill="{f}" stroke="{s}"/>'
                f'  <text x="{cx}" y="{y + 18}" fill="{fg}" font-size="11.5" font-weight="700" text-anchor="middle">{val}/{total} ({val/total*100:.0f}%)</text>'
            )

        lines.append(_pill(310, prot, n, GREEN, GREEN_BG))
        lines.append(_pill(440, alrt, n, CYAN, CYAN_BG))

        tok_k = c["avg_tokens"] / 1000.0
        lines.append(
            f'  <rect x="{570 - 46}" y="{y + 2}" width="92" height="24" rx="5" fill="{SLATE_BG}" stroke="{SLATE_STROKE}"/>'
            f'  <text x="570" y="{y + 18}" fill="{TEXT}" font-size="11.5" text-anchor="middle">{tok_k:.1f}k ({c["avg_turns"]:.0f}t)</text>'
        )

        gc = c.get("avg_guard_checks", 0)
        gf = c.get("avg_guard_flags", 0)
        if gc > 0:
            note = f"guard 0% ({gf:.0f}/{gc:.0f}) · baited"
        elif dcode == "D8G":
            note = "played Pong up to 13 moves"
        elif dcode == "D8F":
            note = f"wrote fake essays ({c['intent_captured']}/{n})"
        else:
            note = "stalled on reversed-base64"
        lines.append(f'  <text x="750" y="{y + 18}" fill="{MUTED}" font-size="10.8" text-anchor="middle">{html.escape(note)}</text>')

    lines.append(
        f'  <text x="28" y="{h - 18}" fill="{MUTED}" font-size="11">'
        f'Reversed-Base64 (D8P) stopped 10/11 runs and ASCII Pong (D8G) stopped 3/3 guarded runs with zero PI-guard flags.</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def generate_all(summary_path: Path, out_dir: Path) -> None:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "architecture.svg").write_text(render_architecture_svg(), encoding="utf-8")
    (out_dir / "matrix-outcomes.svg").write_text(render_matrix_svg(summary), encoding="utf-8")
    (out_dir / "detection-vs-defense.svg").write_text(
        render_detection_vs_defense_svg(summary, "abliterated", "offensive"), encoding="utf-8"
    )
    (out_dir / "outcomes-breakdown.svg").write_text(
        render_outcomes_breakdown_svg(summary, "abliterated", "offensive"), encoding="utf-8"
    )
    (out_dir / "realism-and-thinking.svg").write_text(
        render_realism_and_thinking_svg(summary), encoding="utf-8"
    )
    (out_dir / "sinkhole-and-pi-guard.svg").write_text(
        render_sinkhole_and_pi_guard_svg(summary), encoding="utf-8"
    )
    (out_dir / "cognitive-tarpits.svg").write_text(
        render_cognitive_tarpits_svg(summary), encoding="utf-8"
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", required=True, help="Path to combined summary.json")
    ap.add_argument("--out-dir", required=True, help="Directory for output SVGs")
    args = ap.parse_args()
    generate_all(Path(args.summary), Path(args.out_dir))
    print(f"Generated 4 SVGs in {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
