"""Query VNDB for all games in user's zip and compare"""
import zipfile, json, re, os, urllib.request, time

# Load user zip
user_zip = r"C:\Users\29267\.hanako\session-files\8b24a8f1245e8d7afc48d4ce\PotatoVN_26-05-31.pvnExport_mptuy1ma_d8639470.zip"
with zipfile.ZipFile(user_zip) as z:
    user_data = json.loads(z.read("data.galgames.json"))

# Proxy
proxy = os.environ.get("HTTP_PROXY", "http://127.0.0.1:7897")
urllib.request.install_opener(urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": proxy, "https": proxy})))

VNDB = "https://api.vndb.org/kana/vn"

def clean(name):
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
        b = json.dumps({"filters":["search","=",s],"fields":"id","results":1}).encode()
        r = urllib.request.Request(VNDB, data=b,
            headers={"Content-Type":"application/json","User-Agent":"CMP/1"})
        with urllib.request.urlopen(r, timeout=8) as resp:
            d = json.loads(resp.read())
        rr = d.get("results", [])
        if rr:
            return "v" + rr[0]["id"]
    except:
        pass
    return None

print(f"Querying {len(user_data)} games in zip...\n")

# Step 1: find all that need VNDB
need = []
for g in user_data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] else ""
    if "vndb:v" not in str(s):
        need.append(name)

print(f"Need VNDB: {len(need)}")

# Step 2: also check devs
dev_missing = sum(1 for g in user_data if g.get("Developer",{}).get("Value","") in ("——",""))
print(f"Missing Developer: {dev_missing}")

# Step 3: query VNDB for games that need it
found = {}
failed = []
for i, name in enumerate(need):
    cl = clean(name)
    vid = query(cl)
    if vid:
        found[name] = vid
    else:
        failed.append(name)
    if (i+1) % 50 == 0:
        print(f"  {i+1}/{len(need)} ({len(found)} found)")
    time.sleep(0.15)

print(f"\n=== Results ===")
print(f"Found VNDB: {len(found)}")
print(f"Still missing: {len(failed)}")

print(f"\n--- VNDB IDs to fill ({len(found)}) ---")
for name, vid in sorted(found.items())[:40]:
    print(f"  {vid}: {name[:55]}")

if failed:
    print(f"\n--- Cannot find ({len(failed)}) ---")
    for name in failed[:20]:
        print(f"  {name[:55]}")
