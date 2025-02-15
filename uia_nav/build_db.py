"""
build_db.py — 建立本地 galgame 数据库

扫描 E:\[Agalgame + 读取 pvnExport.zip → 交叉对比 → VNDB API 补全 → 输出 JSON

输出: galgame_db.json
"""
import os
import json
import zipfile
import time
import requests
import re

BASE_DIR = r"E:\[Agalgame"
ZIP_PATH = r"C:\Users\29267\Desktop\galgamedata\PotatoVN_FINAL.pvnExport.zip"
OUTPUT = os.path.join(os.path.dirname(__file__), "galgame_db.json")
PROXY = "http://127.0.0.1:7897"
VNDB_API = "https://api.vndb.org/kana/vn"


def scan_folders():
    """扫描 E:\[Agalgame，返回 {文件夹名: 完整路径}"""
    result = {}
    if not os.path.exists(BASE_DIR):
        print(f"错误: 目录不存在 {BASE_DIR}")
        return result
    for name in os.listdir(BASE_DIR):
        full = os.path.join(BASE_DIR, name)
        if os.path.isdir(full):
            result[name] = full
    return result


def load_zip_data():
    """从 zip 读取所有游戏的 ID 数据，返回 {名称: {vndb, bgm, ymgal, steam}}"""
    result = {}
    if not os.path.exists(ZIP_PATH):
        print(f"警告: zip 不存在 {ZIP_PATH}")
        return result
    try:
        z = zipfile.ZipFile(ZIP_PATH)
        data = json.loads(z.read("data.galgames.json"))
        z.close()

        for g in data:
            name = g.get("Name", {})
            if isinstance(name, dict):
                name = name.get("Value", "")
            if not name:
                continue

            ids_raw = g.get("Ids", [])
            ids_str = ids_raw[2] if len(ids_raw) > 2 and ids_raw[2] else ""
            parsed = _parse_ids(ids_str)
            result[name] = parsed

        print(f"  从 zip 读取 {len(result)} 条数据")
    except Exception as e:
        print(f"  读取 zip 失败: {e}")
    return result


def _parse_ids(ids_str: str) -> dict:
    """解析 bgm:X,vndb:vY,ymgal:Z,steam:W"""
    result = {}
    for part in ids_str.split(","):
        part = part.strip()
        if ":" in part:
            k, v = part.split(":", 1)
            k, v = k.strip(), v.strip()
            if v and v != "null":
                result[k] = v
    return result


def load_manual_map():
    """加载手动确认的 VNDB 映射"""
    try:
        from vndb_manual_map import MANUAL_VNDB_MAP
        result = {}
        for k, v in MANUAL_VNDB_MAP.items():
            result[k] = {"vndb": v}
        return result
    except ImportError:
        return {}


def search_vndb(query: str) -> list[dict]:
    """VNDB POST API 搜索"""
    body = {
        "filters": ["search", "=", query],
        "results": 3,
        "sort": "searchrank",
        "fields": "id, title, alttitle",
    }
    try:
        resp = requests.post(
            VNDB_API, json=body,
            proxies={"http": PROXY, "https": PROXY},
            timeout=15,
            headers={"Content-Type": "application/json"}
        )
        if resp.status_code == 200:
            return resp.json().get("results", [])
    except Exception:
        pass
    return []


def extract_search_term(name: str) -> str:
    """提纯搜索关键词"""
    name = re.sub(r"^\[[^\]]+\]\s*", "", name)
    name = re.sub(r"\s*Ver[\d.]+", "", name)
    name = re.sub(r"\s*V[\d.]+", "", name)
    name = re.split(r"[/／]", name)[0]
    name = re.sub(r"\s*完备版.*", "", name)
    name = re.sub(r"\s*汉化.*", "", name)
    name = re.sub(r"\s*GPT.*", "", name)
    name = re.sub(r"\s*无码.*", "", name)
    name = re.sub(r"\s*\d+$", "", name).strip()
    return name


def build_db():
    print("=" * 60)
    print("  建立 galgame 本地数据库")
    print("=" * 60)

    # 1. 扫描文件夹
    print("\n[1] 扫描文件夹...")
    folders = scan_folders()
    print(f"    {len(folders)} 个文件夹")

    # 2. 读取 zip
    print("\n[2] 读取 zip 数据...")
    zip_data = load_zip_data()

    # 3. 手动映射
    print("\n[3] 加载手动映射...")
    manual = load_manual_map()
    print(f"    {len(manual)} 条")

    # 4. 合并
    print("\n[4] 合并数据...")
    db = {}
    missing_ids = []  # 完全没有任何 ID 的游戏

    for folder_name, path in folders.items():
        entry = {
            "path": path,
            "vndb": None,
            "bgm": None,
            "ymgal": None,
            "steam": None,
            "searched": False,
            "not_found": False,
        }

        # 从 zip 取数据
        if folder_name in zip_data:
            z = zip_data[folder_name]
            for k in ["vndb", "bgm", "ymgal", "steam"]:
                if k in z:
                    entry[k] = z[k]

        # 从手动映射补
        if folder_name in manual:
            m = manual[folder_name]
            for k, v in m.items():
                entry[k] = v

        # 尝试模糊匹配（zip 和文件夹名可能略有差异）
        if not any(entry[k] for k in ["vndb", "bgm", "ymgal", "steam"]):
            for zname, zids in zip_data.items():
                if folder_name in zname or zname in folder_name:
                    for k in ["vndb", "bgm", "ymgal", "steam"]:
                        if k in zids and not entry[k]:
                            entry[k] = zids[k]

        db[folder_name] = entry

        # 检测是否完全缺失
        if not any(entry[k] for k in ["vndb", "bgm", "ymgal", "steam"]):
            missing_ids.append(folder_name)

    print(f"    共 {len(db)} 条记录")
    print(f"    完全缺失 ID: {len(missing_ids)}")

    # 5. VNDB API 补搜
    if missing_ids:
        print(f"\n[5] VNDB API 搜索 {len(missing_ids)} 个缺失项...")
        found = 0
        for i, name in enumerate(missing_ids):
            term = extract_search_term(name)
            print(f"    [{i+1}/{len(missing_ids)}] {name[:50]}  →  \"{term}\"", end=" ")
            results = search_vndb(term)
            if results:
                best = results[0]
                vndb_id = best.get("id", "")
                if vndb_id:
                    db[name]["vndb"] = vndb_id
                    db[name]["searched"] = True
                    found += 1
                    print(f"→ v{vndb_id}: {best.get('title','')[:40]}")
                else:
                    print("(无ID)")
                    db[name]["none_found"] = True
            else:
                db[name]["searched"] = True
                print("(无结果)")
            time.sleep(0.7)
        print(f"    找到: {found}/{len(missing_ids)}")

    # 6. 保存
    print(f"\n[6] 保存数据库...")
    db["_meta"] = {
        "total": len(folders),
        "with_vndb": sum(1 for e in db.values() if isinstance(e, dict) and e.get("vndb")),
        "with_bgm": sum(1 for e in db.values() if isinstance(e, dict) and e.get("bgm")),
        "with_ymgal": sum(1 for e in db.values() if isinstance(e, dict) and e.get("ymgal")),
        "with_steam": sum(1 for e in db.values() if isinstance(e, dict) and e.get("steam")),
        "missing_all": sum(1 for e in db.values() if isinstance(e, dict)
                           and not any(e.get(k) for k in ["vndb", "bgm", "ymgal", "steam"])),
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    print(f"    保存: {OUTPUT}")

    # 统计
    meta = db["_meta"]
    print(f"\n{'=' * 60}")
    print(f"数据库建成:")
    print(f"  总计: {meta['total']}")
    print(f"  vndb: {meta['with_vndb']}")
    print(f"  bgm:  {meta['with_bgm']}")
    print(f"  ymgal:{meta['with_ymgal']}")
    print(f"  steam:{meta['with_steam']}")
    print(f"  全缺: {meta['missing_all']}")


if __name__ == "__main__":
    build_db()
