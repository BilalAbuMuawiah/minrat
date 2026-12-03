import json, os, re, subprocess, threading, time, http.server, urllib.request, urllib.error, zipfile
API = "https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
STATE = {}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})).read()
def pcall(path, body):
    r = urllib.request.Request("https://api.playit.gg" + path, json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    try: return urllib.request.urlopen(r, timeout=30).read().decode()
    except urllib.error.HTTPError as e: return e.read().decode()
    except Exception as e: return "ERR " + str(e)
def claim_flow():
    while True:
        code = os.urandom(5).hex()
        STATE["url"] = "https://playit.gg/claim/" + code
        print("CLAIM LINK:", STATE["url"], flush=True)
        last = ""
        while True:
            t = pcall("/claim/setup", {"code": code, "agent_type": "self-managed", "version": "playit-agent 2.0.2"})
            if t != last: print("API:", t[:200], flush=True); last = t
            if "UserAccepted" in t or "UserRejected" in t or "CodeExpired" in t: break
            time.sleep(3)
        if "UserAccepted" in t:
            m = re.search(r'"secret_key"\s*:\s*"([0-9a-fA-F]+)"', pcall("/claim/exchange", {"code": code}))
            if m: return m.group(1)
        time.sleep(3)
def start_playit():
    key = os.environ.get("SECRET_KEY") or claim_flow()
    open("/tmp/playit.toml", "w").write('secret_key = "' + key.strip() + '"\n')
    print("Claim berhasil, menjalankan playit", flush=True)
    subprocess.Popen(["./playit2", "--socket-path", "/tmp/playit.sock", "--secret-path", "/tmp/playit.toml"])
ok = lambda s: (s.send_response(200), s.end_headers())
H = type("H", (http.server.BaseHTTPRequestHandler,), {"do_HEAD": ok, "do_GET": lambda s: (s.send_response(302), s.send_header("Location", STATE["url"]), s.end_headers()) if s.path == "/claim" and STATE.get("url") else (ok(s), s.wfile.write(b"ok")), "log_message": lambda s, *a: None})
threading.Thread(target=lambda: http.server.HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), H).serve_forever(), daemon=True).start()
if not os.path.exists("bedrock_server"): url = next(l["downloadUrl"] for l in json.loads(get(API))["result"]["links"] if l["downloadType"] == "serverBedrockLinux"); print("Download:", url, flush=True); open("bds.zip", "wb").write(get(url)); zipfile.ZipFile("bds.zip").extractall("."); os.remove("bds.zip"); os.chmod("bedrock_server", 0o755)
if not os.path.exists("playit2"): open("playit2", "wb").write(get("https://github.com/playit-cloud/playit-agent/releases/latest/download/playit-linux-amd64")); os.chmod("playit2", 0o755)
s = open("server.properties").read() if os.path.exists("server.properties") else ""
cfg = {"server-port": "19132", "transport": "nethernet", "allow-list": "false"}
u = os.environ.get("UDP_PUBLIC", "")
if ":" in u: ip, rng = u.rsplit(":", 1); cfg["server-udp-ports"] = f"{ip}:{rng}:{rng}"
for k, v in cfg.items(): s = re.sub(rf"(?m)^#?\s*{k}=.*\n?", "", s).rstrip("\n") + f"\n{k}={v}\n"
open("server.properties", "w").write(s)
threading.Thread(target=start_playit, daemon=True).start()
subprocess.call(["./bedrock_server"], env=dict(os.environ, LD_LIBRARY_PATH="."))
