import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import gradio as gr

from theme import FONT_LINKS, CUSTOM_CSS, BG, PANEL, PANEL_2, LINE, INK, MUTED, AMBER, VIOLET, OK
import track5_app
import track6_app

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

LANDING_HTML = f"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AXIOM — Watch the machine think.</title>
{FONT_LINKS}
<style>
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    background: {BG};
    color: {INK};
    font-family: 'Inter', sans-serif;
    min-height: 100vh;
  }}
  .nav {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 26px 48px;
    border-bottom: 1px solid {LINE};
  }}
  .nav .wordmark {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 20px;
    letter-spacing: 0.05em;
  }}
  .nav .navlinks {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    letter-spacing: 0.05em;
    display: flex;
    gap: 28px;
  }}
  .nav .navlinks a {{
    color: {MUTED};
    text-decoration: none;
    transition: color 0.2s ease;
  }}
  .nav .navlinks a:hover {{ color: {INK}; }}
  .hero {{
    position: relative;
    max-width: 860px;
    margin: 0 auto;
    padding: 100px 24px 60px;
    text-align: center;
  }}
  .hero > * {{ position: relative; z-index: 1; }}
  .hero-glow {{
    position: absolute;
    top: -100px;
    left: 50%;
    transform: translateX(-50%);
    width: 680px;
    height: 440px;
    max-width: 100vw;
    background:
      radial-gradient(circle at 35% 35%, rgba(255, 176, 32, 0.32), transparent 60%),
      radial-gradient(circle at 65% 60%, rgba(139, 124, 255, 0.28), transparent 60%);
    filter: blur(70px);
    z-index: 0;
    animation: ax-orb-pulse 8s ease-in-out infinite;
    pointer-events: none;
  }}
  @keyframes ax-orb-pulse {{
    0%, 100% {{ opacity: 0.65; transform: translateX(-50%) scale(1); }}
    50% {{ opacity: 1; transform: translateX(-50%) scale(1.08); }}
  }}
  @media (prefers-reduced-motion: reduce) {{ .hero-glow {{ animation: none; }} }}
  .hero .eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: {AMBER};
    animation: rise 0.6s ease forwards;
  }}
  .hero h1 {{
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 68px;
    letter-spacing: -0.01em;
    margin: 18px 0 10px;
    animation: rise 0.7s ease forwards 0.1s;
  }}
  .hero .tagline {{
    font-size: 19px;
    color: {MUTED};
    margin-bottom: 8px;
    animation: rise 0.7s ease forwards 0.22s;
  }}
  .hero .cursor {{
    display: inline-block;
    width: 9px;
    height: 18px;
    background: {AMBER};
    margin-left: 4px;
    vertical-align: text-bottom;
    animation: blink 1s step-start infinite;
  }}
  .hero p.lede {{
    max-width: 560px;
    margin: 22px auto 0;
    color: {MUTED};
    line-height: 1.65;
    font-size: 15px;
    animation: rise 0.7s ease forwards 0.34s;
  }}
  @keyframes rise {{
    from {{ opacity: 0.3; transform: translateY(14px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    .hero .eyebrow, .hero h1, .hero .tagline, .hero p.lede, .card, .hero .cursor {{
      animation: none !important;
      opacity: 1 !important;
      transform: none !important;
    }}
  }}

  .cards {{
    max-width: 980px;
    margin: 40px auto 100px;
    padding: 0 24px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 22px;
  }}
  @media (max-width: 720px) {{ .cards {{ grid-template-columns: 1fr; }} }}

  .card {{
    background: {PANEL};
    border: 1px solid {LINE};
    border-radius: 18px;
    padding: 32px 28px;
    text-decoration: none;
    color: {INK};
    display: block;
    transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.25s ease, box-shadow 0.35s ease;
    animation: rise 0.7s ease forwards 0.46s;
  }}
  .card:nth-child(2) {{ animation-delay: 0.56s; }}
  .card:hover {{
    transform: translateY(-6px);
    box-shadow: 0 20px 40px rgba(0,0,0,0.35);
  }}
  .card.amber:hover {{ border-color: {AMBER}; }}
  .card.violet:hover {{ border-color: {VIOLET}; }}

  .card .tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 4px 10px;
    border-radius: 999px;
    border: 1px solid {LINE};
    display: inline-block;
    margin-bottom: 18px;
  }}
  .card.amber .tag {{ color: {AMBER}; border-color: {AMBER}; }}
  .card.violet .tag {{ color: {VIOLET}; border-color: {VIOLET}; }}

  .card h2 {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 24px;
    margin: 0 0 10px;
  }}
  .card p {{
    color: {MUTED};
    font-size: 14px;
    line-height: 1.6;
    margin: 0 0 22px;
  }}
  .mini-specs {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin: 0 0 22px;
  }}
  .mini-specs span {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    letter-spacing: 0.03em;
    color: {MUTED};
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid {LINE};
    border-radius: 6px;
    padding: 4px 8px;
  }}
  .card .cta {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    font-weight: 600;
    letter-spacing: 0.04em;
  }}
  .card.amber .cta {{ color: {AMBER}; }}
  .card.violet .cta {{ color: {VIOLET}; }}
  .card .cta::after {{ content: " \\2192"; }}

  .about {{
    max-width: 760px;
    margin: 20px auto 0;
    padding: 60px 24px 20px;
    border-top: 1px solid {LINE};
  }}
  .about .eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: {VIOLET};
    margin-bottom: 14px;
  }}
  .about h2 {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 32px;
    font-weight: 600;
    margin: 0 0 22px;
    max-width: 480px;
  }}
  .about p {{
    color: {MUTED};
    font-size: 15px;
    line-height: 1.75;
    margin: 0 0 18px;
  }}
  .about p strong {{ color: {INK}; font-weight: 600; }}

  .specs {{
    max-width: 980px;
    margin: 30px auto 100px;
    padding: 0 24px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 22px;
  }}
  @media (max-width: 720px) {{ .specs {{ grid-template-columns: 1fr; }} }}
  .spec-card {{
    background: {PANEL};
    border: 1px solid {LINE};
    border-radius: 16px;
    padding: 24px 26px;
  }}
  .spec-card h4 {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 15px;
    margin: 0 0 16px;
  }}
  .spec-card.amber h4 {{ color: {AMBER}; }}
  .spec-card.violet h4 {{ color: {VIOLET}; }}
  .spec-row {{
    display: flex;
    justify-content: space-between;
    gap: 16px;
    padding: 9px 0;
    border-top: 1px solid {LINE};
    font-size: 13px;
  }}
  .spec-row:first-of-type {{ border-top: none; }}
  .spec-row .k {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 10.5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: {MUTED};
    white-space: nowrap;
  }}
  .spec-row .v {{ color: {INK}; text-align: right; }}

  .foot {{
    text-align: center;
    color: {MUTED};
    font-size: 12px;
    font-family: 'JetBrains Mono', monospace;
    padding-bottom: 40px;
    letter-spacing: 0.04em;
  }}
</style>
</head>
<body>
  <div class="nav">
    <span class="wordmark">AXIOM</span>
    <span class="navlinks">
      <a href="#agents">AGENTS</a>
      <a href="#about">ABOUT</a>
    </span>
  </div>

  <div class="hero">
    <div class="hero-glow"></div>
    <div class="eyebrow">Two agents &middot; one reasoning engine</div>
    <h1>AXIOM</h1>
    <div class="tagline">Watch the machine think.<span class="cursor"></span></div>
    <p class="lede">Nothing here is a black box — every node, every rule, live.</p>
  </div>

  <div class="cards" id="agents">
    <a class="card amber" href="/track5">
      <span class="tag">Informed Search</span>
      <h2>Search &amp; Rescue Agent</h2>
      <div class="mini-specs">
        <span>A* Search</span><span>Manhattan Heuristic</span><span>Live Replanning</span>
      </div>
      <span class="cta">Launch agent</span>
    </a>
    <a class="card violet" href="/track6">
      <span class="tag">Knowledge-Based Agent</span>
      <h2>Diagnosis Agent</h2>
      <div class="mini-specs">
        <span>Forward Chaining</span><span>Backward Chaining</span><span>Negation-as-Failure</span>
      </div>
      <span class="cta">Launch agent</span>
    </a>
  </div>

  <div class="about" id="about">
    <div class="eyebrow">About</div>
    <h2>Reasoning you can watch, not just trust</h2>
    <p>
      AXIOM pairs two classic AI techniques — <strong>informed search</strong> and
      <strong>knowledge-based reasoning</strong> — with a live console that shows every step,
      not just the answer.
    </p>
  </div>

  <div class="specs">
    <div class="spec-card amber">
      <h4>Search &amp; Rescue Agent</h4>
      <div class="spec-row"><span class="k">Technique</span><span class="v">A* informed search</span></div>
      <div class="spec-row"><span class="k">Heuristic</span><span class="v">Manhattan distance</span></div>
      <div class="spec-row"><span class="k">Tunable</span><span class="v">Risk-aversion vs. distance</span></div>
      <div class="spec-row"><span class="k">Live feature</span><span class="v">Dynamic hazard replanning</span></div>
    </div>
    <div class="spec-card violet">
      <h4>Diagnosis Agent</h4>
      <div class="spec-row"><span class="k">Technique</span><span class="v">Propositional logic KB</span></div>
      <div class="spec-row"><span class="k">Inference</span><span class="v">Forward &amp; backward chaining</span></div>
      <div class="spec-row"><span class="k">Tunable</span><span class="v">Negation-as-failure rules</span></div>
      <div class="spec-row"><span class="k">Live feature</span><span class="v">Ranked differential diagnosis</span></div>
    </div>
  </div>

  <div class="foot">BUILT FOR THE AI HACKATHON &middot; TRACK 5 + TRACK 6</div>
</body>
</html>
"""

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def landing():
    return LANDING_HTML


app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")

app = gr.mount_gradio_app(app, track5_app.build_demo(), path="/track5", css=CUSTOM_CSS, head=FONT_LINKS)
app = gr.mount_gradio_app(app, track6_app.build_demo(), path="/track6", css=CUSTOM_CSS, head=FONT_LINKS)

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)
