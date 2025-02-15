"""Rebuild from COMPLETE zip, fix all issues"""
import json, zipfile, os, re, uuid

# 1. Load COMPLETE zip
comp = r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_COMPLETE.pvnExport.zip"
with zipfile.ZipFile(comp) as z:
    data = json.loads(z.read("data.galgames.json"))
print(f"Base: {len(data)} games from COMPLETE zip")

ref = data[0]
ref_keys = set(ref.keys())
ref_defaults = {}
for k in ref_keys:
    v = ref[k]
    if isinstance(v, dict): ref_defaults[k] = {}
    elif isinstance(v, list): ref_defaults[k] = []
    elif v is None: ref_defaults[k] = None
    elif isinstance(v, bool): ref_defaults[k] = False
    else: ref_defaults[k] = ""

# 2. Fix all double-v
for g in data:
    ids = g.get("Ids", [])
    while len(ids) < 3: ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    while "vndb:vv" in s:
        s = s.replace("vndb:vv", "vndb:v")
    ids[2] = s
    while len(ids) < 8: ids.append(None)
    g["Ids"] = ids

# 3. Apply all browser-found VNDB IDs
BROWSER = {
    "丑小鸭与文字祸": "v21667",
    "住在下体升级岛": "v23741",
    "放课后的灰姑娘女孩": "v28283",
    "放学后的灰姑娘-": "v32868",
    "幻圣剑姬": "v52538",
    "想谈个恋本篇": "v25366",
    "想谈个恋FD1": "v26419",
    "想谈个恋FD2": "v26418",
    "公主与欲望帝国": "v61195",
    "Memories Off 7th": "v5690",
    "2白刃闪耀": "v26242",
    "恋狱～月狂病": "v515",
    "若能与你再次相见": "v15166",
    "妹天堂2！": "v11920",
    "次元错位": "v60663",
}

for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] and isinstance(ids[2], str) else ""
    for key, vid in BROWSER.items():
        if key in name:
            bgm = re.search(r"bgm:(\d+)", s) if "bgm:" in s else None
            ym = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
            b_s = f"bgm:{bgm.group(1)}" if bgm and bgm.group(1) != "null" else "bgm:null"
            y_s = f"ymgal:{ym.group(1)}" if ym and ym.group(1) != "null" else "ymgal:null"
            ids[2] = f"{b_s},vndb:{vid},{y_s},steam:null"
            g["Ids"] = ids
            break

# 4. Remove deleted games
DELETED = [
    "[Liar-soft]見習いモビィと風待ちの島",
    "[Sprite Hills]异次元屋敷怪异录",
    "[uvken]眼眸之城与梦境少女 官方中文版 V1.01",
    "[なでなでそふと]双子睡眠すやすやえっち1.01",
    "[にゅう工房]YARISUTEMESUBUTA v4.00",
    "相恋之心与魔法之语",
]
before = len(data)
data = [g for g in data if g.get("Name", {}).get("Value", "") not in DELETED]
print(f"Removed {before - len(data)} deleted games")

# 5. Add missing games from disk
existing = {g.get("Name", {}).get("Value", "") for g in data}
root = r"E:\[Agalgame"
disk = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d != "suip" and d != "znewgalgame"]
missing = [d for d in disk if d not in existing]
print(f"Disk games not in zip: {len(missing)}")

for d in sorted(missing):
    entry = {k: ref_defaults[k] for k in ref_keys}
    entry["Uuid"] = str(uuid.uuid4())
    entry["Name"] = {"Value": d, "IsLock": False}
    entry["Developer"] = {"Value": "——", "IsLock": False}
    entry["ImagePath"] = {"Value": None, "IsLock": False}
    entry["HeaderImagePath"] = {"Value": None, "IsLock": False}
    entry["Ids"] = [None, None, "bgm:null,vndb:null,ymgal:null,steam:null"] + [None]*5
    data.append(entry)

# 6. Fill missing keys for ALL entries
for g in data:
    for k in ref_keys:
        if k not in g:
            g[k] = ref_defaults[k]
    ids = g.get("Ids", [])
    while len(ids) < 8:
        ids.append(None)
    g["Ids"] = ids

# 7. Save and build zip
P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"
os.makedirs(os.path.dirname(P), exist_ok=True)
with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

# Validate
has_vv = sum(1 for g in data if "vndb:vv" in str(g.get("Ids", [None]*3)[2] or ""))
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
missing_keys_count = sum(1 for g in data if set(g.keys()) != ref_keys)
ids_wrong = sum(1 for g in data if len(g.get("Ids", [])) != 8)

print(f"\nTotal: {len(data)} games")
print(f"VNDB: {has_v}, double-v: {has_vv}")
print(f"Missing keys: {missing_keys_count}, Wrong Ids len: {ids_wrong}")

# Build zip
src_zip = r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_FILLED.pvnExport.zip"
dst_zip = r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_FIXED.pvnExport.zip"
if os.path.exists(dst_zip):
    os.remove(dst_zip)

with zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as zout:
    with zipfile.ZipFile(src_zip) as zin:
        for item in zin.namelist():
            if item == "data.galgames.json":
                zout.writestr(item, json.dumps(data, ensure_ascii=False))
            else:
                zout.writestr(item, zin.read(item))

print(f"Zip: {dst_zip} ({os.path.getsize(dst_zip)//1024//1024} MB)")
