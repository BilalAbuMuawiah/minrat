import json, os, re, subprocess, threading, http.server, urllib.request, zipfile
PORT = "19132"
API = "https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})).read()
def claim(): m = re.search(rb"https://playit\.gg/claim/[^\s\x1b]+", open("playit.log", "rb").read() if os.path.exists("playit.log") else b""); return m.group(0).decode() if m else None
ok = lambda s: (s.send_response(200), s.end_headers())
H = type("H", (http.server.BaseHTTPRequestHandler,), {"do_HEAD": ok, "do_GET": lambda s: (s.send_response(302), s.send_header("Location", claim()), s.end_headers()) if s.path == "/claim" and claim() else (ok(s), s.wfile.write(b"ok")), "log_message": lambda s, *a: None})
threading.Thread(target=lambda: http.server.HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), H).serve_forever(), daemon=True).start()
if not os.path.exists("bedrock_server"): url = next(l["downloadUrl"] for l in json.loads(get(API))["result"]["links"] if l["downloadType"] == "serverBedrockLinux"); print("Download:", url, flush=True); open("bds.zip", "wb").write(get(url)); zipfile.ZipFile("bds.zip").extractall("."); os.remove("bds.zip"); os.chmod("bedrock_server", 0o755)
if not os.path.exists("playit"): open("playit", "wb").write(get("https://github.com/playit-cloud/playit-agent/releases/latest/download/playit-linux-amd64")); os.chmod("playit", 0o755)
if os.path.exists("server.properties"): s = open("server.properties").read(); s = re.sub(r"(?m)^server-port=.*$", f"server-port={PORT}", s); s = re.sub(r"(?m)^server-portv6=.*$", f"server-portv6={int(PORT)+1}", s); s = re.sub(r"(?m)^allow-list=.*$", "allow-list=false", s); open("server.properties", "w").write(s)
if os.path.exists("playit.sock"): os.remove("playit.sock")
subprocess.Popen(["./playit", "--socket-path", "/home/container/playit.sock", "--secret-path", "/home/container/.config/playit_gg/playit.toml"])
subprocess.call(["./bedrock_server"], env=dict(os.environ, LD_LIBRARY_PATH="."))
