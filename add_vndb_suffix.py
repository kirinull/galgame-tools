import os, re, json, shutil

root = r"E:\[Agalgame"
json_path = r"C:\Users\29267\Desktop\galgamedata\temp_data.json"

# Load JSON mapping
with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# Build name -> vndb_id mapping
name_to_vid = {}
for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] else ""
    m = re.search(r"vndb:v(\d+)", str(s))
    if m and name:
        name_to_vid[name] = "v" + m.group(1)

print(f"JSON mapping: {len(name_to_vid)} games with VNDB\n")

# Scan directories
dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame")]

renamed = 0
skipped = 0
for d in dirs:
    # Already has suffix?
    if re.search(r"\{v\d+\}$", d):
        continue
    
    vid = name_to_vid.get(d)
    if not vid:
        skipped += 1
        print(f"  SKIP: {d[:60]}")
        continue
    
    new_name = d + " {" + vid + "}"
    src = os.path.join(root, d)
    dst = os.path.join(root, new_name)
    
    if os.path.exists(dst):
        print(f"  EXIST: {d[:60]}")
        skipped += 1
        continue
    
    os.rename(src, dst)
    renamed += 1
    print(f"  {d[:40]:40s} -> {vid}")

print(f"\nRenamed: {renamed}, Skipped: {skipped}")
