---
title: AXIOM
emoji: 🧠
colorFrom: gray
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# AXIOM

Two AI agents built for an AI hackathon (Track 5 + Track 6), sharing one live "Reasoning Console" that shows every step an algorithm takes as it happens.

- **Search & Rescue Agent** — A* informed search with a Manhattan-distance heuristic, a tunable risk-aversion parameter, and live dynamic replanning around dropped hazards.
- **Diagnosis Agent** — a propositional knowledge base with forward and backward chaining, negation-as-failure, and ranked differential diagnosis.

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:7860`.

- `/` — landing page
- `/track5` — Search & Rescue Agent
- `/track6` — Diagnosis Agent

## Stack

Python, [Gradio](https://www.gradio.dev/) mounted on [FastAPI](https://fastapi.tiangolo.com/), matplotlib for the grid/search visualization.

## Deployment note

This app relies on Gradio's live session state and WebSocket-based queue (autoplay, scrubbing, live replanning), which requires a persistent long-running server process. It is **not compatible with stateless serverless platforms** (e.g. Vercel) — deploy it on a host that runs a continuous process (Render, Railway, Fly.io, Hugging Face Spaces, a VM, etc.).
