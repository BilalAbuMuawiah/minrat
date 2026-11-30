import json, os, urllib.request, zipfile

PORT = os.environ.get("SERVER_PORT", "3346")
API = "https://net-secondary.web.minecraft-services.net/api/v1.0/download/links"
UA = {"User-Agent": "Mozilla/5.0"}

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()

if not os.path.exists("bedrock_server"):
    links = json.loads(get(API))["result"]["links"]
    url = next(l["downloadUrl"] for l in links if l["downloadType"] == "serverBedrockLinux")
    print("Download:", url, flush=True)
    open("bds.zip", "wb").write(get(url))
    zipfile.ZipFile("bds.zip").extractall(".")
    os.remove("bds.zip")
    os.chmod("bedrock_server", 0o755)

if os.path.exists("server.properties"):
    out = []
    for line in open("server.properties").read().splitlines():
        if line.startswith("server-port="):
            line = f"server-port={PORT}"
        elif line.startswith("server-portv6="):
            line = f"server-portv6={int(PORT) + 1}"
        out.append(line)
    open("server.properties", "w").write("\n".join(out) + "\n")

os.execve("./bedrock_server", ["./bedrock_server"], dict(os.environ, LD_LIBRARY_PATH="."))
