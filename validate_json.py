import json, zipfile

z = zipfile.ZipFile(r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_FINAL.pvnExport.zip")
data = json.loads(z.read("data.galgames.json"))
z.close()

issues = []
ref_keys = set(data[0].keys()) if data else set()

for i, g in enumerate(data):
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] and isinstance(ids[2], str) else ""
    
    # Double v
    if "vndb:vv" in s:
        issues.append(f"DOUBLE-V: {name[:50]}")
    
    # Ids length
    if len(ids) != 8:
        issues.append(f"Ids length={len(ids)}: {name[:50]}")
    
    # Missing keys
    if i > 0:
        missing = ref_keys - set(g.keys())
        if missing:
            issues.append(f"Missing keys {missing}: {name[:40]}")

if issues:
    print(f"FOUND {len(issues)} issues:")
    for x in issues[:30]:
        print(f"  {x}")
else:
    print("No structural issues")

print(f"\nTotal: {len(data)} games")
has_vv = sum(1 for g in data if "vndb:vv" in str(g.get("Ids", [None]*3)[2] or ""))
has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
print(f"VNDB entries: {has_v} (double-v: {has_vv})")
