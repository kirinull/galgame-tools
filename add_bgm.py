import json, re, os, urllib.request, time

P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"
with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

BGM_API = "https://api.bgm.tv"

def search_bgm(name):
    """Search Bangumi for a game, return subject_id or None"""
    # Clean for search
    clean = re.sub(r"^\[.*?\]\s*", "", name)
    clean = re.sub(r"\s*\{v\d+\}$", "", clean)
    clean = re.sub(r"\s*(ai|GPT|gemini|Claude|汉化|官中|机翻|无修正|HD|4K|FHD|STEAM).*", "", clean, flags=re.IGNORECASE)
    clean = clean.strip()[:40]
    if len(clean) < 2:
        return None
    
    url = f"{BGM_API}/search/subject/{urllib.request.quote(clean)}?type=4&responseGroup=small&max_results=1"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PotatoVN/1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            d = json.loads(resp.read())
        results = d.get("list", [])
        if results:
            return str(results[0]["id"])
    except Exception as e:
        pass
    return None

# Count games needing BGM
need_bgm = 0
for g in data:
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] and isinstance(ids[2], str) else ""
    if "bgm:null" in s or "bgm:" not in s:
        need_bgm += 1

print(f"Need BGM: {need_bgm}/{len(data)}")

# Do a test batch of 10
test_count = 0
for g in data[:10]:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    if "bgm:null" not in s and "bgm:" in s:
        continue
    
    bgm_id = search_bgm(name)
    if bgm_id:
        ids[2] = f"bgm:{bgm_id},vndb:null,ymgal:null,steam:null"
        if "vndb:v" in s:
            # Preserve existing VNDB
            v = re.search(r"vndb:v(\d+)", s)
            ym = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
            ym_str = f",ymgal:{ym.group(1)}" if ym else ",ymgal:null"
            ids[2] = f"bgm:{bgm_id},vndb:v{v.group(1)}{ym_str},steam:null"
        g["Ids"] = ids
        test_count += 1
        print(f"  BGM {bgm_id}: {name[:40]}")
    time.sleep(0.3)

print(f"\nTest: {test_count} found")
