"""Final: fix VNDB, add missing games, validate"""
import zipfile, json, os, re, uuid

ZIP = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-06-02.pvnExport.zip"
ROOT = r"E:\[Agalgame"

# 1. Load current export
with zipfile.ZipFile(ZIP) as z:
    data = json.loads(z.read("data.galgames.json"))
    rest = {f: z.read(f) for f in z.namelist() if f != "data.galgames.json"}

print(f"Export: {len(data)} games")

# 2. Get disk games
disk_dirs = [d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and d not in ("suip", "znewgalgame")]
print(f"Disk: {len(disk_dirs)} games")

# 3. Compare
export_names = {g.get("Name", {}).get("Value", "") for g in data}
disk_only = [d for d in disk_dirs if d not in export_names]
export_only = [g for g in data if g.get("Name", {}).get("Value", "") not in disk_dirs]

print(f"Disk-only (need to add): {len(disk_only)}")
print(f"Export-only (removed from disk): {len(export_only)}")

# 4. Fix wrong VNDB IDs - check against known correct IDs
# Known correct VNDB mappings (verified via browser/API)
CORRECT_VNDB = {
    # Format: partial_name -> correct_vndb_id
    "想谈个恋FD1": "v26419",
    "想谈个恋FD2": "v26418",
    "想谈个恋本篇": "v25366",
    "放课后的灰姑娘女孩": "v28283",
    "放课後の灰姑娘2fd": "v36131",
    "放学后的灰姑娘-": "v32868",
    "幻圣剑姬": "v52538",
    "公主与欲望": "v61195",
    "Memories Off 7th": "v5690",
    "2白刃闪耀": "v26242",
    "恋狱": "v515",
    "丑小鸭": "v21667",
    "住下体": "v23741",
    "次元错位": "v60663",
    "五分钟邂逅": "v23388",
    "我的一人战争": "v15797",
    "若能与你相见": "v15166",
}

fixed_count = 0
for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    for key, correct_vid in CORRECT_VNDB.items():
        if key in name:
            current_match = re.search(r"vndb:v(\d+)", s)
            current = "v" + current_match.group(1) if current_match else None
            if current != correct_vid and current is not None:
                # Wrong VNDB - fix it
                bgm = re.search(r"bgm:(\d+)", s) if "bgm:" in s else None
                ym = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
                b_s = f"bgm:{bgm.group(1)}" if bgm and bgm.group(1) != "null" else "bgm:null"
                y_s = f"ymgal:{ym.group(1)}" if ym and ym.group(1) != "null" else "ymgal:null"
                s = f"{b_s},vndb:{correct_vid},{y_s},steam:null"
                ids[2] = s
                g["Ids"] = ids
                fixed_count += 1
                print(f"FIXED {current}->{correct_vid}: {name[:45]}")
            elif current is None:
                # No VNDB yet - add it
                bgm = re.search(r"bgm:(\d+)", s) if "bgm:" in s else None
                ym = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
                b_s = f"bgm:{bgm.group(1)}" if bgm and bgm.group(1) != "null" else "bgm:null"
                y_s = f"ymgal:{ym.group(1)}" if ym and ym.group(1) != "null" else "ymgal:null"
                s = f"{b_s},vndb:{correct_vid},{y_s},steam:null"
                ids[2] = s
                g["Ids"] = ids
                fixed_count += 1
            break

print(f"Fixed VNDB IDs: {fixed_count}")

# 5. Add disk-only games  
ref = data[0]
ref_keys = set(ref.keys())
defaults = {}
for k in ref_keys:
    v = ref[k]
    if isinstance(v, dict): defaults[k] = {}
    elif isinstance(v, list): defaults[k] = []
    elif v is None: defaults[k] = None
    elif isinstance(v, bool): defaults[k] = False
    elif isinstance(v, (int, float)): defaults[k] = 0
    else: defaults[k] = ""

added = 0
for d in sorted(disk_only):
    entry = {k: defaults[k] for k in ref_keys}
    entry["Uuid"] = str(uuid.uuid4())
    entry["Name"] = {"Value": d, "IsLock": False}
    entry["Developer"] = {"Value": "——", "IsLock": False}
    entry["ImagePath"] = {"Value": None, "IsLock": False}
    entry["HeaderImagePath"] = {"Value": None, "IsLock": False}
    entry["Ids"] = [None, None, "bgm:null,vndb:null,ymgal:null,steam:null"] + [None]*5
    
    # Try known VNDB
    clean = re.sub(r"^\[.*?\]\s*", "", d)
    for key, vid in CORRECT_VNDB.items():
        if key in clean:
            entry["Ids"][2] = f"bgm:null,vndb:{vid},ymgal:null,steam:null"
            break
    
    data.append(entry)
    added += 1
    print(f"ADDED: {d[:60]}")

print(f"Added: {added}")

# 6. Validate: ensure all entries have all keys, correct Ids length
for g in data:
    for k in ref_keys:
        if k not in g:
            g[k] = defaults[k]
    ids = g.get("Ids", [])
    while len(ids) < 8:
        ids.append(None)
    g["Ids"] = ids

# 7. Validate VNDB format: fix any double-v
for g in data:
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] and isinstance(ids[2], str) else ""
    while "vndb:vv" in s:
        s = s.replace("vndb:vv", "vndb:v")
        ids[2] = s
        g["Ids"] = ids

has_vv = sum(1 for g in data if "vndb:vv" in str(g.get("Ids", [None]*3)[2] or ""))
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
missing_keys = sum(1 for g in data if set(g.keys()) != ref_keys)
wrong_ids = sum(1 for g in data if len(g.get("Ids", [])) != 8)

print(f"\n--- VALIDATION ---")
print(f"Games: {len(data)}")
print(f"VNDB: {has_v}")
print(f"Double-v: {has_vv}")
print(f"Missing keys: {missing_keys}")
print(f"Wrong Ids length: {wrong_ids}")

# 8. Save
OUT = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_FIXED.pvnExport.zip"
if os.path.exists(OUT):
    os.remove(OUT)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
    zout.writestr("data.galgames.json", json.dumps(data, ensure_ascii=False))
    for fname, content in rest.items():
        zout.writestr(fname, content)

print(f"\nSaved: {OUT}")
print(f"Size: {os.path.getsize(OUT)//1024//1024} MB")
