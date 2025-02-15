import os, json

src = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvexport"

# File sizes
for f in os.listdir(src):
    fp = os.path.join(src, f)
    if os.path.isfile(fp):
        size = os.path.getsize(fp)
        print(f"{size:>12,} bytes  {f}")

# Check JSON
jf = os.path.join(src, "data.galgames.json")
with open(jf, "r", encoding="utf-8") as f:
    data = json.load(f)
print(f"\nJSON valid: {len(data)} games")

for g in data[:3]:
    name = g.get("Name", {}).get("Value", "?")
    ids = g.get("Ids", [])
    id2 = ids[2] if len(ids) > 2 else "?"
    dev = g.get("Developer", {}).get("Value", "")
    print(f"  {name[:30]:30s} Ids[2]={id2}  Dev={dev}")

# Check zip
zp = src + ".zip"
if os.path.isfile(zp):
    print(f"\nZip size: {os.path.getsize(zp):,} bytes")
