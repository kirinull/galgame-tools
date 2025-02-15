import json, re, os, urllib.request, time

P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"
with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

LOG = r"F:\openhanako\galgame_tools\bgm_batch_log.txt"

def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def clean(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n)
    return n.strip()

def search_bgm(name):
    clean_name = re.sub(r"\s*(ai|GPT|gemini|Claude|汉化|官中|机翻|无修正|部分无修正|HD|4K|FHD|STEAM).*", "", name, flags=re.IGNORECASE)
    clean_name = clean_name.strip()[:40]
    if len(clean_name) < 2:
        return None
    
    url = f"https://api.bgm.tv/search/subject/{urllib.request.quote(clean_name)}?type=4&responseGroup=small&max_results=1"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PVN/2"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            d = json.loads(resp.read())
        results = d.get("list", [])
        if results:
            x = results[0]
            return {
                "id": str(x["id"]),
                "name": x.get("name", ""),
                "name_cn": x.get("name_cn", ""),
            }
    except:
        pass
    return None

with open(LOG, "w", encoding="utf-8") as f:
    f.write(f"Starting BGM enrichment for {len(data)} games\n")

found = 0
failed = 0
already = 0

for i, g in enumerate(data):
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    if "bgm:" in s and "bgm:null" not in s:
        already += 1
        continue
    
    name = g.get("Name", {}).get("Value", "")
    cl = clean(name)
    result = search_bgm(cl)
    
    if result:
        bgm_id = result["id"]
        # Build new Ids string preserving existing VNDB and ymgal
        v = re.search(r"vndb:v(\d+)", s)
        ym = re.search(r"ymgal:(\d+)", s)
        
        vndb_str = f"vndb:v{v.group(1)}" if v else "vndb:null"
        ymgal_str = f"ymgal:{ym.group(1)}" if ym and ym.group(1) != "null" else "ymgal:null"
        
        ids[2] = f"bgm:{bgm_id},{vndb_str},{ymgal_str},steam:null"
        g["Ids"] = ids
        found += 1
    else:
        failed += 1
    
    if (i + 1) % 50 == 0:
        log(f"  {i+1}/{len(data)} ({found} BGM found)")
    
    time.sleep(0.25)

log(f"\nDone: {found} BGM found, {failed} not found, {already} already had")

with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

total_bgm = sum(1 for g in data if "bgm:" in str(g.get("Ids", [None]*3)[2] or "") and "bgm:null" not in str(g.get("Ids", [None]*3)[2] or ""))
log(f"Final BGM: {total_bgm}/{len(data)}")
