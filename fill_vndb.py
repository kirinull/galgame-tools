"""Fill VNDB into user zip - writes progress to log"""
import zipfile, json, re, os, urllib.request, time, shutil

LOG = r"F:\openhanako\galgame_tools\fill_progress.txt"

def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")
        f.flush()

# Clear log
with open(LOG, "w", encoding="utf-8") as f:
    f.write("Starting...\n")

# Load user zip
user_zip = r"C:\Users\29267\.hanako\session-files\8b24a8f1245e8d7afc48d4ce\PotatoVN_26-05-31.pvnExport_mptuy1ma_d8639470.zip"
with zipfile.ZipFile(user_zip) as z:
    user_data = json.loads(z.read("data.galgames.json"))

log(f"Games in zip: {len(user_data)}")

# Proxy
proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))
log(f"Proxy: {proxy}")

VNDB = "https://api.vndb.org/kana/vn"

def clean_name(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n)
    return n.strip()

def query(title):
    s = re.sub(r"\s*(v\d+[._]\d+|Ver[\d.]+).*", "", title)
    s = re.sub(r"[（(].*?[）)]", "", s)
    s = s.strip()[:50]
    if len(s) < 3:
        return None
    try:
        b = json.dumps({"filters":["search","=",s],"fields":"id,title","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b,
            headers={"Content-Type":"application/json","User-Agent":"FILL/1"})
        with urllib.request.urlopen(r, timeout=10) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            return "v" + rr[0]["id"]
    except Exception as e:
        pass
    return None

found = 0
failed = 0

for i, g in enumerate(user_data):
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    if "vndb:v" in s:
        continue
    
    cl = clean_name(name)
    vid = query(cl)
    
    if vid:
        # Write VNDB ID
        ids[2] = "bgm:null,vndb:" + vid + ",ymgal:null,steam:null"
        g["Ids"] = ids
        found += 1
    else:
        failed += 1
    
    if (i + 1) % 50 == 0:
        log(f"  {i+1}/{len(user_data)} ({found} found, {failed} failed)")
    
    time.sleep(0.15)

log(f"\nDone: {found} found, {failed} failed")

# Save
tmp_dir = r"C:\Users\29267\Desktop\galgamedata\tmp_export"
os.makedirs(tmp_dir, exist_ok=True)

with open(os.path.join(tmp_dir, "data.galgames.json"), "w", encoding="utf-8") as f:
    json.dump(user_data, f, ensure_ascii=False)
log(f"JSON saved to {tmp_dir}")
