"""
cache_vndb.py — 缓存所有 VNDB alttitle 到文件，支持断点续传
"""
import json, os, time, requests

SCRIPT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(SCRIPT, "galgame_db.json")
CACHE = os.path.join(SCRIPT, "vndb_cache.json")
API = "https://api.vndb.org/kana/vn"


def main():
    with open(DB, encoding="utf-8") as f:
        db = json.load(f)

    # 收集所有唯一的 VNDB ID
    vids = set()
    for entry in db.values():
        if not isinstance(entry, dict): continue
        v = entry.get("vndb")
        if v: vids.add(v)

    print(f"VNDB ID: {len(vids)} 个")

    # 加载已有缓存
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    print(f"已缓存: {len(cache)}")

    todo = sorted(vids - set(cache.keys()))
    print(f"待查询: {len(todo)}")

    for i, vid in enumerate(todo):
        if i % 20 == 0:
            print(f"  {i+1}/{len(todo)}...", flush=True)

        try:
            r = requests.post(API, json={
                "filters": ["id", "=", vid], "results": 1,
                "fields": "id, title, alttitle, developers.name"
            }, timeout=10, headers={"Content-Type": "application/json"})
            if r.status_code == 200:
                results = r.json().get("results", [])
                if results:
                    item = results[0]
                    dev = (item.get("developers", [{}]) or [{}])[0].get("name", "")
                    cache[vid] = {
                        "title": item.get("title", ""),
                        "alttitle": item.get("alttitle", "") or "",
                        "developer": dev,
                    }
        except Exception:
            pass

        time.sleep(0.08)

        # 每 50 个保存一次
        if i % 50 == 49:
            with open(CACHE, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False, indent=2)

    # 最终保存
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)
    print(f"\n缓存完成: {len(cache)}/{len(vids)}")
    print(f"文件: {CACHE}")


if __name__ == "__main__":
    main()
