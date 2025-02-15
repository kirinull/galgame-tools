import zipfile, json, os, re

# Load VNDB mapping from zip
z = zipfile.ZipFile(r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvnExport.zip")
data = json.loads(z.read("data.galgames.json"))
z.close()

name_to_vid = {}
for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] else ""
    m = re.search(r"vndb:v(\d+)", str(s))
    if m and name:
        name_to_vid[name] = "v" + m.group(1)

print(f"Loaded {len(name_to_vid)} VNDB mappings from JSON\n")

root = r"E:\[Agalgame"
dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame")]

already = sum(1 for d in dirs if re.search(r"\{v\d+\}$", d))
renamed = 0
skipped = []

for d in dirs:
    if re.search(r"\{v\d+\}$", d):
        continue
    vid = name_to_vid.get(d)
    if vid:
        new_name = d + " {" + vid + "}"
        try:
            os.rename(os.path.join(root, d), os.path.join(root, new_name))
            renamed += 1
        except Exception as e:
            print(f"  ERR: {d[:50]} -> {e}")
    else:
        skipped.append(d)

print(f"Already had suffix: {already}")
print(f"Newly renamed: {renamed}")
print(f"Skipped (no match): {len(skipped)}")

if skipped:
    print("\nSkipped games:")
    for s in skipped[:20]:
        print(f"  {s}")

# Final count
final = sum(1 for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame") and re.search(r"\{v\d+\}$", d))
print(f"\nFinal: {final}/{len(dirs)} with VNDB suffix")
