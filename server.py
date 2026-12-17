"""JARVIS: local server for the dashboard. Run START_JARVIS.bat."""
import json, os, sys, threading, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ROOT = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config, skills, sysctl, brain, psutil   # noqa: E402

skills.TITLE = config.USER_TITLE
PORT = 8780
pending = None
psutil.cpu_percent(interval=None)

def stats():
    b = psutil.sensors_battery()
    try: disk = psutil.disk_usage(os.path.abspath(os.sep)).percent
    except Exception: disk = 0
    return {"cpu": psutil.cpu_percent(interval=None), "ram": psutil.virtual_memory().percent, "disk": disk,
            "battery": b.percent if b else None, "plugged": b.power_plugged if b else None}

def weather_text():
    try:
        import requests, urllib.parse
        return requests.get("https://wttr.in/" + urllib.parse.quote(config.CITY or "") + "?format=%l:+%C,+%t", timeout=6).text.strip()
    except Exception:
        return "Weather offline"

def process(text):
    global pending
    low = text.lower().strip()
    if pending:
        if any(w in low for w in ("yes", "confirm", "do it", "yeah")):
            act, pending = pending, None
            threading.Timer(1.5, sysctl.power, args=(act,)).start()
            return {"reply": "Executing now.", "action": None}
        pending = None
        return {"reply": "Cancelled.", "action": None}
    for fn in (skills.handle, sysctl.handle):
        try:
            r = fn(low)
        except Exception as e:
            r = {"reply": f"That command failed, {config.USER_TITLE}.", "action": None, "error": str(e)}
        if r:
            if r.get("action") == "lock":
                threading.Timer(1.5, sysctl.power, args=("lock",)).start()
            elif r.get("action") in ("confirm_shutdown", "confirm_restart"):
                pending = r["action"].replace("confirm_", "")
            return r
    return {"reply": brain.ask(text), "action": None}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _ok(self):  # blocks other websites / DNS-rebinding from driving this PC
        return self.headers.get("Host", "").split(":")[0] in ("localhost", "127.0.0.1")
    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        elif isinstance(body, str): body = body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store")
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self._ok(): return self._send(403, {"error": "forbidden"})
        if self.path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "hud", "index.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if self.path == "/stats": return self._send(200, stats())
        if self.path == "/weather": return self._send(200, {"text": weather_text()})
        if self.path == "/config": return self._send(200, {"title": config.USER_TITLE, "lang": config.LANGUAGE})
        self._send(404, {"error": "not found"})
    def do_POST(self):
        if not self._ok() or self.headers.get("X-Jarvis") != "1": return self._send(403, {"error": "forbidden"})
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            if self.path == "/command": return self._send(200, process(data["text"]))
            if self.path == "/open" and data["url"].startswith("https://www.youtube.com/"):
                webbrowser.open(data["url"]); return self._send(200, {"ok": True})
        except Exception as e:
            return self._send(200, {"reply": f"Something went wrong, {config.USER_TITLE}.", "error": str(e)})
        self._send(404, {"error": "not found"})

if __name__ == "__main__":
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    except OSError:
        print("JARVIS FINAL is already running - opening it..."); webbrowser.open(f"http://localhost:{PORT}"); sys.exit()
    print(f"JARVIS FINAL running at http://localhost:{PORT}  (close this window to stop)")
    threading.Timer(1.0, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
