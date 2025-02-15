import json, urllib.request, ssl

PROXY = "http://127.0.0.1:7897"
VNDB_API = "https://api.vndb.org/kana/vn"

proxy_handler = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
opener = urllib.request.build_opener(proxy_handler)
urllib.request.install_opener(opener)

body = json.dumps({"filters": ["id", "=", "v31136"], "results": 1, "fields": "id, title, alttitle"}).encode("utf-8")
req = urllib.request.Request(VNDB_API, data=body, headers={"Content-Type": "application/json"}, method="POST")

try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    print(json.dumps(data, ensure_ascii=False, indent=2))
except Exception as e:
    print(f"ERROR: {e}")
