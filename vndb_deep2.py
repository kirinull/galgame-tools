import json, urllib.request, time, re

P = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvexport\data.galgames.json"
with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

VNDB = "https://api.vndb.org/kana/vn"

# All games without VNDB
no_vndb = []
for g in data:
    ids = g.get("Ids", [])
    id_str = ids[2] if len(ids) > 2 and ids[2] else ""
    if "vndb:v" not in str(id_str):
        name_val = g.get("Name", {}).get("Value", "")
        clean = re.sub(r"^\[.*?\]\s*", "", name_val)
        clean = re.sub(r"\s*\{v\d+\}$", "", clean).strip()
        no_vndb.append((name_val, clean))

print(f"Games without VNDB: {len(no_vndb)}")

def query(title):
    for attempt in range(3):
        try:
            body = json.dumps({"filters": ["search", "=", title], "fields": "id,title,developers.name", "results": 1})
            req = urllib.request.Request(VNDB, data=body.encode(), headers={"Content-Type": "application/json", "User-Agent": "D2/1"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                d = json.loads(resp.read())
            rr = d.get("results", [])
            if rr:
                return rr[0]
        except:
            if attempt < 2:
                time.sleep(1)
    return None

found_map = {}

for name_val, clean in no_vndb:
    # Strategy 1: direct clean name
    result = query(clean)
    
    # Strategy 2: try shorter / English parts
    if not result:
        # Try first few words
        short = re.sub(r"[（(].*?[）)]", "", clean)
        short = re.sub(r"[/／].*$", "", short)
        short = re.sub(r"\s+", " ", short).strip()[:30]
        if short != clean:
            result = query(short)
    
    if result:
        vid = result["id"]
        title = result["title"]
        devs = result.get("developers", [])
        dev = devs[0]["name"] if devs else "?"
        found_map[clean] = (vid, title, dev)
        print(f"OK: {clean[:30]:30s} -> {vid} [{dev}]")
    else:
        print(f"FAIL: {clean[:40]}")
    
    time.sleep(0.25)

print(f"\nFound: {len(found_map)}")

# Update data
for g in data:
    name_val = g.get("Name", {}).get("Value", "")
    clean = re.sub(r"^\[.*?\]\s*", "", name_val)
    clean = re.sub(r"\s*\{v\d+\}$", "", clean).strip()
    
    if clean in found_map:
        vid, title, dev = found_map[clean]
        ids = g.get("Ids", [])
        while len(ids) < 3:
            ids.append(None)
        id_str = ids[2] if ids[2] and isinstance(ids[2], str) else ""
        if "vndb:null" in id_str:
            ids[2] = id_str.replace("vndb:null", f"vndb:{vid}")
        elif "vndb:v" not in id_str:
            ids[2] = f"bgm:null,vndb:{vid},ymgal:null,steam:null"
        g["Ids"] = ids
        
        # Also update developer if missing
        if dev and g.get("Developer", {}).get("Value", "") in ("——", "", None):
            g["Developer"]["Value"] = dev

with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

# Re-count
has = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
print(f"\nFinal VNDB count: {has}/{len(data)}")
