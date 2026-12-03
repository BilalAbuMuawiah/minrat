import json, os, re, subprocess, threading, http.server, urllib.request, zipfile
API = "https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})).read()
ok = lambda s: (s.send_response(200), s.end_headers())
H = type("H", (http.server.BaseHTTPRequestHandler,), {"do_HEAD": ok, "do_GET": lambda s: (ok(s), s.wfile.write(b"ok")), "log_message": lambda s, *a: None})
threading.Thread(target=lambda: http.server.HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), H).serve_forever(), daemon=True).start()
if not os.path.exists("bedrock_server"): url = next(l["downloadUrl"] for l in json.loads(get(API))["result"]["links"] if l["downloadType"] == "serverBedrockLinux"); print("Download:", url, flush=True); open("bds.zip", "wb").write(get(url)); zipfile.ZipFile("bds.zip").extractall("."); os.remove("bds.zip"); os.chmod("bedrock_server", 0o755)
if not os.path.exists("playit2"): open("playit2", "wb").write(get("https://github.com/playit-cloud/playit-agent/releases/latest/download/playit-linux-amd64")); os.chmod("playit2", 0o755)
s = open("server.properties").read() if os.path.exists("server.properties") else ""
cfg = {"server-port": "19132", "transport": "nethernet", "allow-list": "false"}
u = os.environ.get("UDP_PUBLIC", "")
if ":" in u: ip, rng = u.rsplit(":", 1); cfg["server-udp-ports"] = f"{ip}:{rng}:{rng}"
for k, v in cfg.items(): s = re.sub(rf"(?m)^#?\s*{k}=.*\n?", "", s).rstrip("\n") + f"\n{k}={v}\n"
open("server.properties", "w").write(s)
if os.environ.get("SECRET_KEY"): subprocess.Popen(["./playit2", "--socket-path", "/tmp/playit.sock", "--secret-path", "/tmp/playit.toml"])
else: print("SECRET_KEY belum diisi, playit tidak dijalankan", flush=True)
subprocess.call(["./bedrock_server"], env=dict(os.environ, LD_LIBRARY_PATH="."))
