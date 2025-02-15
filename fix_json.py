import json, zipfile, os

P = r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json"
with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

ref = data[0]
ref_keys = set(ref.keys())
ref_defaults = {}
for k in ref_keys:
    v = ref[k]
    if isinstance(v, dict):
        ref_defaults[k] = {}
    elif isinstance(v, list):
        ref_defaults[k] = []
    elif isinstance(v, bool):
        ref_defaults[k] = False
    elif isinstance(v, (int, float)):
        ref_defaults[k] = 0
    elif v is None:
        ref_defaults[k] = None
    else:
        ref_defaults[k] = ""

# 1. Fix double-v
fixed_vv = 0
for g in data:
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    while "vndb:vv" in s:
        s = s.replace("vndb:vv", "vndb:v")
        fixed_vv += 1
    ids[2] = s
    g["Ids"] = ids

# 2. Fill missing keys
filled = 0
for g in data:
    missing = ref_keys - set(g.keys())
    if missing:
        for k in missing:
            g[k] = ref_defaults[k]
        filled += 1

print(f"Fixed double-v: {fixed_vv}")
print(f"Filled missing keys in {filled} entries")

# 3. Fix Ids to always be 8 elements
for g in data:
    ids = g.get("Ids", [])
    while len(ids) < 8:
        ids.append(None)
    g["Ids"] = ids

with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

# Rebuild zip
src = r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_FILLED.pvnExport.zip"
dst = r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_FINAL.pvnExport.zip"
if os.path.exists(dst):
    os.remove(dst)

with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
    with zipfile.ZipFile(src) as zin:
        for item in zin.namelist():
            if item == "data.galgames.json":
                zout.writestr(item, json.dumps(data, ensure_ascii=False))
            else:
                zout.writestr(item, zin.read(item))

has_vv = sum(1 for g in data if "vndb:vv" in str(g.get("Ids", [None]*3)[2] or ""))
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))

print(f"\nFinal: {len(data)} games, VNDB:{has_v}, double-v:{has_vv}")
print(f"Zip: {os.path.getsize(dst)//1024//1024} MB")
