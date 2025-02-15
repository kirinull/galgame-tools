"""从 E:\[Agalgame 文件夹名提取 VNDB ID，写入 PotatoVN 导出"""
import json, os, re, shutil

EXPORT_DIR = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_26-05-29.pvnExport"
GALGAME_JSON = os.path.join(EXPORT_DIR, "data.galgames.json")
BACKUP_JSON = os.path.join(EXPORT_DIR, "data.galgames.json.bak")
GAME_ROOT = r"E:\[Agalgame"

# ===== 1. 备份 =====
shutil.copy2(GALGAME_JSON, BACKUP_JSON)
print("备份: data.galgames.json.bak")

# ===== 2. 从文件夹名建立映射: 游戏名 -> vndb_id =====
folder_map = {}  # {clean_name: vndb_id}
for folder in os.listdir(GAME_ROOT):
    full = os.path.join(GAME_ROOT, folder)
    if not os.path.isdir(full):
        continue
    
    # 提取 VNDB ID
    m = re.search(r'\{v(\d+)\}$', folder)
    if not m:
        continue
    vndb_id = f"v{m.group(1)}"
    
    # 提取游戏名（去掉 [会社] 和 {vXXXXX}）
    clean = folder
    clean = re.sub(r'^\[.*?\]\s*', '', clean)   # 去 [会社]
    clean = re.sub(r'\s*\{v\d+\}$', '', clean)    # 去 {vXX}
    clean = clean.strip()
    
    folder_map[clean.lower()] = vndb_id

print(f"从文件夹提取到 {len(folder_map)} 个 VNDB ID")

# ===== 3. 读取导出 =====
with open(GALGAME_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)

# ===== 4. 匹配并写入 =====
updated = 0
no_match = 0

for game in data:
    # 获取文件夹名
    name_val = game.get("Name", {}).get("Value", "")
    if not name_val:
        continue
    
    # 清理: 去掉 [会社] 前缀，提取纯游戏名
    clean = re.sub(r'^\[.*?\]\s*', '', name_val)
    clean = re.sub(r'\s*\{v\d+\}$', '', clean)
    clean = clean.strip()
    
    # 匹配
    vndb_id = folder_map.get(clean.lower())
    if not vndb_id:
        no_match += 1
        continue
    
    # 更新 Ids
    ids = game.get("Ids", [])
    # 确保有索引2的字符串
    while len(ids) < 3:
        ids.append(None)
    
    if ids[2] and isinstance(ids[2], str):
        # 替换 vndb:null 为 vndb:vXXXXX
        ids[2] = re.sub(r'vndb:null', f'vndb:{vndb_id}', ids[2])
        ids[2] = re.sub(r'vndb:v\d+', f'vndb:{vndb_id}', ids[2])
    else:
        ids[2] = f"bgm:null,vndb:{vndb_id},ymgal:null,steam:null"
    
    game["Ids"] = ids
    updated += 1

# ===== 5. 保存 =====
with open(GALGAME_JSON, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

print(f"\n完成:")
print(f"  文件夹有 VNDB: {len(folder_map)}")
print(f"  已写入导出: {updated}")
print(f"  无匹配(未重命名/doujin): {no_match}")
print(f"\n下一步: PotatoVN 右键游戏库 → 导入 → 选择 pvnExport 文件夹")
