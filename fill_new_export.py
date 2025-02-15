import zipfile, json, os, re, urllib.request, time

ZIP = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-06-02.pvnExport.zip"

# Load
with zipfile.ZipFile(ZIP) as z:
    data = json.loads(z.read("data.galgames.json"))
    rest_files = {f: z.read(f) for f in z.namelist() if f != "data.galgames.json"}

# Initialize OUT early for incremental saves
OUT = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-06-02.pvnExport.zip"

print(f"Games: {len(data)}")
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
has_b = sum(1 for g in data if "bgm:" in str(g.get("Ids", [None]*3)[2] or "") and "bgm:null" not in str(g.get("Ids", [None]*3)[2] or ""))
print(f"VNDB: {has_v}, BGM: {has_b}")

# Proxy
proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

VNDB = "https://api.vndb.org/kana/vn"

def query_vndb(title):
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+|ai|GPT|gemini|Claude).*", "", title, flags=re.IGNORECASE)
    s = re.sub(r"[（(].*?[）)]", "", s)
    s = s.strip()[:50]
    if len(s) < 3:
        return None
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b, headers={"Content-Type":"application/json","User-Agent":"FILL/2"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            return "v" + rr[0]["id"]
    except:
        pass
    return None

# Browser-confirmed VNDB IDs
BROWSER = {
    "想谈个恋FD1": "v26419",
    "想谈个恋FD2": "v26418",
    "想谈个恋本篇": "v25366",
    "放课后的灰姑娘": "v28283",
    "放学后的灰姑娘-": "v32868",
    "幻圣剑姬": "v52538",
    "公主与欲望": "v61195",
    "Memories Off 7th": "v5690",
    "2白刃闪耀": "v26242",
    "恋狱～月狂病": "v515",
    "若能与你相见": "v15166",
    "丑小鸭与文字祸": "v21667",
    "住在下体": "v23741",
    "次元错位": "v60663",
    "妹天堂2": "v11920",
}

found = 0
failed = 0
for i, g in enumerate(data):
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    # Skip if already has VNDB
    if "vndb:v" in s and "vndb:vv" not in s:
        continue
    
    # Fix double-v
    while "vndb:vv" in s:
        s = s.replace("vndb:vv", "vndb:v")
    
    # Check browser-confirmed
    vid = None
    for key, v in BROWSER.items():
        if key in name:
            vid = v
            break
    
    # If not found, query VNDB API
    if not vid:
        clean = re.sub(r"^\[.*?\]\s*", "", name)
        vid = query_vndb(clean)
        time.sleep(0.2)
    
    if vid:
        bgm_m = re.search(r"bgm:(\d+)", s) if "bgm:" in s else None
        ym_m = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
        b_s = f"bgm:{bgm_m.group(1)}" if bgm_m and bgm_m.group(1) != "null" else "bgm:null"
        y_s = f"ymgal:{ym_m.group(1)}" if ym_m and ym_m.group(1) != "null" else "ymgal:null"
        ids[2] = f"{b_s},vndb:{vid},{y_s},steam:null"
        g["Ids"] = ids
        found += 1
    else:
        failed += 1
    
    if (i + 1) % 30 == 0:
        # Incremental save
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
            zout.writestr("data.galgames.json", json.dumps(data, ensure_ascii=False))
            for fname, content in rest_files.items():
                zout.writestr(fname, content)
        print(f"  saved at {i+1}/{len(data)} ({found} found)")

# Save final
bak = OUT.replace(".pvnExport.zip", ".bak.pvnExport.zip")
if not os.path.exists(bak):
    import shutil
    shutil.copy(OUT, bak)

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
    zout.writestr("data.galgames.json", json.dumps(data, ensure_ascii=False))
    for fname, content in rest_files.items():
        zout.writestr(fname, content)

has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
print(f"\nDone: {found} found, {failed} failed")
print(f"VNDB: {has_v}/{len(data)}")
print(f"Saved: {OUT}")
