"""Rebuild final zip: sync disk, add VNDB, preserve structure"""
import zipfile, json, re, os, uuid
from datetime import datetime, timezone, timedelta

ROOT = r"E:\[Agalgame"
ORIG = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-06-02.bak.pvnExport.zip"
FINAL = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_FINAL.pvnExport.zip"

# Load original export
with zipfile.ZipFile(ORIG) as z:
    data = json.loads(z.read("data.galgames.json"))
    rest = {f: z.read(f) for f in z.namelist() if f != "data.galgames.json"}

ref = data[0]  # template entry

# Get current disk state
disk_all = {d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and d not in ("suip", "znewgalgame")}
export_names = {g.get("Name", {}).get("Value", "") for g in data}

# Remove deleted games
before = len(data)
data = [g for g in data if g.get("Name", {}).get("Value", "") in disk_all]
print(f"Removed: {before - len(data)}")

# Add missing games
missing = disk_all - {g.get("Name", {}).get("Value", "") for g in data}
print(f"Adding: {len(missing)}")

now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%dT%H:%M:%S.000+08:00")

for d in sorted(missing):
    # Deep clone a working entry and customize
    entry = json.loads(json.dumps(ref))
    entry["Uuid"] = str(uuid.uuid4())
    entry["Name"] = {"Value": d, "IsLock": False}
    entry["AddTime"] = now
    entry["Ids"] = [None, None, "bgm:null,vndb:null,ymgal:null,steam:null", None, None, None, None, None]
    entry["Path"] = ""
    entry["ExePath"] = None
    entry["Characters"] = []
    entry["Tags"] = {"Value": [], "IsLock": False}
    entry["Developer"] = {"Value": "——", "IsLock": False}
    data.append(entry)

# Fix double-v everywhere
for g in data:
    ids = g.get("Ids", [])
    while len(ids) < 3: ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    while "vndb:vv" in s:
        s = s.replace("vndb:vv", "vndb:v")
    ids[2] = s
    while len(ids) < 8: ids.append(None)
    g["Ids"] = ids

# Add known VNDB IDs
VNDB_MAP = {
    "想谈个恋FD1": "v26419", "想谈个恋FD2": "v26418", "想谈个恋本篇": "v25366",
    "放课后的灰姑娘女孩": "v28283", "放课后的灰姑娘2fd": "v36131", "放学后的灰姑娘-": "v32868",
    "幻圣剑姬": "v52538", "公主与欲望": "v61195", "Memories Off 7th": "v5690",
    "2白刃闪耀": "v26242", "恋狱": "v515", "丑小鸭": "v21667",
    "住下体": "v23741", "次元错位": "v60663", "五分钟邂逅": "v23388",
    "我的一人战争": "v15797", "若能与你相见": "v15166",
}

for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    if "vndb:v" in s: continue
    for key, vid in VNDB_MAP.items():
        if key in name:
            bgm = re.search(r"bgm:(\d+)", s)
            ym = re.search(r"ymgal:(\d+)", s)
            b_s = f"bgm:{bgm.group(1)}" if bgm and bgm.group(1) != "null" else "bgm:null"
            y_s = f"ymgal:{ym.group(1)}" if ym and ym.group(1) != "null" else "ymgal:null"
            ids[2] = f"{b_s},vndb:{vid},{y_s},steam:null"
            g["Ids"] = ids
            break

# Validate
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
has_vv = sum(1 for g in data if "vndb:vv" in str(g.get("Ids", [None]*3)[2] or ""))
wrong_len = sum(1 for g in data if len(g.get("Ids", [])) != 8)
print(f"Games: {len(data)}, VNDB: {has_v}, Double-v: {has_vv}, WrongLen: {wrong_len}")

# Save
if os.path.exists(FINAL): os.remove(FINAL)
with zipfile.ZipFile(FINAL, "w", zipfile.ZIP_DEFLATED) as zout:
    zout.writestr("data.galgames.json", json.dumps(data, ensure_ascii=False))
    for f, c in rest.items():
        zout.writestr(f, c)

print(f"Size: {os.path.getsize(FINAL)//1024//1024} MB")
