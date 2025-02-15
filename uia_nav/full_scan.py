"""
full_scan.py — 全量扫描，批量 VNDB 查询（一次 50 个 ID）
"""
import os, json, time, re, requests

BASE = r"E:\[Agalgame"
SCRIPT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(SCRIPT, "galgame_db.json")
OUT = os.path.join(SCRIPT, "rename_plan.json")
BAK = os.path.join(SCRIPT, "rename_backup.json")
API = "https://api.vndb.org/kana/vn"
PXY = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}


def batch_get(vids):
    """批量查询 VNDB，返回 {v12345: {title, developer}}"""
    if not vids:
        return {}
    body = {"filters": ["id", "=", vids], "results": len(vids),
            "fields": "id, title, developers.name"}
    try:
        r = requests.post(API, json=body, proxies=PXY, timeout=30,
                          headers={"Content-Type": "application/json"})
        if r.status_code == 200:
            result = {}
            for item in r.json().get("results", []):
                d = item.get("developers", [{}])[0] if item.get("developers") else {}
                result[item["id"]] = {"title": item.get("title", ""),
                                       "developer": d.get("name", "")}
            return result
    except Exception as e:
        print(f"  batch error: {e}")
    return {}


def clean_dev(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    print("全量扫描 | 批量 VNDB 查询")
    print("=" * 50)

    with open(DB, encoding="utf-8") as f:
        db = json.load(f)

    # 扫描文件夹
    folders = {}
    for n in os.listdir(BASE):
        p = os.path.join(BASE, n)
        if os.path.isdir(p) and n != "znewgalgame":
            folders[n] = p
    total = len(folders)
    print(f"文件夹: {total}")

    # 备份
    with open(BAK, "w", encoding="utf-8") as f:
        json.dump({n: n for n in folders}, f, ensure_ascii=False, indent=2)

    # 收集所有 VNDB ID → 文件夹名 映射
    name_to_vid = {}
    no_vid_folders = []

    for name in folders:
        vid = db.get(name, {}).get("vndb") if isinstance(db.get(name), dict) else None
        if not vid:
            for dn, de in db.items():
                if dn.startswith("_"): continue
                if not isinstance(de, dict): continue
                v = de.get("vndb")
                if v and (name in dn or dn in name):
                    vid = v; break
        if vid:
            name_to_vid[name] = vid
        else:
            no_vid_folders.append(name)

    unique_vids = list(set(name_to_vid.values()))
    print(f"VNDB ID: {len(unique_vids)} 个")
    print(f"无ID:   {len(no_vid_folders)} 个")

    # 批量查询
    BATCH = 50
    vid_info = {}
    for i in range(0, len(unique_vids), BATCH):
        batch = unique_vids[i:i + BATCH]
        print(f"  查询 [{i+1}-{min(i+BATCH, len(unique_vids))}/{len(unique_vids)}]...", end=" ")
        info = batch_get(batch)
        vid_info.update(info)
        print(f"got {len(info)}")
        time.sleep(0.3)

    print(f"获取: {len(vid_info)} 条 VNDB 信息")

    # 生成计划
    plan = []
    for name in folders:
        vid = name_to_vid.get(name)
        if not vid or vid not in vid_info:
            continue

        info = vid_info[vid]
        dev = clean_dev(info.get("developer", ""))
        title = info.get("title", "")
        if not dev or not title:
            continue

        new_name = f"[{dev}]{title}"
        if new_name == name:
            continue

        plan.append({"current": name, "suggested": new_name,
                     "vndb_id": vid, "status": "confirmed"})

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)

    print(f"\n需改名: {len(plan)}")
    if plan:
        print(f"\n预览 (前 30):")
        for item in plan[:30]:
            print(f"  {item['current'][:55]}")
            print(f"  → {item['suggested'][:55]}\n")

    if no_vid_folders:
        print(f"无 VNDB ID ({len(no_vid_folders)}):")
        for n in sorted(no_vid_folders)[:15]:
            print(f"  {n}")


if __name__ == "__main__":
    main()
