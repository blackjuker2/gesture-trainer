#!/usr/bin/env python3
"""
Gesture Drawing Trainer - random Danbooru poses on a timer.

Run:   python gesture_trainer.py
Then the app opens at http://127.0.0.1:8765 (only reachable from your own PC).

Needs only Python 3.8+ (standard library, nothing to install).

Optional - a Danbooru account raises the server-side tag limit (anonymous = 2 tags):
  Windows (PowerShell):  $env:DANBOORU_LOGIN="name"; $env:DANBOORU_API_KEY="key"; python gesture_trainer.py
  Linux / macOS:         DANBOORU_LOGIN=name DANBOORU_API_KEY=key python3 gesture_trainer.py
Extra tags beyond the limit are still applied, just filtered locally instead.
"""
import json
import os
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("GESTURE_PORT", "8765"))
LOGIN = os.environ.get("DANBOORU_LOGIN", "")
API_KEY = os.environ.get("DANBOORU_API_KEY", "")
UA = "GestureDrawingTrainer/1.0 (personal drawing practice)"
API = "https://danbooru.donmai.us/posts.json"


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    return urllib.request.urlopen(req, timeout=timeout)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, code, body, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        q = urllib.parse.parse_qs(url.query)
        try:
            if url.path == "/":
                self.send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8", {"Cache-Control": "no-store"})
            elif url.path == "/api/posts":
                self.posts(q)
            elif url.path == "/img":
                self.image(q)
            else:
                self.send(404, b"not found", "text/plain")
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:  # network errors etc.
            try:
                self.send(502, json.dumps({"message": str(e)}).encode(), "application/json")
            except Exception:
                pass

    def posts(self, q):
        params = {"tags": q.get("tags", [""])[0], "limit": "100", "random": "true"}
        if LOGIN and API_KEY:
            params.update(login=LOGIN, api_key=API_KEY)
        target = API + "?" + urllib.parse.urlencode(params)
        try:
            with fetch(target) as r:
                body, code = r.read(), r.status
        except urllib.error.HTTPError as e:
            body, code = e.read(), e.code
        self.send(code, body, "application/json", {"Cache-Control": "no-store"})

    def image(self, q):
        src = q.get("u", [""])[0]
        p = urllib.parse.urlsplit(src)
        host = p.hostname or ""
        if p.scheme != "https" or not (host == "donmai.us" or host.endswith(".donmai.us")):
            return self.send(400, b"image host not allowed", "text/plain")
        with fetch(src, timeout=60) as r:
            body = r.read()
            ctype = r.headers.get("Content-Type", "image/jpeg")
        self.send(200, body, ctype, {"Cache-Control": "max-age=86400"})


PAGE = r"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gesture Trainer</title>
<style>
/* VOICE quiet studio, out of the way while you draw
   IDEA a figure-drawing class timer: model on the stand, clock on the wall
   PICTURE the reference image itself, as large as the screen allows
   COLOUR charcoal ground, paper white, one vermilion accent for time
   TYPE system UI, big tabular timer */
:root{color-scheme:dark;--bg:#151517;--panel:#1f1f23;--line:#33333a;--ink:#ecebe6;--dim:#9a99a0;--acc:#ff5a36}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
button,input,select{font:inherit;color:inherit}
button{cursor:pointer}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.hide{display:none!important}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style></head><body>

<style>
#setup{max-width:880px;margin:0 auto;padding:clamp(24px,4vw,56px) 18px 60px}
h1{font-size:clamp(32px,5vw,46px);line-height:1.05;margin:0 0 6px;letter-spacing:-.02em}
.sub{color:var(--dim);margin:0 0 28px}
fieldset{border:1px solid var(--line);border-radius:14px;padding:18px 18px 20px;margin:0 0 18px;background:var(--panel)}
legend{padding:0 8px;font-weight:650}
.row{display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid var(--line);background:transparent;border-radius:999px;padding:9px 15px;min-height:44px}
.chip[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
label.f{display:block;margin:14px 0 6px;color:var(--dim);font-size:14px}
input[type=text],input[type=number],select{width:100%;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:11px 12px;font-size:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr));gap:4px 16px}
.chk{display:flex;align-items:center;gap:10px;min-height:44px}
.chk input{width:20px;height:20px;accent-color:var(--acc)}
.hint{color:var(--dim);font-size:13px;margin:6px 0 0}
#go{display:block;width:100%;margin-top:22px;padding:16px;border:0;border-radius:14px;background:var(--acc);color:#fff;font-size:19px;font-weight:700}
.keys{color:var(--dim);font-size:13px;margin-top:16px;text-align:center}
kbd{border:1px solid var(--line);border-radius:5px;padding:1px 6px;font-size:12px}
</style>
<main id="setup">
  <h1>Gesture Trainer</h1>
  <p class="sub">Random Danbooru poses, one at a time, on a timer.</p>

  <fieldset><legend>Time per pose</legend>
    <div class="row" id="times"></div>
    <label class="f" for="custom">Custom (seconds)</label>
    <input type="number" id="custom" min="5" max="3600" step="5" placeholder="e.g. 45">
  </fieldset>

  <fieldset><legend>Session length</legend>
    <div class="row" id="counts"></div>
  </fieldset>

  <fieldset><legend>Pose tags</legend>
    <div class="row" id="poses"></div>
    <p class="hint">Each image matches one of the selected poses (picked at random per batch). Select none for any pose.</p>
  </fieldset>

  <fieldset><legend>Filters</legend>
    <label class="f" for="inc">Must include tags (comma separated)</label>
    <input type="text" id="inc" placeholder="e.g. 1girl, sword, long hair" autocomplete="off">
    <label class="f" for="exc">Exclude tags (comma separated)</label>
    <input type="text" id="exc" autocomplete="off">
    <div class="grid" style="margin-top:10px">
      <label class="chk"><input type="checkbox" id="solo"> Single figure (solo)</label>
      <label class="chk"><input type="checkbox" id="full"> Full body only</label>
      <label class="chk"><input type="checkbox" id="sound"> Sound cues</label>
      <label class="chk"><input type="checkbox" id="gray"> Start in grayscale</label>
    </div>
    <div class="grid">
      <div><label class="f" for="rating">Ratings</label>
        <select id="rating"><option value="g">General only</option><option value="gs">General + sensitive</option></select></div>
      <div><label class="f" for="score">Minimum score</label>
        <input type="number" id="score" min="0" step="5"></div>
    </div>
    <p class="hint">Tags use Danbooru names; spaces become underscores. Higher minimum score = better-known, usually cleaner art, but fewer matches.</p>
  </fieldset>

  <button id="go">Start session</button>
  <p class="keys"><kbd>Space</kbd> pause · <kbd>→</kbd> skip · <kbd>←</kbd> previous · <kbd>F</kbd> flip · <kbd>G</kbd> grayscale · <kbd>Esc</kbd> end</p>
</main>

<style>
#play{position:fixed;inset:0;display:grid;grid-template-rows:4px 1fr auto;background:#0c0c0d}
#bar{height:4px;background:var(--acc);width:100%;transform-origin:left;transform:scaleX(1)}
#stage{position:relative;display:grid;place-items:center;overflow:hidden}
#pic{max-width:100%;max-height:100%;object-fit:contain;transition:filter .2s}
#pic.flip{transform:scaleX(-1)}#pic.gray{filter:grayscale(1)}
#msg{position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:24px;color:var(--dim)}
#msg b{display:block;color:var(--ink);font-size:20px;margin-bottom:6px}
#hud{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 14px;background:var(--panel);border-top:1px solid var(--line)}
#clock{font-size:30px;font-weight:700;font-variant-numeric:tabular-nums;min-width:96px}
#clock.low{color:var(--acc)}
#count{color:var(--dim);font-variant-numeric:tabular-nums;margin-right:auto}
.hb{min-width:44px;min-height:44px;padding:0 14px;border:1px solid var(--line);border-radius:10px;background:transparent}
.hb[aria-pressed=true]{background:var(--ink);color:var(--bg)}
#src{color:var(--dim);font-size:13px;text-decoration:none;padding:0 6px}
@media(max-width:600px){#clock{font-size:24px;min-width:76px}#src{display:none}}
</style>
<section id="play" class="hide">
  <div id="bar"></div>
  <div id="stage"><img id="pic" alt="Pose reference"><div id="msg" class="hide"></div></div>
  <div id="hud">
    <span id="clock">0:00</span><span id="count"></span>
    <a id="src" target="_blank" rel="noopener">source</a>
    <button class="hb" id="bPrev" title="Previous (←)">◀</button>
    <button class="hb" id="bPause" title="Pause (Space)">Pause</button>
    <button class="hb" id="bNext" title="Skip (→)">▶</button>
    <button class="hb" id="bFlip" title="Flip (F)" aria-pressed="false">Flip</button>
    <button class="hb" id="bGray" title="Grayscale (G)" aria-pressed="false">Gray</button>
    <button class="hb" id="bEnd" title="End (Esc)">End</button>
  </div>
</section>

<style>
#done{max-width:1100px;margin:0 auto;padding:clamp(24px,4vw,56px) 18px 60px}
#done h2{font-size:clamp(28px,4vw,40px);line-height:1.05;margin:0 0 6px}
#thumbs{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:22px 0}
#thumbs a{display:block;aspect-ratio:3/4;background:var(--panel);border-radius:10px;overflow:hidden}
#thumbs img{width:100%;height:100%;object-fit:cover}
#again{padding:14px 22px;border:0;border-radius:12px;background:var(--acc);color:#fff;font-weight:700;font-size:17px}
</style>
<section id="done" class="hide">
  <h2>Session finished</h2>
  <p class="sub" id="sum"></p>
  <div id="thumbs"></div>
  <button id="again">Back to settings</button>
</section>

<script>
{
const $ = id => document.getElementById(id);
const TIMES = [[30,"30 s"],[60,"1 min"],[120,"2 min"],[300,"5 min"],[600,"10 min"]];
const COUNTS = [[5,"5"],[10,"10"],[20,"20"],[40,"40"],[0,"Unlimited"]];
const POSES = [["dynamic_pose","Dynamic pose"],["action","Action"],["fighting_stance","Fighting stance"],["jumping","Jumping"],["running","Running"],["dancing","Dancing"],["midair","Midair"],["stretching","Stretching"],["contrapposto","Contrapposto"],["foreshortening","Foreshortening"],["from_below","From below"],["from_above","From above"],["kneeling","Kneeling"],["squatting","Squatting"],["sitting","Sitting"],["lying","Lying"],["arched_back","Arched back"],["leaning_forward","Leaning forward"],["looking_back","Looking back"],["outstretched_arms","Arms outstretched"]];
const DEFAULT_EXC = "comic, multiple_views, 4koma, chibi, text_focus, character_sheet";
const IMG_EXT = new Set(["jpg","jpeg","png","webp","gif"]);

const defaults = {secs:60, count:20, poses:["dynamic_pose","action","fighting_stance","jumping"], inc:"", exc:DEFAULT_EXC, solo:true, full:true, sound:true, gray:false, rating:"g", score:10};
let S = {...defaults};
try { Object.assign(S, JSON.parse(localStorage.getItem("gestureSettings") || "{}")); } catch(e) {}
const save = () => { try { localStorage.setItem("gestureSettings", JSON.stringify(S)); } catch(e) {} };

function chips(el, items, isOn, onClick) {
  el.innerHTML = "";
  for (const [v, label] of items) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "chip"; b.textContent = label;
    b.setAttribute("aria-pressed", isOn(v));
    b.onclick = () => { onClick(v); renderSetup(); save(); };
    el.appendChild(b);
  }
}
function renderSetup() {
  chips($("times"), TIMES, v => S.secs === v, v => { S.secs = v; $("custom").value = ""; });
  chips($("counts"), COUNTS, v => S.count === v, v => { S.count = v; });
  chips($("poses"), POSES, v => S.poses.includes(v), v => {
    S.poses = S.poses.includes(v) ? S.poses.filter(x => x !== v) : [...S.poses, v];
  });
}
$("custom").value = TIMES.some(t => t[0] === S.secs) ? "" : S.secs;
$("inc").value = S.inc; $("exc").value = S.exc; $("solo").checked = S.solo; $("full").checked = S.full;
$("sound").checked = S.sound; $("gray").checked = S.gray; $("rating").value = S.rating; $("score").value = S.score;
renderSetup();

const tagList = s => s.split(",").map(t => t.trim().toLowerCase().replace(/\s+/g, "_")).filter(Boolean);
const pick = a => a[Math.floor(Math.random() * a.length)];

// ---------- fetching ----------
let maxTags = 6, queue = [], seen = new Set(), refilling = null, cfg = null;

function requiredOk(p) {
  const url = p.large_file_url || p.file_url;
  if (!url || p.is_deleted || p.is_banned || !IMG_EXT.has((p.file_ext || "").toLowerCase())) return false;
  if (!cfg.ratings.includes(p.rating)) return false;
  if ((p.score || 0) < cfg.score) return false;
  const tags = new Set((p.tag_string || "").split(" "));
  if (cfg.inc.some(t => !tags.has(t))) return false;
  if (cfg.exc.some(t => tags.has(t))) return false;
  if (cfg.solo && !tags.has("solo")) return false;
  if (cfg.full && !tags.has("full_body")) return false;
  if (cfg.poses.length && !cfg.poses.some(t => tags.has(t))) return false;
  return true;
}

async function search() {
  const inc = [...cfg.inc].sort(() => Math.random() - .5);
  const wanted = [];
  if (cfg.poses.length) wanted.push(pick(cfg.poses));
  if (inc.length) wanted.push(inc.shift());
  wanted.push(cfg.ratings.length === 1 ? "rating:g" : "rating:g,s");
  wanted.push(...inc);
  if (cfg.full) wanted.push("full_body");
  if (cfg.solo) wanted.push("solo");
  for (;;) {
    const tags = wanted.slice(0, maxTags).join(" ");
    const r = await fetch("/api/posts?tags=" + encodeURIComponent(tags));
    if (r.status === 422 && maxTags > 1) { maxTags--; continue; }  // over the account's tag limit
    const data = await r.json().catch(() => null);
    if (!r.ok) throw new Error((data && (data.message || data.error)) || ("Danbooru answered " + r.status));
    return Array.isArray(data) ? data : [];
  }
}

function refill() {
  if (refilling) return refilling;
  refilling = (async () => {
    for (let tries = 0; queue.length < 5 && tries < 8; tries++) {
      for (const p of await search()) if (!seen.has(p.id) && requiredOk(p)) { seen.add(p.id); queue.push(p); }
    }
  })().finally(() => { refilling = null; });
  return refilling;
}
const imgUrl = u => "/img?u=" + encodeURIComponent(u);
function preload() { if (queue[0]) new Image().src = imgUrl(queue[0].large_file_url || queue[0].file_url); }

// ---------- sound ----------
let ac = null;
function beep(freq, dur, vol = .12) {
  if (!S.sound || !ac) return;
  const o = ac.createOscillator(), g = ac.createGain();
  o.frequency.value = freq; o.type = "sine"; o.connect(g); g.connect(ac.destination);
  const t = ac.currentTime; g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  o.start(t); o.stop(t + dur);
}

// ---------- session ----------
let hist = [], cur = -1, remaining = 0, running = false, paused = false, lastT = 0, lastBeep = -1, loadToken = 0;

function fmt(s) { s = Math.max(0, Math.ceil(s)); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); }
function hud() {
  $("clock").textContent = fmt(remaining);
  $("clock").classList.toggle("low", remaining <= 5 && running);
  $("bar").style.transform = "scaleX(" + (S.secs ? remaining / S.secs : 0) + ")";
  $("count").textContent = (cur + 1) + (S.count ? " / " + S.count : "");
  $("bPause").textContent = paused ? "Resume" : "Pause";
}
function message(title, text) {
  const m = $("msg"); m.innerHTML = "";
  if (!title) { m.classList.add("hide"); return; }
  const d = document.createElement("div"), b = document.createElement("b");
  b.textContent = title; d.appendChild(b); d.appendChild(document.createTextNode(text || "")); m.appendChild(d);
  m.classList.remove("hide");
}
function tick(t) {
  if (!$("play").classList.contains("hide")) requestAnimationFrame(tick);
  if (running && !paused) {
    remaining -= (t - lastT) / 1000;
    const whole = Math.ceil(remaining);
    if (whole <= 3 && whole >= 1 && whole !== lastBeep) { lastBeep = whole; beep(660, .12); }
    if (remaining <= 0) { running = false; beep(880, .35, .18); next(); }
  }
  lastT = t; hud();
}

function show(p) {
  running = false; remaining = S.secs; lastBeep = -1;
  const token = ++loadToken, pic = $("pic");
  message("Loading…", "");
  pic.onload = () => { if (token !== loadToken) return; message(); running = true; };
  pic.onerror = () => { if (token !== loadToken) return; hist.splice(cur, 1); cur--; next(); };
  pic.src = imgUrl(p.large_file_url || p.file_url);
  $("src").href = "https://danbooru.donmai.us/posts/" + encodeURIComponent(p.id);
  preload(); hud();
}

async function next() {
  if (cur < hist.length - 1) { cur++; return show(hist[cur]); }
  if (S.count && hist.length >= S.count) return finish();
  running = false;
  if (!queue.length) {
    message("Finding poses…", "");
    try { await refill(); }
    catch (e) { return message("Couldn't reach Danbooru", " " + e.message + ". Check your connection, then press ▶ to retry."); }
    if (!queue.length) return message("No matches", " Nothing matched these filters. Try fewer tags, a lower minimum score, or more poses. Press Esc for settings.");
  }
  hist.push(queue.shift()); cur = hist.length - 1; show(hist[cur]);
  refill().catch(() => {});
}
function prev() { if (cur > 0) { cur--; show(hist[cur]); } }

function start() {
  const c = parseInt($("custom").value, 10);
  if (c >= 5) S.secs = c;
  Object.assign(S, { inc: $("inc").value, exc: $("exc").value, solo: $("solo").checked, full: $("full").checked,
    sound: $("sound").checked, gray: $("gray").checked, rating: $("rating").value, score: Math.max(0, parseInt($("score").value, 10) || 0) });
  save();
  cfg = { inc: tagList(S.inc), exc: tagList(S.exc), poses: [...S.poses], solo: S.solo, full: S.full,
    ratings: S.rating === "gs" ? ["g", "s"] : ["g"], score: S.score };
  try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); } catch (e) { ac = null; }
  queue = []; seen = new Set(); hist = []; cur = -1; paused = false;
  setToggle("bGray", S.gray); setToggle("bFlip", false);
  $("setup").classList.add("hide"); $("done").classList.add("hide"); $("play").classList.remove("hide");
  lastT = performance.now(); requestAnimationFrame(tick);
  next();
}
function finish() {
  running = false; ++loadToken;
  $("play").classList.add("hide"); $("done").classList.remove("hide");
  const shown = hist.slice(0, cur + 1);
  $("sum").textContent = shown.length + " pose" + (shown.length === 1 ? "" : "s") + " at " + fmt(S.secs) + " each. Click any to open its Danbooru page.";
  const box = $("thumbs"); box.innerHTML = "";
  for (const p of shown) {
    const a = document.createElement("a"), im = document.createElement("img");
    a.href = "https://danbooru.donmai.us/posts/" + encodeURIComponent(p.id); a.target = "_blank"; a.rel = "noopener";
    im.loading = "lazy"; im.alt = "Pose " + p.id; im.src = imgUrl(p.preview_file_url || p.large_file_url);
    a.appendChild(im); box.appendChild(a);
  }
}
function setToggle(id, on) {
  $(id).setAttribute("aria-pressed", on);
  $("pic").classList.toggle(id === "bGray" ? "gray" : "flip", on);
}
const toggle = id => setToggle(id, $(id).getAttribute("aria-pressed") !== "true");

$("go").onclick = start;
$("again").onclick = () => { $("done").classList.add("hide"); $("setup").classList.remove("hide"); renderSetup(); };
$("bNext").onclick = () => next();
$("bPrev").onclick = prev;
$("bPause").onclick = () => { paused = !paused; hud(); };
$("bFlip").onclick = () => toggle("bFlip");
$("bGray").onclick = () => toggle("bGray");
$("bEnd").onclick = finish;
document.addEventListener("keydown", e => {
  if ($("play").classList.contains("hide")) return;
  const k = e.key;
  if (k === " ") { e.preventDefault(); paused = !paused; hud(); }
  else if (k === "ArrowRight") next();
  else if (k === "ArrowLeft") prev();
  else if (k === "f" || k === "F") toggle("bFlip");
  else if (k === "g" || k === "G") toggle("bGray");
  else if (k === "Escape") finish();
});
}
</script>
</body></html>
"""


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"Gesture Trainer running at {url}  (Ctrl+C to stop)")
    if LOGIN and API_KEY:
        print(f"Using Danbooru account: {LOGIN}")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
