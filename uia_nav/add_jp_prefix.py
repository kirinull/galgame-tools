#!/usr/bin/env python3
"""
Fetch alttitle from VNDB and generate rename plan adding Japanese prefix.
Format: [Developer]日文原名 Romanized Title
With checkpoint support: can resume from last processed entry.
"""
import json
import re
import time
import urllib.request
import urllib.error
import os
import ssl

PROXY = "http://127.0.0.1:7897"
VNDB_API = "https://api.vndb.org/kana/vn"
INTERVAL = 0.1
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, "galgame_db.json")
PLAN_PATH = os.path.join(SCRIPT_DIR, "rename_add_jp.json")
BACKUP_PATH = os.path.join(SCRIPT_DIR, "rename_backup.json")
CHECKPOINT_PATH = os.path.join(SCRIPT_DIR, "add_jp_checkpoint.json")

ILLEGAL_CHARS = set('\\/:*?"<>|')


def setup_proxy():
    proxy_handler = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    opener = urllib.request.build_opener(proxy_handler)
    urllib.request.install_opener(opener)


def has_cjk(text):
    for ch in text:
        cp = ord(ch)
        if (0x3040 <= cp <= 0x309F or
            0x30A0 <= cp <= 0x30FF or
            0x4E00 <= cp <= 0x9FFF or
            0x3400 <= cp <= 0x4DBF or
            0xF900 <= cp <= 0xFAFF):
            return True
    return False


def has_illegal_chars(text):
    for ch in text:
        if ch in ILLEGAL_CHARS:
            return True
    return False


def extract_developer(folder_name):
    m = re.match(r'^\[([^\]]+)\]', folder_name)
    if m:
        return m.group(1), folder_name[m.end():]
    return "", folder_name


def fetch_vndb(vndb_id):
    body = json.dumps({
        "filters": ["id", "=", vndb_id],
        "results": 1,
        "fields": "id, title, alttitle"
    }).encode("utf-8")

    req = urllib.request.Request(
        VNDB_API,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return None, None, f"ERROR: {e}"

    results = data.get("results", [])
    if not results:
        return None, None, "WARN: no results"

    r = results[0]
    return r.get("title", ""), r.get("alttitle", ""), None


def save_progress(rename_plan, rename_backup, checkpoint_idx, checkpoint_folder, total):
    with open(PLAN_PATH, "w", encoding="utf-8") as f:
        json.dump(rename_plan, f, ensure_ascii=False, indent=2)
    with open(BACKUP_PATH, "w", encoding="utf-8") as f:
        json.dump(rename_backup, f, ensure_ascii=False, indent=2)
    with open(CHECKPOINT_PATH, "w", encoding="utf-8") as f:
        json.dump({"idx": checkpoint_idx, "folder": checkpoint_folder}, f, ensure_ascii=False)
    print(f"  [Checkpoint saved at {checkpoint_idx}/{total}]", flush=True)


def main():
    print("Loading galgame_db.json...")
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    vndb_games = [
        (folder_name, info["vndb"])
        for folder_name, info in db.items()
        if info.get("vndb") and folder_name != "znewgalgame"
    ]
    total = len(vndb_games)
    print(f"Found {total} games with VNDB IDs")

    # Load existing checkpoint
    start_idx = 0
    if os.path.exists(CHECKPOINT_PATH):
        with open(CHECKPOINT_PATH, "r", encoding="utf-8") as f:
            cp = json.load(f)
        start_idx = cp.get("idx", 0)
        print(f"Resuming from checkpoint: {start_idx}/{total} ({cp.get('folder', '?')})")

    # Load existing plans
    rename_plan = []
    if os.path.exists(PLAN_PATH) and start_idx > 0:
        with open(PLAN_PATH, "r", encoding="utf-8") as f:
            rename_plan = json.load(f)
        print(f"Loaded existing rename_add_jp.json: {len(rename_plan)} entries")

    rename_backup = {}
    if os.path.exists(BACKUP_PATH):
        with open(BACKUP_PATH, "r", encoding="utf-8") as f:
            rename_backup = json.load(f)
        print(f"Loaded existing rename_backup.json: {len(rename_backup)} entries")

    setup_proxy()

    stats = {"empty": 0, "same": 0, "already": 0, "illegal": 0, "no_dev": 0, "errors": 0}

    for idx in range(start_idx, total):
        folder_name, vndb_id = vndb_games[idx]
        actual_idx = idx + 1  # 1-based for display

        if folder_name not in rename_backup:
            rename_backup[folder_name] = folder_name

        developer, rest = extract_developer(folder_name)
        if not developer:
            stats["no_dev"] += 1
            continue

        title, alttitle, error = fetch_vndb(vndb_id)

        if error:
            stats["errors"] += 1
            if actual_idx % 10 == 0:
                print(f"[{actual_idx}/{total}] ERROR on last batch, continuing...", flush=True)
            time.sleep(INTERVAL)
            continue

        if not alttitle or not alttitle.strip():
            stats["empty"] += 1
            time.sleep(INTERVAL)
            if actual_idx % 50 == 0:
                save_progress(rename_plan, rename_backup, actual_idx, folder_name, total)
            continue

        alttitle = alttitle.strip()

        if alttitle == title or not has_cjk(alttitle):
            stats["same"] += 1
            time.sleep(INTERVAL)
            if actual_idx % 50 == 0:
                save_progress(rename_plan, rename_backup, actual_idx, folder_name, total)
            continue

        if alttitle in folder_name:
            stats["already"] += 1
            time.sleep(INTERVAL)
            if actual_idx % 50 == 0:
                save_progress(rename_plan, rename_backup, actual_idx, folder_name, total)
            continue

        if has_illegal_chars(alttitle):
            stats["illegal"] += 1
            time.sleep(INTERVAL)
            if actual_idx % 50 == 0:
                save_progress(rename_plan, rename_backup, actual_idx, folder_name, total)
            continue

        suggested = f"[{developer}]{alttitle} {title}"
        suggested = re.sub(r'\s+', ' ', suggested).strip()

        if suggested == folder_name:
            stats["same"] += 1
            time.sleep(INTERVAL)
            if actual_idx % 50 == 0:
                save_progress(rename_plan, rename_backup, actual_idx, folder_name, total)
            continue

        rename_plan.append({
            "current": folder_name,
            "suggested": suggested,
            "vndb_id": vndb_id,
            "status": "confirmed"
        })

        time.sleep(INTERVAL)

        # Checkpoint every 50
        if actual_idx % 50 == 0:
            save_progress(rename_plan, rename_backup, actual_idx, folder_name, total)
            print(f"[{actual_idx}/{total}] Plans so far: {len(rename_plan)}", flush=True)

    # Final save
    save_progress(rename_plan, rename_backup, total, vndb_games[-1][0] if vndb_games else "", total)
    # Remove checkpoint on clean finish
    if os.path.exists(CHECKPOINT_PATH):
        os.remove(CHECKPOINT_PATH)

    print(f"\n{'='*60}")
    print(f"Summary")
    print(f"{'='*60}")
    print(f"Total VNDB games:          {total}")
    print(f"Need rename (add JP prefix): {len(rename_plan)}")
    print(f"Skipped - no alttitle:     {stats['empty']}")
    print(f"Skipped - alttitle==title: {stats['same']}")
    print(f"Skipped - already has JP:  {stats['already']}")
    print(f"Skipped - illegal chars:   {stats['illegal']}")
    print(f"Skipped - no developer:    {stats['no_dev']}")
    print(f"Errors:                    {stats['errors']}")

    if rename_plan:
        print(f"\n{'='*60}")
        print(f"Examples (first 10):")
        print(f"{'='*60}")
        for i, entry in enumerate(rename_plan[:10], 1):
            print(f"\n{i}. CURRENT:  {entry['current']}")
            print(f"   SUGGESTED: {entry['suggested']}")
            print(f"   VNDB: {entry['vndb_id']}")


if __name__ == "__main__":
    main()
