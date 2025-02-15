"""Compare user's export zip with our VNDB data"""
import zipfile, json, re, os

# 1. Load user's zip
zip_path = r"C:\Users\29267\.hanako\session-files\8b24a8f1245e8d7afc48d4ce\PotatoVN_26-05-31.pvnExport_mptuy1ma_d8639470.zip"
with zipfile.ZipFile(zip_path) as z:
    user_data = json.loads(z.read("data.galgames.json"))

print(f"User zip: {len(user_data)} games")

# Build name -> {vndb, dev} from user data
user_map = {}
for g in user_data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    s = ids[2] if len(ids) > 2 and ids[2] else ""
    m = re.search(r"vndb:v(\d+)", str(s))
    vndb = "v" + m.group(1) if m else None
    dev = g.get("Developer", {}).get("Value", "")
    user_map[name] = {"vndb": vndb, "dev": dev}

# 2. Build our data from E: drive
root = r"E:\[Agalgame"
our_map = {}
dirs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d)) and d not in ("suip", "znewgalgame")]

for d in dirs:
    # Get the name as it appears (already has [company] prefix)
    name = d
    m = re.search(r"\{v(\d+)\}$", name)
    vndb = "v" + m.group(1) if m else None
    our_map[name] = vndb

# Wait, the names in the zip don't have {vXXXXX} suffix. Let me compare by stripping suffix.
# Actually, let me check: do the zip names match disk names?
user_names = set(user_map.keys())
disk_names = set(dirs)

# Strip suffixes for comparison
def strip_suffix(n):
    return re.sub(r"\s*\{v\d+\}$", "", n)

disk_clean = {strip_suffix(d): d for d in dirs}

# 3. Categories
in_zip_not_disk = []
in_disk_not_zip = []
vndb_conflict = []
dev_conflict = []
zip_needs_vndb = []

for name in sorted(user_map.keys()):
    u = user_map[name]
    clean = strip_suffix(name)
    
    # Find on disk
    disk_name = disk_clean.get(clean)
    
    if not disk_name:
        in_zip_not_disk.append(name)
        continue
    
    disk_vndb = our_map.get(disk_name)
    
    # VNDB: zip has none, we have some
    if not u["vndb"] and disk_vndb:
        zip_needs_vndb.append((name, disk_vndb))
    elif u["vndb"] and disk_vndb and u["vndb"] != disk_vndb:
        vndb_conflict.append((name, u["vndb"], disk_vndb))

# Disk not in zip
for d in dirs:
    if strip_suffix(d) not in user_names and strip_suffix(d) not in {strip_suffix(n) for n in user_names}:
        in_disk_not_zip.append(d)

# Compare developers
for name in sorted(user_map.keys()):
    clean = strip_suffix(name)
    disk_name = disk_clean.get(clean)
    if disk_name:
        # We don't have dev for disk games
        pass

print(f"\n=== Comparison ===")
print(f"Games in zip, NOT on disk: {len(in_zip_not_disk)}")
print(f"Games on disk, NOT in zip: {len(in_disk_not_zip)}")
print(f"Zip has null VNDB, we have VNDB: {len(zip_needs_vndb)}")
print(f"VNDB conflicts: {len(vndb_conflict)}")

# Show details
if in_zip_not_disk:
    print(f"\n--- Missing from disk ({len(in_zip_not_disk)}) ---")
    for n in in_zip_not_disk[:20]:
        print(f"  {n[:60]}")

if in_disk_not_zip:
    print(f"\n--- Missing from zip, on disk ({len(in_disk_not_zip)}) ---")
    for n in sorted(in_disk_not_zip)[:20]:
        print(f"  {n[:60]}")

if zip_needs_vndb:
    print(f"\n--- Zip needs VNDB ({len(zip_needs_vndb)}) ---")
    for name, vid in zip_needs_vndb[:20]:
        print(f"  {vid}: {name[:50]}")

if vndb_conflict:
    print(f"\n--- VNDB conflicts ({len(vndb_conflict)}) ---")
    for name, zip_v, disk_v in vndb_conflict:
        print(f"  {name[:40]}: zip={zip_v} disk={disk_v}")
