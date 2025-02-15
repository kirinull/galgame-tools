"""
add_jp.py — 最终版：直接从 VNDB 缓存匹配，加日文原名
"""
import json, os, re

BASE = r"E:\[Agalgame"
SCRIPT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(SCRIPT, "vndb_cache.json")
OUT = os.path.join(SCRIPT, "rename_add_jp.json")
BAK = os.path.join(SCRIPT, "rename_backup.json")

def fix_illegal(s):
    return s.replace('?', '？').replace('*', '＊')

def has_jp(s):
    return bool(re.search(r'[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9fff]', s))

def extract_parts(name):
    m = re.match(r"^\[([^\]]+)\]\s*(.*)", name)
    return (m.group(1).strip(), m.group(2).strip()) if m else ("", name)

def normalize(s):
    s = s.strip().lower()
    for full, half in [('\uff0a','*'),('\uff1f','?'),('\uff01','!'),('\uff1a',':'),
                        ('\uff0f','/'),('\uff08','('),('\uff09',')'),('\uff5e','~'),
                        ('\u3000',' '),('\u30fb','\u00b7'),('\uff0e','.')]:
        s = s.replace(full, half)
    return s


def main():
    print("添加日文原名 (全角兼容)")
    print("=" * 50)

    with open(CACHE, encoding="utf-8") as f: cache = json.load(f)

    dev_idx = {}
    for vid, info in cache.items():
        dev = normalize(info.get("developer", ""))
        dev_idx.setdefault(dev, []).append(vid)

    folders = {n: os.path.join(BASE, n) for n in os.listdir(BASE)
               if os.path.isdir(os.path.join(BASE, n)) and n not in ("znewgalgame","_dedup_backup")}

    with open(BAK, "w", encoding="utf-8") as f:
        json.dump({n: n for n in folders}, f, ensure_ascii=False, indent=2)

    todo = [(n, p) for n, p in folders.items() if not has_jp(n)]
    print(f"无日文名: {len(todo)}/{len(folders)}")

    plan = []
    no_match = 0

    for i, (name, path) in enumerate(todo):
        if i % 50 == 0: print(f"  {i}/{len(todo)}...", flush=True)

        dev, title = extract_parts(name)
        dl, tl = normalize(dev), normalize(title)

        candidates = dev_idx.get(dl, [])
        matched = None

        for vid in candidates:
            info = cache.get(vid, {})
            ct = normalize(info.get("title", ""))
            ca = normalize(info.get("alttitle", ""))
            if tl and (tl in ct or ct in tl or tl in ca or ca in tl
                       or tl[:15] in ct or ct[:15] in tl
                       or tl[:15] in ca or ca[:15] in tl):
                matched = vid; break
            if ct and len(set(tl) & set(ct)) > len(ct) * 0.5:
                matched = vid; break

        if not matched:
            no_match += 1; continue

        info = cache[matched]
        dev2 = info.get("developer", "")
        title2 = info.get("title", "")
        alttitle = info.get("alttitle", "")

        if not dev2 or not title2 or not alttitle or alttitle == title2:
            continue
        if alttitle in name:
            continue

        new_name = fix_illegal(f"[{dev2}]{alttitle} {title2}")
        if new_name == name: continue
        if len(os.path.join(BASE, new_name)) > 250: continue

        plan.append({"current": name, "suggested": new_name,
                     "vndb_id": matched, "status": "confirmed"})

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)

    print(f"\n需改名: {len(plan)} | 无匹配: {no_match}")

    bad = ['四季谎言', '缘结甜祗', '夏梦渚', '星空のメモリアHD']
    good = [p for p in plan if not any(b in p['current'] for b in bad)]
    print(f"跳错误: {len(plan)-len(good)}")

    ok = 0
    for item in good:
        src = os.path.join(BASE, item["current"])
        dst = os.path.join(BASE, item["suggested"])
        if not os.path.exists(src): continue
        if os.path.exists(dst): continue
        try: os.rename(src, dst); ok += 1
        except Exception: pass

    print(f"执行: {ok}/{len(good)}")


if __name__ == "__main__":
    main()
