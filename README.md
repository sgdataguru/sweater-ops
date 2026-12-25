# 🎄 SweaterOps — Gloriously Tacky Fly.io Hack-mas Personal Fleet Elf

Built for **Fly.io Hack-mas 2026** (aiming for both the top-100 stickers and the **$1,000 Ugliest Sweater Award**!).

## Live Demo

Try SweaterOps live at [https://sweater-ops-cakzq.sprites.app](https://sweater-ops-cakzq.sprites.app).

![SweaterOps Live Demo](demo.png)

## What it does
**SweaterOps** is a hilariously tacky 1990s Ugly-Christmas-Sweater personal Fly.io ops agent that runs on a persistent **Fly.io Sprite** (`sweater-ops`) and audits your Fly.io organization's apps and Machines in real time via a **Fly.io Machines Sprites Connector** — with **zero API keys stored inside the Sprite**.

### Features
- **Zero-Secret Architecture:** Calls `http://sprite.internal/v1/gateway/custom_api/<connector_id>/v1/apps?org_slug=...` directly through the Fly.io Sprites Gateway. The Fly.io token never enters the Sprite's filesystem or environment.
- **Interactive Fleet Elf Chat:** Audit apps & Machines, prove zero secrets live on disk, inspect Sprite Linux telemetry, or generate a live holiday ops haiku.
- **Maximum Holiday Tackiness:** Knitted Nordic sweater CSS background, blinking rainbow string lights, falling ASCII snow, wobbling Elf badge, Ugliness Intensity slider, and an 8-bit Web Audio Jingle Bells toggle.

## Run on a Fly.io Sprite
```bash
fly sprites create -o <your-org> sweater-ops
fly sprites file write -o <your-org> -s sweater-ops /app/app.py < app.py
fly sprites services register -o <your-org> -s sweater-ops sweater-ops --cmd python3 --args /app/app.py --http-port 8080
fly sprites config update -o <your-org> -s sweater-ops --url-auth public
```
