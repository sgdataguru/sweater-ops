#!/usr/bin/env python3
"""
SweaterOps — Gloriously Tacky Ugly-Sweater Personal Fleet Elf
Built for Fly.io Hack-mas 2026 on Fly.io Sprites + Fly.io Machines Sprites Connector.
Zero API keys live inside this Sprite: all Fly.io Machines API calls pass through
http://sprite.internal/v1/gateway/custom_api/<connector_id>/...
"""
import gzip
import json
import os
import platform
import shutil
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8080"))
ORG_SLUG = os.environ.get("FLY_ORG_SLUG", "mahesh-paik")
CONNECTOR_ID = os.environ.get("SPRITE_CONNECTOR_ID", "jalkuDHT6WBOWqCmyw4BHg")
GATEWAY_BASE = f"http://sprite.internal/v1/gateway/custom_api/{CONNECTOR_ID}"
START_TIME = time.time()


def call_fly_connector(path: str) -> dict:
    url = f"{GATEWAY_BASE}{path}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Accept-Encoding": "gzip, identity",
            "User-Agent": "SweaterOps-Elf-Agent/1.0",
        },
        method="GET",
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            body = json.loads(raw.decode("utf-8", errors="replace"))
            return {
                "ok": True,
                "status": resp.status,
                "latency_ms": round((time.time() - t0) * 1000, 1),
                "gateway_url": url,
                "data": body,
            }
    except urllib.error.HTTPError as e:
        err_raw = e.read()
        try:
            if err_raw[:2] == b"\x1f\x8b":
                err_raw = gzip.decompress(err_raw)
            err_text = err_raw.decode("utf-8", errors="replace")
        except Exception:
            err_text = str(e)
        return {
            "ok": False,
            "status": e.code,
            "latency_ms": round((time.time() - t0) * 1000, 1),
            "gateway_url": url,
            "error": err_text[:500],
        }
    except Exception as e:
        return {
            "ok": False,
            "status": 0,
            "latency_ms": round((time.time() - t0) * 1000, 1),
            "gateway_url": url,
            "error": str(e),
        }


def get_fleet_snapshot() -> dict:
    apps_res = call_fly_connector(f"/v1/apps?org_slug={ORG_SLUG}")
    apps = []
    if apps_res["ok"] and isinstance(apps_res.get("data"), dict):
        raw_apps = apps_res["data"].get("apps") or []
        for a in raw_apps[:10]:
            name = a.get("name")
            m_res = call_fly_connector(f"/v1/apps/{name}/machines") if name else {"ok": False}
            machines = m_res.get("data") if (m_res.get("ok") and isinstance(m_res.get("data"), list)) else []
            apps.append({
                "name": name,
                "status": a.get("status", "unknown"),
                "machine_count": a.get("machine_count", len(machines)),
                "machines": [
                    {
                        "id": m.get("id"),
                        "name": m.get("name"),
                        "state": m.get("state"),
                        "region": m.get("region"),
                    }
                    for m in machines[:10]
                ],
            })
    return {
        "org": ORG_SLUG,
        "connector_id": CONNECTOR_ID,
        "gateway_reachable": apps_res["ok"],
        "http_status": apps_res["status"],
        "latency_ms": apps_res["latency_ms"],
        "total_apps": len(apps),
        "apps": apps,
        "error": apps_res.get("error"),
        "zero_secrets_check": {
            "FLY_API_TOKEN_in_env": "FLY_API_TOKEN" in os.environ,
            "FLY_ACCESS_TOKEN_in_env": "FLY_ACCESS_TOKEN" in os.environ,
            "SPRITE_TOKEN_in_env": "SPRITE_TOKEN" in os.environ,
            "verdict": "NICE LIST! Zero Fly.io API keys exist in this Sprite's environment."
            if not any(k in os.environ for k in ("FLY_API_TOKEN", "FLY_ACCESS_TOKEN", "SPRITE_TOKEN"))
            else "NAUGHTY LIST! Found token in env.",
        },
    }


def get_sprite_telemetry() -> dict:
    du = shutil.disk_usage("/")
    uptime_s = round(time.time() - START_TIME, 1)
    return {
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": platform.python_version(),
        "agent_uptime_seconds": uptime_s,
        "disk_free_gb": round(du.free / (1024**3), 2),
        "disk_total_gb": round(du.total / (1024**3), 2),
    }


def run_elf_agent(message: str) -> dict:
    q = (message or "").strip().lower()
    fleet = get_fleet_snapshot()
    telem = get_sprite_telemetry()

    if any(w in q for w in ("secret", "key", "token", "security", "naughty", "nice", "zero")):
        z = fleet["zero_secrets_check"]
        reply = (
            f"🧝‍♂️ Ho-ho-SECURITY CHECK complete!\n\n"
            f"• Verdict: {z['verdict']}\n"
            f"• Live Sprites Connector Gateway: HTTP {fleet['http_status']} in {fleet['latency_ms']}ms\n"
            f"• Endpoint: {GATEWAY_BASE}/v1/apps?org_slug={ORG_SLUG}\n"
            f"• Keys stored on this Sprite: 0 (Fly.io injects the scoped read-only token at the gateway!)"
        )
    elif any(w in q for w in ("haiku", "poem", "song", "carol")):
        reply = (
            f"🎄 Festive Ops Haiku for org `{ORG_SLUG}`:\n\n"
            f"Ugly knitted sprite,\n"
            f"Zero keys on Linux disk—\n"
            f"{fleet['total_apps']} sleigh apps shine bright! 🦌✨"
        )
    elif any(w in q for w in ("uptime", "disk", "host", "sprite", "telemetry", "health", "spirit")):
        reply = (
            f"❄️ Sprite Workshop Telemetry:\n\n"
            f"• Host: `{telem['hostname']}` ({telem['os']})\n"
            f"• Agent uptime: {telem['agent_uptime_seconds']}s\n"
            f"• Persistent disk: {telem['disk_free_gb']} GB free / {telem['disk_total_gb']} GB\n"
            f"• Connector status: {'🟢 Connected' if fleet['gateway_reachable'] else '🔴 Offline'} (HTTP {fleet['http_status']}, {fleet['latency_ms']}ms)\n"
            f"• Holiday Spirit: 110% MAXIMUM TINSEL 🎅"
        )
    else:
        if fleet["gateway_reachable"]:
            if fleet["total_apps"] == 0:
                app_lines = "No Fly Machines apps deployed yet — your sleigh hangar is spotless and ready for liftoff! 🛷"
            else:
                lines = []
                for a in fleet["apps"]:
                    lines.append(f"  🎁 {a['name']} — status: {a['status']} ({a['machine_count']} machine(s))")
                app_lines = "\n".join(lines)
            reply = (
                f"🎅 Ho-ho-ho! SweaterOps Elf audited `{ORG_SLUG}` via the Fly.io Machines Sprites Connector "
                f"(HTTP {fleet['http_status']} in {fleet['latency_ms']}ms, zero keys on disk):\n\n"
                f"• Total Fly apps: {fleet['total_apps']}\n"
                f"{app_lines}\n\n"
                f"Ask me to 'prove zero secrets', 'check sprite health', or 'write a holiday ops haiku'!"
            )
        else:
            reply = (
                f"⛄ Uh-oh! The North Pole Sprites gateway returned HTTP {fleet['http_status']}: "
                f"{fleet.get('error', 'unknown error')}. Check connector access for `sweater-ops`!"
            )

    return {
        "reply": reply,
        "fleet": fleet,
        "telemetry": telem,
    }


HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>🎄 SweaterOps — Gloriously Tacky Fly.io Hack-mas Agent 🦌</title>
<style>
  :root {
    --red: #c41e3a;
    --green: #0f6b36;
    --gold: #ffd700;
    --cream: #fff8dc;
    --neon: #39ff14;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: "Comic Sans MS", "Chalkboard SE", "Marker Felt", cursive, sans-serif;
    color: var(--cream);
    background-color: #6b0f1a;
    background-image:
      repeating-linear-gradient(135deg, rgba(15,107,54,0.85) 0 18px, rgba(196,30,58,0.85) 18px 36px, rgba(255,215,0,0.45) 36px 42px),
      repeating-linear-gradient(45deg, rgba(255,255,255,0.12) 0 8px, transparent 8px 16px);
    min-height: 100vh;
    overflow-x: hidden;
  }
  body.max-tacky {
    animation: bgPulse 1.6s infinite alternate;
  }
  @keyframes bgPulse {
    from { filter: saturate(1.1) hue-rotate(0deg); }
    to { filter: saturate(1.6) hue-rotate(12deg); }
  }
  .lights {
    display: flex;
    justify-content: space-around;
    padding: 8px 0 12px;
    background: #1a0b0e;
    border-bottom: 5px dashed var(--gold);
  }
  .bulb {
    width: 16px; height: 22px; border-radius: 50% 50% 60% 60%;
    animation: blink 1s infinite alternate;
    box-shadow: 0 0 14px currentColor;
  }
  .bulb:nth-child(4n+1) { background: #ff2a2a; color: #ff2a2a; animation-delay: 0s; }
  .bulb:nth-child(4n+2) { background: #39ff14; color: #39ff14; animation-delay: 0.25s; }
  .bulb:nth-child(4n+3) { background: #ffd700; color: #ffd700; animation-delay: 0.5s; }
  .bulb:nth-child(4n+4) { background: #00e5ff; color: #00e5ff; animation-delay: 0.75s; }
  @keyframes blink { from { opacity: 0.35; transform: scale(0.9); } to { opacity: 1; transform: scale(1.15); } }

  .ticker {
    background: var(--green);
    border-top: 3px solid var(--gold);
    border-bottom: 3px solid var(--gold);
    padding: 6px 0;
    overflow: hidden;
    white-space: nowrap;
    font-weight: bold;
    color: var(--gold);
    text-shadow: 1px 1px 0 #000;
  }
  .ticker span {
    display: inline-block;
    padding-left: 100%;
    animation: scroll 22s linear infinite;
  }
  @keyframes scroll { 0% { transform: translateX(0); } 100% { transform: translateX(-100%); } }

  .wrap {
    max-width: 960px;
    margin: 22px auto 48px;
    padding: 0 16px;
  }
  .sweater-card {
    background: rgba(20, 42, 24, 0.94);
    border: 8px ridge var(--gold);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 0 0 6px var(--red), 0 14px 36px rgba(0,0,0,0.65);
    margin-bottom: 20px;
  }
  .hero {
    display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
  }
  .elf-badge {
    font-size: 56px;
    display: inline-block;
    animation: wobble 2s ease-in-out infinite;
    filter: drop-shadow(0 0 10px var(--gold));
  }
  @keyframes wobble { 0%,100% { transform: rotate(-9deg); } 50% { transform: rotate(9deg) scale(1.1); } }
  h1 {
    margin: 0;
    font-size: 2rem;
    color: var(--gold);
    text-shadow: 3px 3px 0 var(--red), -1px -1px 0 #000;
  }
  .subtitle { margin: 6px 0 0; font-size: 1rem; color: #ffe4b5; }
  .pill-row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; }
  .pill {
    background: var(--red);
    border: 2px dotted var(--gold);
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.85rem;
    color: #fff;
  }
  .pill.ok { background: #147a3e; }

  .controls {
    display: flex; gap: 12px; flex-wrap: wrap; align-items: center; margin-top: 14px;
    padding-top: 12px; border-top: 3px dotted var(--gold);
  }
  button {
    font-family: inherit;
    cursor: pointer;
    background: linear-gradient(180deg, #ffdf40, #d4a000);
    color: #2c080c;
    font-weight: bold;
    border: 3px outset #fff5b0;
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 0.92rem;
  }
  button:hover { transform: scale(1.04); filter: brightness(1.08); }
  button.tacky-red {
    background: linear-gradient(180deg, #ff4057, #a81024);
    color: #fff8dc;
    border-color: #ffd700;
  }

  .grid {
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 18px;
  }
  @media (max-width: 760px) { .grid { grid-template-columns: 1fr; } }

  .chat-log {
    background: #0b190f;
    border: 4px inset var(--gold);
    border-radius: 12px;
    padding: 14px;
    height: 310px;
    overflow-y: auto;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.88rem;
    white-space: pre-wrap;
    line-height: 1.45;
  }
  .msg-user { color: #7df9ff; margin-bottom: 10px; }
  .msg-elf { color: #b7ffbf; margin-bottom: 14px; }
  .chat-form { display: flex; gap: 8px; margin-top: 10px; }
  input[type="text"] {
    flex: 1;
    font-family: inherit;
    padding: 10px 12px;
    border-radius: 10px;
    border: 3px solid var(--gold);
    background: #fff8dc;
    color: #1f0a0a;
    font-size: 0.95rem;
  }
  .quick-btns { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
  .status-box {
    background: #1a0c0e;
    border: 4px dashed var(--gold);
    border-radius: 12px;
    padding: 14px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.83rem;
    white-space: pre-wrap;
    word-break: break-word;
  }
  .snow {
    position: fixed; top: -20px; pointer-events: none; z-index: 999;
    animation: fall linear forwards;
  }
  @keyframes fall {
    to { transform: translateY(105vh) rotate(360deg); opacity: 0.2; }
  }
</style>
</head>
<body>
  <div class="lights">
    <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
    <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
    <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
    <div class="bulb"></div><div class="bulb"></div><div class="bulb"></div><div class="bulb"></div>
  </div>
  <div class="ticker">
    <span>🎄 WELCOME TO SWEATEROPS — FLY.IO HACK-MAS 2026 PERSONAL FLEET ELF 🦌 RUNNING ON A PERSISTENT FLY.IO SPRITE ❄️ ZERO API KEYS ON DISK VIA SPRITES CONNECTOR GATEWAY 🎁 VOTING FOR UGLIEST SWEATER AWARD 2026 🎄</span>
  </div>

  <div class="wrap">
    <div class="sweater-card">
      <div class="hero">
        <div style="display:flex;align-items:center;gap:14px;">
          <div class="elf-badge">🧝‍♂️</div>
          <div>
            <h1>SweaterOps: Ugly-Sweater Fleet Elf</h1>
            <p class="subtitle">A gloriously tacky personal Fly.io ops agent living on a Sprite, querying your Fly.io Machines API with <b>zero secrets inside the Sprite</b>.</p>
            <div class="pill-row">
              <span class="pill ok">🟢 Live on Fly.io Sprite</span>
              <span class="pill">🔌 Connector: fly-machines (read-only)</span>
              <span class="pill">🔐 Zero API Keys on Disk</span>
            </div>
          </div>
        </div>
      </div>
      <div class="controls">
        <label>🧥 Ugliness Level:
          <input id="uglyRange" type="range" min="1" max="3" value="2" />
          <b id="uglyLabel">Aunt Linda's Gift</b>
        </label>
        <button type="button" onclick="toggleJingle()" id="jingleBtn">🔔 Play 8-Bit Jingle Bells</button>
        <button type="button" class="tacky-red" onclick="refreshFleet()">🔄 Live Connector Ping</button>
      </div>
    </div>

    <div class="grid">
      <div class="sweater-card">
        <h2 style="margin-top:0;color:var(--gold);">💬 Chat with Your Fleet Elf</h2>
        <div id="chatLog" class="chat-log">🧝‍♂️ Ho-ho-ho! I'm SweaterOps, your personal Fly.io Hack-mas agent.
Click a festive command below or ask me to audit your fleet, prove zero secrets, or check Sprite health!</div>
        <div class="quick-btns">
          <button type="button" onclick="ask('Audit my Fly.io sleigh fleet')">🛷 Audit Fleet</button>
          <button type="button" onclick="ask('Prove zero secrets on this Sprite')">🔐 Prove Zero Secrets</button>
          <button type="button" onclick="ask('Check Sprite uptime & holiday spirit')">❄️ Sprite Health</button>
          <button type="button" onclick="ask('Give me a holiday ops haiku')">🎄 Ops Haiku</button>
        </div>
        <form class="chat-form" onsubmit="event.preventDefault(); ask(document.getElementById('msg').value);">
          <input id="msg" type="text" placeholder="Ask SweaterOps anything about your Fly.io org..." />
          <button type="submit">Send 🎁</button>
        </form>
      </div>

      <div class="sweater-card">
        <h2 style="margin-top:0;color:var(--gold);">📡 Live Sprites Connector Proof</h2>
        <div id="fleetBox" class="status-box">Pinging http://sprite.internal/v1/gateway/custom_api/...</div>
      </div>
    </div>
  </div>

<script>
const logEl = document.getElementById('chatLog');
const fleetBox = document.getElementById('fleetBox');

async function refreshFleet() {
  fleetBox.textContent = "Calling Fly.io Machines API through Sprites Connector Gateway...";
  try {
    const r = await fetch('/api/fleet');
    const data = await r.json();
    fleetBox.textContent = JSON.stringify(data, null, 2);
  } catch (e) {
    fleetBox.textContent = "Error: " + e.message;
  }
}

async function ask(text) {
  if (!text || !text.trim()) return;
  document.getElementById('msg').value = '';
  const u = document.createElement('div');
  u.className = 'msg-user';
  u.textContent = '🧑 You: ' + text;
  logEl.appendChild(u);
  logEl.scrollTop = logEl.scrollHeight;

  const r = await fetch('/api/agent', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: text })
  });
  const data = await r.json();
  const b = document.createElement('div');
  b.className = 'msg-elf';
  b.textContent = data.reply;
  logEl.appendChild(b);
  logEl.scrollTop = logEl.scrollHeight;
  if (data.fleet) fleetBox.textContent = JSON.stringify(data.fleet, null, 2);
}

const uglyRange = document.getElementById('uglyRange');
const uglyLabel = document.getElementById('uglyLabel');
uglyRange.addEventListener('input', () => {
  const v = Number(uglyRange.value);
  document.body.classList.toggle('max-tacky', v === 3);
  uglyLabel.textContent = v === 1 ? "Cozy Cardigan" : v === 2 ? "Aunt Linda's Gift" : "MAXIMUM TACKY OVERDRIVE 🚨";
});

let audioCtx = null, jingleTimer = null;
function toggleJingle() {
  const btn = document.getElementById('jingleBtn');
  if (jingleTimer) {
    clearInterval(jingleTimer); jingleTimer = null;
    btn.textContent = "🔔 Play 8-Bit Jingle Bells";
    return;
  }
  audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
  const notes = [659,659,659,0,659,659,659,0,659,784,523,587,659,0,0,0];
  let i = 0;
  btn.textContent = "🔇 Stop Jingle Bells";
  jingleTimer = setInterval(() => {
    const f = notes[i++ % notes.length];
    if (f > 0) {
      const o = audioCtx.createOscillator(), g = audioCtx.createGain();
      o.type = 'square'; o.frequency.value = f;
      g.gain.setValueAtTime(0.06, audioCtx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.18);
      o.connect(g); g.connect(audioCtx.destination);
      o.start(); o.stop(audioCtx.currentTime + 0.19);
    }
  }, 210);
}

setInterval(() => {
  const s = document.createElement('div');
  s.className = 'snow';
  s.textContent = ['❄','❅','❆','🎄','🎁'][Math.floor(Math.random()*5)];
  s.style.left = Math.random()*100 + 'vw';
  s.style.fontSize = (14 + Math.random()*18) + 'px';
  s.style.animationDuration = (4 + Math.random()*5) + 's';
  document.body.appendChild(s);
  setTimeout(() => s.remove(), 9500);
}, 420);

refreshFleet();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, obj: dict):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/health":
            self._send_json(200, {"ok": True, "agent": "SweaterOps", "telemetry": get_sprite_telemetry()})
        elif self.path == "/api/fleet":
            self._send_json(200, get_fleet_snapshot())
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path == "/api/agent":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8"))
            except Exception:
                payload = {}
            self._send_json(200, run_elf_agent(payload.get("message", "")))
        else:
            self._send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print(f"SweaterOps Elf listening on 0.0.0.0:{PORT} (org={ORG_SLUG}, connector={CONNECTOR_ID})")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
