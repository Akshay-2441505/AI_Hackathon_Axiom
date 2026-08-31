"""Shared AXIOM brand: fonts, color tokens, and CSS for both agent consoles."""

FONT_LINKS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
"""

# Color tokens
BG = "#0A0D12"
PANEL = "#11151C"
PANEL_2 = "#171C25"
LINE = "#262C38"
INK = "#E8ECF3"
MUTED = "#8792A6"
AMBER = "#FFB020"
VIOLET = "#8B7CFF"
OK = "#3DDC84"
DANGER = "#FF5C5C"

CUSTOM_CSS = f"""
:root {{
    --ax-bg: {BG};
    --ax-panel: {PANEL};
    --ax-panel-2: {PANEL_2};
    --ax-line: {LINE};
    --ax-ink: {INK};
    --ax-muted: {MUTED};
    --ax-amber: {AMBER};
    --ax-violet: {VIOLET};
    --ax-ok: {OK};
    --ax-danger: {DANGER};
}}

.gradio-container {{
    background: var(--ax-bg) !important;
    color: var(--ax-ink) !important;
    font-family: 'Inter', sans-serif !important;
}}

body, .gradio-container * {{
    font-family: 'Inter', sans-serif;
}}

/* ---------- Top bar ---------- */
.ax-topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 24px;
    background: var(--ax-panel);
    border: 1px solid var(--ax-line);
    border-radius: 14px;
    margin-bottom: 18px;
}}
.ax-brand {{
    display: flex;
    align-items: baseline;
    gap: 14px;
}}
.ax-wordmark {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 22px;
    letter-spacing: 0.04em;
    color: var(--ax-ink);
}}
.ax-agentname {{
    font-family: 'Inter', sans-serif;
    font-size: 14px;
    color: var(--ax-muted);
    border-left: 1px solid var(--ax-line);
    padding-left: 14px;
}}
.ax-pill {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.06em;
    padding: 6px 14px;
    border-radius: 999px;
    border: 1px solid var(--ax-line);
    background: var(--ax-panel-2);
    color: var(--ax-muted);
    text-transform: uppercase;
    animation: ax-fadein 0.4s ease;
}}
.ax-pill.idle {{ color: var(--ax-muted); }}
.ax-pill.busy {{ color: var(--ax-amber); border-color: var(--ax-amber); }}
.ax-pill.ok {{ color: var(--ax-ok); border-color: var(--ax-ok); }}
.ax-pill.fail {{ color: var(--ax-danger); border-color: var(--ax-danger); }}

/* ---------- Reasoning console ---------- */
.ax-console {{
    background: var(--ax-panel-2);
    border: 1px solid var(--ax-line);
    border-radius: 12px;
    padding: 16px 18px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    line-height: 1.65;
    height: 380px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
}}
.ax-console-title {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ax-muted);
    margin-bottom: 10px;
}}
.ax-line {{
    animation: ax-fadein 0.35s ease forwards;
    display: block;
}}
.ax-line.ok {{ color: var(--ax-ok); }}
.ax-line.fail {{ color: var(--ax-danger); }}
.ax-line.info {{ color: var(--ax-muted); }}
.ax-line.rule {{ color: var(--ax-amber); }}
.ax-line.rule.v {{ color: var(--ax-violet); }}
.ax-line.current {{ color: var(--ax-ink); font-weight: 600; }}
.ax-cursor {{
    display: inline-block;
    width: 7px;
    height: 13px;
    background: var(--ax-amber);
    margin-left: 2px;
    animation: ax-blink 1s step-start infinite;
    vertical-align: text-bottom;
}}

@keyframes ax-fadein {{
    from {{ opacity: 0.3; transform: translateY(2px); }}
    to {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes ax-blink {{
    50% {{ opacity: 0; }}
}}

/* Base state is fully visible - animations above are enhancement only,
   never the sole mechanism making content visible (safe if animations
   are disabled, interrupted, or prefers-reduced-motion is set). */
@media (prefers-reduced-motion: reduce) {{
    .ax-line, .ax-pill, .ax-kpi, .ax-cursor {{
        animation: none !important;
        opacity: 1 !important;
        transform: none !important;
    }}
}}

/* ---------- KPI strip ---------- */
.ax-kpi-strip {{
    display: flex;
    gap: 12px;
    margin: 16px 0;
}}
.ax-kpi {{
    flex: 1;
    background: var(--ax-panel);
    border: 1px solid var(--ax-line);
    border-radius: 12px;
    padding: 14px 16px;
    transition: border-color 0.2s ease, transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1);
}}
.ax-kpi:hover {{
    border-color: var(--ax-amber);
    transform: translateY(-2px);
}}
.ax-kpi-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ax-muted);
    margin-bottom: 6px;
}}
.ax-kpi-value {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 26px;
    font-weight: 600;
    color: var(--ax-ink);
}}
.ax-kpi-value.amber {{ color: var(--ax-amber); }}
.ax-kpi-value.violet {{ color: var(--ax-violet); }}
.ax-kpi-value.ok {{ color: var(--ax-ok); }}
.ax-kpi-value.fail {{ color: var(--ax-danger); }}

/* ---------- Panels / cards ---------- */
.ax-panel {{
    background: var(--ax-panel);
    border: 1px solid var(--ax-line);
    border-radius: 14px;
    padding: 18px 20px;
}}
.ax-section-title {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 15px;
    font-weight: 600;
    color: var(--ax-ink);
    margin-bottom: 4px;
}}
.ax-section-sub {{
    font-family: 'Inter', sans-serif;
    font-size: 12.5px;
    color: var(--ax-muted);
    margin-bottom: 14px;
}}

/* ---------- HUD stepper (replaces the old prose quick-start) ---------- */
.ax-stepper {{
    display: flex;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid var(--ax-line);
    background: linear-gradient(180deg, var(--ax-panel), var(--ax-panel-2));
    margin-bottom: 18px;
    position: relative;
}}
.ax-stepper::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}}
.ax-stepper.amber::before {{ background: linear-gradient(90deg, var(--ax-amber), transparent); }}
.ax-stepper.violet::before {{ background: linear-gradient(90deg, var(--ax-violet), transparent); }}
.ax-stepper .step {{
    flex: 1;
    padding: 16px 20px;
    position: relative;
    display: flex;
    align-items: center;
    gap: 12px;
    transition: background 0.2s ease;
}}
.ax-stepper .step:hover {{ background: rgba(255, 255, 255, 0.02); }}
.ax-stepper .step:not(:last-child)::after {{
    content: '';
    position: absolute;
    right: 0; top: 22%; bottom: 22%;
    width: 1px;
    background: var(--ax-line);
}}
.ax-stepper .n {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 26px;
    line-height: 1;
    opacity: 0.9;
}}
.ax-stepper.amber .n {{ color: var(--ax-amber); }}
.ax-stepper.violet .n {{ color: var(--ax-violet); }}
.ax-stepper .txt {{ display: flex; flex-direction: column; gap: 2px; }}
.ax-stepper .label {{
    font-family: 'Inter', sans-serif;
    font-size: 13px;
    font-weight: 600;
    color: var(--ax-ink);
}}
.ax-stepper .sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    letter-spacing: 0.03em;
    color: var(--ax-muted);
}}
@media (max-width: 860px) {{
    .ax-stepper {{ flex-direction: column; }}
    .ax-stepper .step:not(:last-child)::after {{ display: none; }}
}}

/* ---------- Ambient live-reference video ---------- */
.ax-live-tile {{
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid var(--ax-line);
    margin: 0 auto 18px;
    background: #000;
    max-width: 640px;
}}
.ax-live-tile video {{
    display: block;
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
}}
.ax-live-badge {{
    position: absolute;
    top: 10px;
    left: 10px;
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(10, 13, 18, 0.72);
    backdrop-filter: blur(4px);
    padding: 4px 10px 4px 8px;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 9.5px;
    letter-spacing: 0.06em;
    color: var(--ax-ink);
    border: 1px solid var(--ax-line);
}}
.ax-live-dot {{
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--ax-danger);
    animation: ax-blink 1.2s ease-in-out infinite;
}}
@media (prefers-reduced-motion: reduce) {{
    .ax-live-dot {{ animation: none !important; opacity: 1 !important; }}
}}

/* ---------- Video ---------- */
.ax-video-wrap {{
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid var(--ax-line);
    margin-bottom: 18px;
    background: #000;
}}
.ax-video-wrap video {{
    display: block;
    width: 100%;
    max-height: 360px;
    object-fit: contain;
    background: #000;
}}
.ax-video-caption {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.04em;
    color: var(--ax-muted);
    padding: 10px 14px;
    border-top: 1px solid var(--ax-line);
}}

/* Buttons */
.ax-btn-amber button {{
    background: var(--ax-amber) !important;
    color: #16110A !important;
    border: none !important;
    font-weight: 600 !important;
}}
.ax-btn-violet button {{
    background: var(--ax-violet) !important;
    color: #100D24 !important;
    border: none !important;
    font-weight: 600 !important;
}}

footer {{ display: none !important; }}
"""
