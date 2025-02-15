import json, re

with open(r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json", "r", encoding="utf-8") as f:
    data = json.load(f)

FOUND = {
    "妹天堂1": "v5295",
    "妹天堂2": "v11920",
    "妹天堂3": "v21766",
    "甜蜜女友2": "v17843",
}

for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    if "vndb:v" in str(ids[2] or ""):
        continue
    for key, vid in FOUND.items():
        if key in name:
            ids[2] = "bgm:null,vndb:" + vid + ",ymgal:null,steam:null"
            g["Ids"] = ids
            print(f"OK {vid}: {name[:50]}")
            break

with open(r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

has = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
missing = [g.get("Name", {}).get("Value", "") for g in data if "vndb:v" not in str(g.get("Ids", [None]*3)[2] or "")]
print(f"\n{has}/{len(data)} with VNDB")
print(f"{len(missing)} remaining:")
for m in missing:
    c = re.sub(r"^\[.*?\]\s*", "", m)
    print(f"  {c[:60]}")
