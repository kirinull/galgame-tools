"""Safe update: only modify Ids field, no new entries"""
import json, re, os, urllib.request, time

P = r"C:\Users\29267\AppData\Local\Packages\37126GoldenPotato137.PotatoVN_8vtbc0gbd4jey\LocalState\data.galgames.json"

# Backup first
import shutil
backup = P + ".safe_backup"
shutil.copy(P, backup)
print(f"Backup: {backup}")

with open(P, "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Loaded {len(data)} games")

# Known VNDB IDs from our research
VNDB_MAP = {
    # HOOKSOFT (actually ASa Project)
    "想谈个恋爱吗？那就给钱吧！FD1": "v26419",
    "想谈个恋爱吗？那就给钱吧！FD2": "v26418",
    "想谈个恋爱吗？那就给钱吧！本篇": "v25366",
    # Others
    "放课后的灰姑娘女孩": "v28283",
    "放学后的灰姑娘-": "v32868",
    "幻圣剑姬": "v52538",
    "公主与欲望帝国": "v61195",
    "Memories Off 7th": "v5690",
    "2白刃闪耀": "v26242",
    "恋狱～月狂病": "v515",
    "若能与你再次相见": "v15166",
    "丑小鸭与文字祸": "v21667",
    "住在下体升级岛": "v23741",
    "次元错位": "v60663",
    "妹天堂2！": "v11920",
}

updated = 0
for g in data:
    name = g.get("Name", {}).get("Value", "")
    ids = g.get("Ids", [])
    while len(ids) < 3:
        ids.append(None)
    s = ids[2] if ids[2] and isinstance(ids[2], str) else ""
    
    # Already has VNDB? Skip
    if "vndb:v" in s and "vndb:vv" not in s:
        continue
    
    # Fix double-v first
    while "vndb:vv" in s:
        s = s.replace("vndb:vv", "vndb:v")
    
    # Check for known ID
    found = False
    for key, vid in VNDB_MAP.items():
        if key in name:
            bgm_m = re.search(r"bgm:(\d+)", s) if "bgm:" in s else None
            ym_m = re.search(r"ymgal:(\d+)", s) if "ymgal:" in s else None
            b_s = f"bgm:{bgm_m.group(1)}" if bgm_m and bgm_m.group(1) != "null" else "bgm:null"
            y_s = f"ymgal:{ym_m.group(1)}" if ym_m and ym_m.group(1) != "null" else "ymgal:null"
            s = f"{b_s},vndb:{vid},{y_s},steam:null"
            found = True
            break
    
    if found or "vndb:vv" not in s:
        ids[2] = s
        g["Ids"] = ids
        if found:
            updated += 1

# Save
with open(P, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)

has_v = sum(1 for g in data if "vndb:v" in str(g.get("Ids", [None]*3)[2] or "") and "vndb:vv" not in str(g.get("Ids", [None]*3)[2] or ""))
print(f"Updated: {updated}, VNDB: {has_v}/{len(data)}")
print(f"Backup saved at: {backup}")
print("Safe to restart PotatoVN now")
