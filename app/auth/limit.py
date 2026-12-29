"""Slow down password and code guessing. Counts are kept in memory."""
import math
import time

from flask import render_template_string, request, url_for
from flask_login import current_user

from . import auth_bp

WINDOW = 15 * 60  # seconds
LIMITS = {"auth.forgot": 5, "auth.reset": 10, "auth.login": 5, "auth.register": 5, "auth.verify": 10}
attempts = {}

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Please wait | VaultX</title>
<style>
  body { margin:0; min-height:100vh; display:grid; place-items:center; color:#e2e8f0; font-family:Inter,system-ui,sans-serif;
         background:radial-gradient(circle at 25% 20%,#15294a,transparent 55%),radial-gradient(circle at 80% 85%,#0b3b4a,transparent 50%),#020617; }
  main { text-align:center; padding:22px 24px; width:min(640px,86vw); border-radius:28px;
         background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.1); box-shadow:0 30px 80px rgba(0,0,0,.45); }
  .ring { position:relative; width:220px; height:220px; margin:10px auto; zoom:.75; }
  canvas { width:100%; margin-top:10px; border-radius:16px; background:#06101f; border:1px solid rgba(56,189,248,.25); touch-action:none; cursor:pointer; }
  svg { transform:rotate(-90deg); }
  circle { fill:none; stroke-width:10; }
  .bg { stroke:rgba(255,255,255,.08); }
  #bar { stroke:#38bdf8; stroke-linecap:round; stroke-dasharray:628.3; filter:drop-shadow(0 0 8px #38bdf8); transition:stroke-dashoffset 1s linear; }
  #time { position:absolute; inset:0; display:grid; place-items:center; font-size:48px; font-weight:700; font-variant-numeric:tabular-nums; }
  p { color:#94a3b8; line-height:1.6; }
  a { display:none; margin-top:14px; padding:13px 30px; border-radius:999px; background:#2563eb; color:#fff; text-decoration:none; font-weight:600; }
</style>
<main>
  <h1>Vault locked for a moment</h1>
  <p>Too many attempts. This protects your account.</p>
  <div class="ring">
    <svg width="220" height="220"><circle class="bg" cx="110" cy="110" r="100"/><circle id="bar" cx="110" cy="110" r="100"/></svg>
    <div id="time" role="timer"></div>
  </div>
  <p id="note">You can try again when the timer ends.</p>
  <a id="back" href="{{ back }}">Try again</a>
  <canvas id="game" width="600" height="260" aria-label="Crack the Vault game"></canvas>
  <p>Crack the Vault: press Space or tap when the pointer is on the gold notch.</p>
</main>
<script>
  const total = {{ window }}, end = Date.now() + {{ seconds }} * 1000;
  function tick() {
    const left = Math.max(0, Math.ceil((end - Date.now()) / 1000));
    time.textContent = String(Math.floor(left / 60)).padStart(2, '0') + ':' + String(left % 60).padStart(2, '0');
    bar.style.strokeDashoffset = 628.3 * (1 - left / total);
    if (left) return setTimeout(tick, 250);
    note.textContent = 'You can try again now.';
    back.style.display = 'inline-block';
  }
  tick();

  // Crack the Vault: stop the dial pointer on the gold notch
  const g = game.getContext('2d'), TAU = Math.PI * 2, CX = 300, CY = 130, R = 92;
  let angle, target, dir, speed, pins, vault, state = 'ready', last = 0, flash = 0, best = 0;
  try { best = +localStorage.getItem('vault-best') || 0; } catch {}

  const width = () => Math.max(0.2, 0.5 - vault * 0.04);
  const move = () => { target = (angle + dir * (1.6 + Math.random() * 3) + TAU * 2) % TAU; };
  function reset() { angle = 0; dir = 1; speed = 2; pins = 0; vault = 0; move(); }

  function press() {
    if (state !== 'run') { reset(); state = 'run'; return; }
    const off = Math.abs(Math.atan2(Math.sin(angle - target), Math.cos(angle - target)));
    if (off > width() / 2 + 0.05) { state = 'over'; return; }
    flash = 0.4;
    dir = -dir;
    speed += 0.12;
    if (++pins === 3) {
      pins = 0;
      vault += 1;
      best = Math.max(best, vault);
      try { localStorage.setItem('vault-best', best); } catch {}
    }
    move();
  }
  addEventListener('keydown', e => {
    if (e.code === 'Space') { e.preventDefault(); if (!e.repeat) press(); }
  });
  game.addEventListener('pointerdown', press);

  function arc(r, from, to, color, size) {
    g.beginPath(); g.arc(CX, CY, r, from - TAU / 4, to - TAU / 4);
    g.strokeStyle = color; g.lineWidth = size; g.stroke();
  }

  function frame(now) {
    const dt = Math.min((now - last) / 1000, 0.035);
    last = now;
    flash = Math.max(0, flash - dt);
    if (state === 'run') angle = (angle + dir * speed * dt + TAU) % TAU;

    g.clearRect(0, 0, 600, 260);
    arc(R + 20, 0, TAU, '#1e3a5f', 6);
    arc(R, 0, TAU, flash ? '#134e4a' : '#0f2540', 24);
    for (let i = 0; i < 40; i++) arc(R + 11, i * TAU / 40, i * TAU / 40 + 0.02, '#64748b', i % 5 ? 4 : 10);
    arc(R, target - width() / 2, target + width() / 2, '#fbbf24', 24);
    g.shadowColor = '#38bdf8'; g.shadowBlur = 12;
    g.beginPath(); g.moveTo(CX, CY);
    g.lineTo(CX + Math.sin(angle) * (R + 12), CY - Math.cos(angle) * (R + 12));
    g.strokeStyle = '#38bdf8'; g.lineWidth = 4; g.stroke();
    g.shadowBlur = 0;
    g.fillStyle = '#0b1b30'; g.beginPath(); g.arc(CX, CY, 34, 0, TAU); g.fill();
    for (let i = 0; i < 3; i++) {
      g.fillStyle = i < pins ? '#22c55e' : '#334155';
      g.beginPath(); g.arc(CX - 16 + i * 16, CY, 6, 0, TAU); g.fill();
    }

    g.fillStyle = '#e2e8f0'; g.font = '600 15px system-ui';
    g.textAlign = 'left'; g.fillText('Vaults opened ' + vault, 16, 26);
    g.textAlign = 'right'; g.fillText('Best ' + best, 584, 26);
    g.textAlign = 'center';
    if (state !== 'run') {
      g.fillText(state === 'over' ? 'Alarm triggered' : '3 hits open a vault', 90, CY - 6);
      g.fillText(state === 'over' ? 'Tap to retry' : 'Tap to start', 90, CY + 18);
    }
    requestAnimationFrame(frame);
  }
  reset();
  requestAnimationFrame(frame);
</script>
</html>"""


def keys():
    who = request.form.get("email", "").strip().lower()
    ip = request.remote_addr
    found = [((request.endpoint, ip, who), LIMITS[request.endpoint])] # type: ignore
    if request.endpoint == "auth.login":
        found.append((("any-account", ip), 20))  # type: ignore # one address trying many emails
    return found


@auth_bp.before_request
def check_limit():
    if request.method != "POST" or request.endpoint not in LIMITS:
        return None
    now = time.time()
    for key, limit in keys():
        recent = [t for t in attempts.get(key, []) if now - t < WINDOW]
        attempts[key] = recent
        if len(recent) >= limit:
            seconds = math.ceil(WINDOW - (now - recent[-limit]))
            page = render_template_string(PAGE, seconds=seconds, window=WINDOW,
                                          back=url_for(request.endpoint))
            return page, 429, {"Retry-After": str(seconds)}
    for key, _ in keys():
        attempts[key].append(now)
    return None


@auth_bp.after_request
def forgive_success(response):
    if request.method == "POST" and request.endpoint == "auth.login" and current_user.is_authenticated:
        attempts.pop(keys()[0][0], None)
    return response