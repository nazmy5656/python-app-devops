from flask import Flask, jsonify, render_template_string
import datetime
import os
import socket

app = Flask(__name__)

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GitOps API — Runtime Dashboard</title>
  <style>
    :root {
      --bg: #070d19;
      --panel: rgba(15, 23, 42, 0.88);
      --panel-2: rgba(30, 41, 59, 0.65);
      --border: rgba(148, 163, 184, 0.18);
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent-2: #818cf8;
      --ok: #22c55e;
      --ok-bg: rgba(34, 197, 94, 0.14);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      color: var(--text);
      background:
        radial-gradient(900px 500px at 15% -10%, rgba(56, 189, 248, 0.18), transparent 60%),
        radial-gradient(800px 500px at 90% 0%, rgba(129, 140, 248, 0.16), transparent 60%),
        var(--bg);
      display: grid;
      place-items: center;
      padding: 28px;
    }
    .shell {
      width: 100%;
      max-width: 820px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 28px;
      box-shadow: 0 24px 70px rgba(0, 0, 0, 0.55);
      backdrop-filter: blur(12px);
    }
    .top {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }
    .pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 12px;
      border-radius: 999px;
      background: var(--ok-bg);
      color: #86efac;
      border: 1px solid rgba(34, 197, 94, 0.35);
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }
    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--ok);
      box-shadow: 0 0 12px var(--ok);
    }
    h1 {
      margin: 12px 0 6px;
      font-size: 26px;
      letter-spacing: -0.02em;
    }
    .subtitle {
      margin: 0;
      color: var(--muted);
      font-size: 14px;
    }
    .meta-right {
      text-align: right;
      font-size: 12px;
      color: var(--muted);
    }
    .meta-right strong {
      display: block;
      color: var(--text);
      font-size: 13px;
      margin-bottom: 2px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
      margin-top: 20px;
    }
    .card {
      background: var(--panel-2);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
    }
    .label {
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin-bottom: 8px;
    }
    .value {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 13px;
      color: var(--accent);
      word-break: break-all;
    }
    .pipeline {
      margin-top: 18px;
      padding: 14px 16px;
      border-radius: 14px;
      background: rgba(2, 6, 23, 0.55);
      border: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      color: #cbd5e1;
    }
    .step {
      padding: 5px 10px;
      border-radius: 8px;
      background: rgba(56, 189, 248, 0.1);
      border: 1px solid rgba(56, 189, 248, 0.25);
      color: #e0f2fe;
      font-weight: 500;
    }
    .arrow { color: var(--muted); }
    .endpoints {
      margin-top: 18px;
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
    }
    pre {
      margin: 0;
      padding: 14px;
      border-radius: 12px;
      background: #020617;
      border: 1px solid var(--border);
      color: #a5f3fc;
      font-size: 12px;
      overflow-x: auto;
      line-height: 1.5;
    }
    .links {
      display: flex;
      gap: 10px;
      margin-top: 18px;
      flex-wrap: wrap;
    }
    a.btn {
      text-decoration: none;
      font-size: 13px;
      font-weight: 600;
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      color: var(--text);
      background: rgba(30, 41, 59, 0.7);
    }
    a.btn.primary {
      background: linear-gradient(135deg, var(--accent), var(--accent-2));
      color: #061021;
      border: none;
    }
    @media (max-width: 700px) {
      .grid, .endpoints { grid-template-columns: 1fr; }
      .meta-right { text-align: left; }
    }
  </style>
</head>
<body>
  <main class="shell">
    <section class="top">
      <div>
        <span class="pill"><span class="dot"></span> Healthy &amp; Synced</span>
        <h1>Python Flask GitOps API</h1>
        <p class="subtitle">Automated container delivery via Traefik Gateway API &amp; Argo CD</p>
      </div>
      <div class="meta-right">
        <strong>Host: python-app.test.com</strong>
        <span>Cluster: Kind (Kubernetes)</span>
      </div>
    </section>

    <section class="grid">
      <div class="card">
        <div class="label">Environment</div>
        <div class="value">{{ env }}</div>
      </div>
      <div class="card">
        <div class="label">Pod Hostname</div>
        <div class="value">{{ hostname }}</div>
      </div>
      <div class="card">
        <div class="label">Server Time (UTC/Local)</div>
        <div class="value">{{ time }}</div>
      </div>
    </section>

    <section class="pipeline" aria-label="Deployment pipeline">
      <span class="step">GitHub</span><span class="arrow">→</span>
      <span class="step">GitHub Actions</span><span class="arrow">→</span>
      <span class="step">Docker Hub (SHA)</span><span class="arrow">→</span>
      <span class="step">Helm values.yaml</span><span class="arrow">→</span>
      <span class="step">Argo CD</span><span class="arrow">→</span>
      <span class="step">Traefik HTTPRoute</span>
    </section>

    <section class="endpoints">
      <div class="card">
        <div class="label">Live /api/v1/info Payload</div>
        <pre id="info-json">Loading...</pre>
      </div>
      <div class="card">
        <div class="label">Probe &amp; Routing Notes</div>
        <pre>GET /api/v1/healthz  → 200 OK
GET /api/v1/info     → JSON telemetry
Gateway: Traefik HTTPRoute
Sync: Argo CD Auto-Sync</pre>
      </div>
    </section>

    <div class="links">
      <a class="btn primary" href="/api/v1/info">Open /api/v1/info</a>
      <a class="btn" href="/api/v1/healthz">Check /api/v1/healthz</a>
    </div>
  </main>

  <script>
    fetch('/api/v1/info')
      .then(r => r.json())
      .then(data => {
        document.getElementById('info-json').textContent = JSON.stringify(data, null, 2);
      })
      .catch(() => {
        document.getElementById('info-json').textContent = '{"status":"unavailable"}';
      });
  </script>
</body>
</html>
"""


@app.route("/")
def dashboard():
    return render_template_string(
        DASHBOARD_HTML,
        env=os.getenv("APP_ENV", "dev"),
        hostname=socket.gethostname(),
        time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    )


@app.route("/api/v1/info")
def info():
    return jsonify(
        {
            "env": os.getenv("APP_ENV", "dev"),
            "hostname": socket.gethostname(),
            "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    )


@app.route("/api/v1/healthz")
def healthz():
    return jsonify({"status": "up"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)