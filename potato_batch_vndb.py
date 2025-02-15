"""批量从 VNDB 补全 PotatoVN 游戏 ID"""
import json, urllib.request, re, time, os, shutil

EXPORT_DIR = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvnExport"
GALGAME_JSON = os.path.join(EXPORT_DIR, "data.galgames.json")
BACKUP_JSON = os.path.join(EXPORT_DIR, "data.galgames.json.bak")
VNDB_API = "https://api.vndb.org/kana/vn"

# 备份
if not os.path.exists(BACKUP_JSON):
    shutil.copy2(GALGAME_JSON, BACKUP_JSON)
    print("备份已创建: data.galgames.json.bak")

with open(GALGAME_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)

def clean_name(path_or_name):
    """从路径提取游戏名"""
    n = path_or_name
    # 从路径提取最后的游戏名部分
    n = re.sub(r'.*\[.*?\]\s*', '', n)  # 去掉路径和[会社]
    n = re.sub(r'【[^】]*】\s*', '', n)
    n = re.sub(r'\.[7zrp]+$', '', n, flags=re.I)
    n = n.strip()
    return n[:60]

def has_vndb_id(game):
    """检查是否已有 VNDB ID"""
    ids = game.get("Ids", [])
    for i in ids:
        if i and isinstance(i, str) and "vndb:v" in i and "vndb:null" not in i:
            return True
        if i and isinstance(i, str) and i.startswith("v"):
            return True  # some IDs are just the number
    return False

def query_vndb(title):
    """查询 VNDB"""
    try:
        body = json.dumps({
            "filters": ["search", "=", title],
            "fields": "id,title",
            "results": 2
        })
        req = urllib.request.Request(VNDB_API, data=body.encode(),
            headers={"Content-Type": "application/json", "User-Agent": "PVN/1"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
        rr = result.get("results", [])
        if rr:
            return rr[0]["id"]
        return None
    except:
        return None

# 处理
found = 0
not_found = 0
skipped = 0

for i, game in enumerate(data):
    if has_vndb_id(game):
        skipped += 1
        continue
    
    # 提取游戏名
    name_obj = game.get("Name", {})
    folder_name = name_obj.get("Value", "")
    cn = clean_name(folder_name)
    
    if len(cn) < 3:
        not_found += 1
        continue
    
    # 查询 VNDB
    vid = query_vndb(cn)
    time.sleep(0.25)
    
    if vid:
        # 更新 Ids 数组
        ids = game.get("Ids", [])
        # 在索引2的字符串中替换 vndb:null
        if len(ids) > 2 and ids[2] and isinstance(ids[2], str):
            ids[2] = ids[2].replace("vndb:null", f"vndb:{vid}")
        found += 1
        if found % 20 == 0:
            print(f"  {found} found, {i+1}/{len(data)}")
    else:
        not_found += 1
    
    if i % 100 == 0:
        print(f"Progress: {i}/{len(data)} found={found} not_found={not_found}")

# 保存
with open(GALGAME_JSON, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

print(f"\n=== 完成 ===")
print(f"已有 VNDB ID: {skipped}")
print(f"新找到: {found}")
print(f"未找到: {not_found}")
print(f"\n文件已更新: {GALGAME_JSON}")
print(f"备份: {BACKUP_JSON}")
print("\n在 PotatoVN 中: 右键游戏库 → 导入 → 选择 Export 文件夹")
