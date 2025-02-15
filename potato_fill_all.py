"""VNDB 批量查询：补 VNDB ID + Developer"""
import json, os, re, urllib.request, time

EXPORT_DIR = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvnExport"
JSON_PATH = os.path.join(EXPORT_DIR, "data.galgames.json")
GAME_ROOT = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

# ===== 1. 从文件夹提取已有的 VNDB ID =====
folder_vndb = {}
for folder in os.listdir(GAME_ROOT):
    full = os.path.join(GAME_ROOT, folder)
    if not os.path.isdir(full):
        continue
    m = re.search(r'\{v(\d+)\}$', folder)
    if m:
        clean = re.sub(r'^\[.*?\]\s*', '', folder)
        clean = re.sub(r'\s*\{v\d+\}$', '', clean).strip()
        folder_vndb[clean.lower()] = v = "v" + m.group(1)

# 也扫描 znewgalgame
ZG = os.path.join(GAME_ROOT, "znewgalgame")
if os.path.isdir(ZG):
    for folder in os.listdir(ZG):
        full = os.path.join(ZG, folder)
        if not os.path.isdir(full):
            continue
        m = re.search(r'\{v(\d+)\}$', folder)
        if m:
            clean = re.sub(r'^\[.*?\]\s*', '', folder)
            clean = re.sub(r'\s*\{v\d+\}$', '', clean).strip()
            folder_vndb[clean.lower()] = "v" + m.group(1)

print(f"文件夹已有 VNDB: {len(folder_vndb)}")

# ===== 2. 读取导出 =====
with open(JSON_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

total = len(data)
print(f"导出游戏数: {total}")

# ===== 3. 逐条处理 =====
api_queried = 0
from_folder = 0
already_ok = 0
not_found = 0
timeout_err = 0

for i, game in enumerate(data):
    name_val = game.get("Name", {}).get("Value", "")
    if not name_val:
        continue
    
    # 清理游戏名
    clean = re.sub(r'^\[.*?\]\s*', '', name_val)
    clean = re.sub(r'\s*\{v\d+\}$', '', clean)
    clean = re.sub(r'\.[7zrp]+$', '', clean, flags=re.I)
    clean = clean.strip()
    
    if len(clean) < 3:
        not_found += 1
        continue
    
    # 检查是否已有 VNDB ID
    ids = game.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    id_str = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    has_vndb = bool(re.search(r'vndb:v\d+', id_str))
    has_dev = game.get("Developer", {}).get("Value", "——") not in ("——", "", None)
    
    # 尝试从文件夹匹配
    vndb_id = folder_vndb.get(clean.lower())
    dev = None
    
    if not vndb_id:
        # VNDB API 查询
        try:
            body = json.dumps({
                "filters": ["search", "=", clean],
                "fields": "id,developers.name",
                "results": 2
            }).encode()
            req = urllib.request.Request(VNDB, data=body,
                headers={"Content-Type": "application/json", "User-Agent": "PVN2/1"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read())
            rr = result.get("results", [])
            if rr:
                vndb_id = rr[0].get("id")
                devs = rr[0].get("developers", [])
                dev = devs[0]["name"] if devs else None
            api_queried += 1
            time.sleep(0.25)
        except:
            timeout_err += 1
            continue
    else:
        from_folder += 1
    
    if not vndb_id:
        not_found += 1
        continue
    
    # 写入 VNDB ID
    if "vndb:null" in id_str:
        ids[2] = id_str.replace("vndb:null", f"vndb:{vndb_id}")
    elif vndb_id and "vndb:v" not in id_str:
        ids[2] = f"bgm:null,vndb:{vndb_id},ymgal:null,steam:null"
    game["Ids"] = ids
    
    # 写入 Developer
    if dev and not has_dev:
        game["Developer"]["Value"] = dev
    
    if (i + 1) % 50 == 0:
        print(f"  {i+1}/{total}  API={api_queried}")

with open(JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

print(f"\n=== 完成 ===")
print(f"  API 查询: {api_queried}")
print(f"  文件夹匹配: {from_folder}")
print(f"  未找到: {not_found}")
print(f"  超时错误: {timeout_err}")
