import zipfile, json, os

z = zipfile.ZipFile(r"C:\Users\29267\Desktop\galgamedata\530PotatoVN_FILLED.pvnExport.zip")
data = json.loads(z.read("data.galgames.json"))
z.close()

os.makedirs(r"C:\Users\29267\Desktop\galgamedata\tmp_export", exist_ok=True)
with open(r"C:\Users\29267\Desktop\galgamedata\tmp_export\data.galgames.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or ""))
has_b = sum(1 for g in data if "bgm:n" not in str(g.get("Ids", [None]*3)[2] or "") and "bgm:" in str(g.get("Ids", [None]*3)[2] or ""))
has_y = sum(1 for g in data if "ymgal:n" not in str(g.get("Ids", [None]*3)[2] or "") and "ymgal:" in str(g.get("Ids", [None]*3)[2] or ""))

print(f"Games: {len(data)}")
print(f"VNDB: {has_v}")
print(f"BGM: {has_b}")
print(f"YMGal: {has_y}")

# Show a sample
g = data[0]
print(f"\nSample fields: {list(g.keys())}")
print(f"  Name: {g.get('Name',{}).get('Value','')[:40]}")
print(f"  Developer: {g.get('Developer',{}).get('Value','')[:20]}")
print(f"  Ids: {g.get('Ids',[])}")
