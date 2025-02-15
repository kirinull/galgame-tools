"""
rename_analyze.py — 分析 + 执行 E:\[Agalgame 文件夹重命名

步骤:
  python rename_analyze.py               # 分析（查询 VNDB，生成计划）
  python rename_analyze.py --execute     # 执行重命名
  python rename_analyze.py --rollback    # 一键回退

安全:
  - 不动子文件夹内容
  - rename_backup.json 记录所有变更，支持回退
"""
import os
import json
import time
import re
import sys
import requests

BASE_DIR = r"E:\[Agalgame"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, "galgame_db.json")
PLAN_PATH = os.path.join(SCRIPT_DIR, "rename_plan.json")
BACKUP_PATH = os.path.join(SCRIPT_DIR, "rename_backup.json")
PROXY = "http://127.0.0.1:7897"
VNDB_API = "https://api.vndb.org/kana/vn"


# ── VNDB ────────────────────────────────────

def vndb_get(vndb_id: str) -> dict | None:
    body = {"filters": ["id", "=", vndb_id], "results": 1,
            "fields": "id, title, alttitle, developers.name, developers.original"}
    try:
        r = requests.post(VNDB_API, json=body,
                          proxies={"http": PROXY, "https": PROXY},
                          timeout=15, headers={"Content-Type": "application/json"})
        if r.status_code == 200:
            results = r.json().get("results", [])
            if results:
                item = results[0]
                dev = item.get("developers", [{}])[0] if item.get("developers") else {}
                return {"title": item.get("title", ""),
                        "alttitle": item.get("alttitle", ""),
                        "developer": dev.get("name", ""),
                        "developer_original": dev.get("original", "")}
    except Exception as e:
        pass
    return None


def vndb_search(query: str) -> str | None:
    """搜索 VNDB，返回第一个匹配的 ID"""
    body = {"filters": ["search", "=", query], "results": 1, "sort": "searchrank",
            "fields": "id, title"}
    try:
        r = requests.post(VNDB_API, json=body,
                          proxies={"http": PROXY, "https": PROXY},
                          timeout=15, headers={"Content-Type": "application/json"})
        if r.status_code == 200:
            results = r.json().get("results", [])
            if results:
                return results[0].get("id", "")
    except Exception:
        pass
    return None


# ── 名称解析 ────────────────────────────────

def parse_name(name: str) -> dict:
    m = re.match(r"^\[([^\]]+)\]\s*(.*)", name)
    if m:
        return {"dev": m.group(1).strip(), "game": m.group(2).strip()}
    return {"dev": "", "game": name}


def normalize_dev(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip()


def is_broken(parsed: dict) -> bool:
    g = parsed["game"]
    d = parsed["developer"] if "developer" in parsed else parsed["dev"]
    # 全是英文大写+下划线 → 缩写
    if re.match(r"^[A-Z_]+$", g) and len(g) > 5:
        return True
    # 含 _CHS / _EN 等
    if re.search(r"_[A-Z]{2,4}$", g):
        return True
    # 连写小写英文
    if re.match(r"^[a-z]+$", g) and len(g) > 10:
        return True
    # 含 Ver/V + 数字
    if re.search(r"Ver\s*[\d.]+", g) or re.search(r"V[\d.]+$", g):
        return True
    # 含汉化/GPT/无码/官方中文/无修正
    if any(kw in g for kw in ["汉化", "GPT", "无码", "无修正", "官方中文", "【PC】"]):
        return True
    # 会社名两个以上空格
    if "  " in d:
        return True
    # 游戏名含编号前缀 "1灰色的"
    if re.match(r"^\d+[^\d]", g):
        return True
    return False


def suggest_name(parsed: dict, vndb_info: dict) -> str | None:
    """生成建议名。返回 (new_name, confidence) 或 None"""
    dev = normalize_dev(vndb_info.get("developer", ""))
    title = vndb_info.get("title", "")
    if not dev or not title:
        return None
    new_name = f"[{dev}]{title}"
    return new_name


def title_similarity(a: str, b: str) -> float:
    """两个标题的字符重叠度 (0-1)"""
    a_set = set(a.lower())
    b_set = set(b.lower())
    if not a_set or not b_set:
        return 0
    intersection = a_set & b_set
    return len(intersection) / max(len(a_set), len(b_set))


def extract_game_keywords(name: str) -> str:
    """提取游戏名中的关键词用于验证"""
    # 去掉会社名
    name = re.sub(r"^\[[^\]]+\]\s*", "", name)
    # 去掉常见杂项
    name = re.sub(r"Ver\s*[\d.]+|V[\d.]+$", "", name)
    name = re.sub(r"_CHS|_EN|_JP", "", name)
    name = re.sub(r"官方中文版|STEAM官方中文|汉化硬盘版|GPT汉化版|无修正|无码|部分无修正", "", name)
    name = re.sub(r"【PC】|\{\{.*\}\}", "", name)
    name = re.sub(r"  +", " ", name).strip()
    return name


# ── 分析 ────────────────────────────────────

def analyze():
    print("=" * 60)
    print("  E:\\[Agalgame 文件夹重命名分析")
    print("=" * 60)

    # 1. 扫描
    print("\n[1] 扫描...")
    folders = {n: os.path.join(BASE_DIR, n) for n in sorted(os.listdir(BASE_DIR))
               if os.path.isdir(os.path.join(BASE_DIR, n))}
    print(f"    {len(folders)} 个文件夹")

    # 2. 加载 DB
    print("[2] 加载数据库...")
    with open(DB_PATH, encoding="utf-8") as f:
        db = json.load(f)

    # 3. 筛选需要检查的文件夹
    print("[3] 筛选不规范项...")
    to_check = []  # [(name, vndb_id_or_none)]
    no_vndb = []

    for name in folders:
        if name == "znewgalgame":
            continue
        p = parse_name(name)
        if not is_broken(p):
            continue
        # 查 DB
        vndb_id = db.get(name, {}).get("vndb") if isinstance(db.get(name), dict) else None
        if vndb_id:
            to_check.append((name, vndb_id))
        else:
            no_vndb.append(name)

    print(f"    需检查: {len(to_check)}")
    print(f"    无 VNDB ID: {len(no_vndb)}")

    # 4. 搜索无 VNDB ID 的
    new_vndb = {}
    if no_vndb:
        print(f"\n[4] VNDB 搜索 {len(no_vndb)} 个缺失项...")
        for i, name in enumerate(no_vndb):
            p = parse_name(name)
            term = p["game"]
            # 去杂
            term = re.sub(r"【PC】", "", term)
            term = re.sub(r"Ver\s*[\d.]+", "", term)
            term = re.sub(r"\s*官方中文.*", "", term)
            term = re.sub(r"\s*GPT.*", "", term)
            term = re.split(r"[/／]", term)[0].strip()
            if not term:
                continue
            print(f"    [{i+1}/{len(no_vndb)}] {name[:50]} → \"{term}\"", end=" ")
            vid = vndb_search(term)
            if vid:
                print(f"→ {vid}")
                new_vndb[name] = vid
                to_check.append((name, vid))
            else:
                print("(未找到)")
            time.sleep(0.6)

    # 5. 查询 VNDB 详情
    print(f"\n[5] 查询 VNDB 详情 ({len(to_check)} 项)...")
    plan = []
    for i, (name, vndb_id) in enumerate(to_check):
        if i % 20 == 0:
            print(f"    {i}/{len(to_check)}...")
        info = vndb_get(vndb_id)
        if not info:
            continue
        p = parse_name(name)
        suggested = suggest_name(p, info)
        if suggested and suggested != name:
            # 验证：对比 VNDB title 和文件夹游戏名
            keywords = extract_game_keywords(name)
            vndb_title = info["title"]
            sim = title_similarity(keywords, vndb_title)
            confidence = "high" if sim > 0.3 else ("low" if sim < 0.1 else "medium")
            status = "confirmed" if sim > 0.3 else "review"
            plan.append({"current": name, "suggested": suggested,
                         "vndb_id": vndb_id, "dev_from": p["dev"],
                         "dev_to": normalize_dev(info["developer"]),
                         "title_to": info["title"],
                         "similarity": round(sim, 3),
                         "confidence": confidence, "status": status})
            tag = "✓" if status == "confirmed" else "?"
            print(f"    [{tag}] {name[:50]}")
            print(f"    → {suggested[:50]}")
        time.sleep(0.08)

    # 6. 保存
    print(f"\n[6] 保存计划: {len(plan)} 项")
    with open(PLAN_PATH, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)

    # 备份当前状态
    backup = {n: n for n in folders}
    with open(BACKUP_PATH, "w", encoding="utf-8") as f:
        json.dump(backup, f, ensure_ascii=False, indent=2)

    print(f"\n运行 'python rename_analyze.py --execute' 执行重命名")
    print(f"运行 'python rename_analyze.py --rollback'  一键回退")


# ── 执行 ────────────────────────────────────

def execute():
    if not os.path.exists(PLAN_PATH):
        print("未找到 rename_plan.json，请先运行分析。")
        return
    with open(PLAN_PATH, encoding="utf-8") as f:
        plan = json.load(f)

    # 默认只执行 confirmed
    all_mode = "--all" in sys.argv
    items = plan if all_mode else [p for p in plan if p.get("status") == "confirmed"]
    skipped = len(plan) - len(items)

    print(f"将重命名 {len(items)} 个文件夹")
    if skipped:
        print(f"(跳过 {skipped} 个待审核项，加 --all 执行全部)")
    print()
    for item in items:
        tag = "?" if item.get("status") != "confirmed" else "✓"
        print(f"  [{tag}] {item['current'][:60]}")
        print(f"  → {item['suggested'][:60]}\n")
    ans = input("确认执行？[y/N] ").strip().lower()
    if ans != "y":
        print("取消。")
        return

    # 保存回退映射
    backup = {}
    for item in plan:
        backup[item["suggested"]] = item["current"]

    with open(BACKUP_PATH, "w", encoding="utf-8") as f:
        json.dump(backup, f, ensure_ascii=False, indent=2)

    ok = 0
    for item in plan:
        src = os.path.join(BASE_DIR, item["current"])
        dst = os.path.join(BASE_DIR, item["suggested"])
        if not os.path.exists(src):
            print(f"  跳过(不存在): {item['current'][:40]}")
            continue
        if os.path.exists(dst):
            print(f"  跳过(目标已存在): {item['suggested'][:40]}")
            continue
        try:
            os.rename(src, dst)
            ok += 1
        except Exception as e:
            print(f"  失败: {item['current'][:40]} → {e}")
    print(f"\n完成: {ok}/{len(plan)}")


# ── 回退 ────────────────────────────────────

def rollback():
    if not os.path.exists(BACKUP_PATH):
        print("未找到 rename_backup.json，无法回退。")
        return
    with open(BACKUP_PATH, encoding="utf-8") as f:
        backup = json.load(f)

    # 过滤掉原名=新名的条目
    revert = {new: old for new, old in backup.items() if new != old}
    if not revert:
        print("没有需要回退的变更。")
        return

    print(f"将回退 {len(revert)} 个文件夹:\n")
    for new, old in revert.items():
        print(f"  {new[:50]} → {old[:50]}")
    ans = input("\n确认回退？[y/N] ").strip().lower()
    if ans != "y":
        print("取消。")
        return

    ok = 0
    for new, old in revert.items():
        src = os.path.join(BASE_DIR, new)
        dst = os.path.join(BASE_DIR, old)
        if not os.path.exists(src):
            print(f"  跳过(不存在): {new[:40]}")
            continue
        try:
            os.rename(src, dst)
            ok += 1
        except Exception as e:
            print(f"  失败: {new[:40]} → {e}")
    print(f"\n完成: {ok}/{len(revert)}")


# ── main ────────────────────────────────────

if __name__ == "__main__":
    if "--execute" in sys.argv:
        execute()
    elif "--rollback" in sys.argv:
        rollback()
    else:
        analyze()
