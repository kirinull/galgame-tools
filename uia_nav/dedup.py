"""
dedup.py — 处理重复文件夹：保留标准名，旧名移到 _dedup_backup/
"""
import os, json, shutil

BASE = r"E:\[Agalgame"
BAK = os.path.join(BASE, "_dedup_backup")
PLAN = r"F:\openhanako\galgame_tools\uia_nav\rename_backup.json"

# 危险的 VNDB 误匹配：保留旧名，回退新名
DANGEROUS = [
    "[Rebecca]In'yoku Mahou Saint ~Nerawareshi Rina no Inbi na Shiren~",
    "[Key]Amairo Chocolate 2",
    "[SAGA PLANETS]绽放青春全力向前冲",
    "[Lump of Sugar]缘结甜祗 My Sweet Goddess",
    "[KID]Memories Off 4th sequel",
    "[Propeller]A Tithe in Blood",
    "[Light]Dies irae ～Amantes amentes～",
]

with open(PLAN, encoding="utf-8") as f:
    backup = json.load(f)

os.makedirs(BAK, exist_ok=True)
moved = 0
rolled = 0
kept = 0

for new_name, orig_name in backup.items():
    if new_name == orig_name:
        continue
    np = os.path.join(BASE, new_name)
    op = os.path.join(BASE, orig_name)
    if not (os.path.exists(np) and os.path.exists(op)):
        continue

    # 判断是否危险匹配
    is_dangerous = any(
        new_name.startswith(d) or orig_name.startswith(d)
        for d in DANGEROUS
    )

    if is_dangerous:
        # 回退：删除新名，保留旧名
        if os.path.isdir(np):
            shutil.move(np, os.path.join(BAK, new_name))
            rolled += 1
            print(f"  [回退] {new_name[:50]}")
            print(f"     保留 {orig_name[:50]}")
    else:
        # 保留新名，旧名移到备份
        if os.path.isdir(op):
            shutil.move(op, os.path.join(BAK, orig_name))
            moved += 1
            kept += 1
            print(f"  [去重] {orig_name[:50]}")
            print(f"     保留 {new_name[:50]}")

print(f"\n去重: {moved} 组 | 回退: {rolled} 组")
print(f"备份目录: {BAK}")
print(f"确认无误后可手动删除 {BAK}")
