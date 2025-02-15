"""BGM enrichment - saves after every batch"""
import json, re, os, urllib.request, time

P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"

proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

def search_bgm(name):
    cl = re.sub(r"\s*(ai|GPT|gemini|Claude|汉化|官中|机翻|无修正|部分无修正|HD|4K|FHD|STEAM)\S*", "", name, flags=re.IGNORECASE)
    cl = cl.strip()[:40]
    if len(cl) < 2: return None
    url = f"https://api.bgm.tv/search/subject/{urllib.request.quote(cl)}?type=4&responseGroup=small&max_results=1"
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "PVN/3"})
        with urllib.request.urlopen(r, timeout=12) as resp:
            d = json.loads(resp.read())
        rr = d.get("list", [])
        if rr: return str(rr[0]["id"])
    except: pass
    return None

with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

def clean_name(n):
    return re.sub(r"^\[.*?\]\s*", "", n)

found = 0
for i, g in enumerate(data):
    ids = g.get("Ids", [])
    while len(ids) < 3: ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    if "bgm:" in s and "bgm:null" not in s:
        continue
    
    name = g.get("Name", {}).get("Value", "")
    cl = clean_name(name)
    bgm = search_bgm(cl)
    
    if bgm:
        v = re.search(r"vndb:v(\d+)", s)
        ym = re.search(r"ymgal:(\d+)", s)
        vndb_s = f"vndb:v{v.group(1)}" if v else "vndb:null"
        ym_s = f"ymgal:{ym.group(1)}" if ym and ym.group(1) != "null" else "ymgal:null"
        ids[2] = f"bgm:{bgm},{vndb_s},{ym_s},steam:null"
        g["Ids"] = ids
        found += 1
    
    # Save every 30
    if (i + 1) % 30 == 0:
        with open(P, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        print(f"  saved at {i+1}/393 ({found} BGM)")
    
    time.sleep(0.22)

# Final save
with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

total = sum(1 for g in data if "bgm:" in str(g.get("Ids", [None]*3)[2] or "") and "bgm:null" not in str(g.get("Ids", [None]*3)[2] or ""))
print(f"Done: {total}/393 BGM ({found} new)")
