#!/usr/bin/env python3
"""
VNDB rename: fetch standard titles from VNDB API and generate rename plan.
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
INTERVAL = 0.1  # seconds between requests
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(SCRIPT_DIR, "galgame_db.json")
PLAN_PATH = os.path.join(SCRIPT_DIR, "rename_plan.json")
BACKUP_PATH = os.path.join(SCRIPT_DIR, "rename_backup.json")


def setup_proxy():
    proxy_handler = urllib.request.ProxyHandler({
        "http": PROXY,
        "https": PROXY,
    })
    ctx = ssl.create_default_context()
    opener = urllib.request.build_opener(proxy_handler)
    urllib.request.install_opener(opener)


def fetch_vndb(vndb_id):
    """Fetch title and developer for a VNDB ID. Returns (title, developer) or (None, None)."""
    body = json.dumps({
        "filters": ["id", "=", vndb_id],
        "results": 1,
        "fields": "id, title, developers.name"
    }).encode("utf-8")

    req = urllib.request.Request(
        VNDB_API,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"  ERROR fetching {vndb_id}: {e}")
        return None, None

    results = data.get("results", [])
    if not results:
        print(f"  WARN: no results for {vndb_id}")
        return None, None

    r = results[0]
    title = r.get("title", "")

    developer = ""
    devs = r.get("developers", [])
    if devs and devs[0].get("name"):
        developer = devs[0]["name"].strip()
        # Remove excessive internal whitespace
        developer = re.sub(r"\s+", " ", developer)

    return title, developer


def sanitize_name(name):
    """Sanitize name for filesystem: replace illegal chars with fullwidth equivalents."""
    name = name.replace(":", "：")
    name = name.replace("*", "＊")
    name = name.replace("?", "？")
    name = name.replace('"', "＂")
    name = name.replace("<", "＜")
    name = name.replace(">", "＞")
    name = name.replace("|", "｜")
    name = name.replace("/", "／")
    name = name.replace("\\", "＼")
    # Remove trailing periods/spaces
    name = name.rstrip(". ")
    return name


def main():
    print("Loading galgame_db.json...")
    with open(DB_PATH, "r", encoding="utf-8") as f:
        db = json.load(f)

    # Filter: has VNDB ID, not znewgalgame
    vndb_games = [
        (folder_name, info["vndb"])
        for folder_name, info in db.items()
        if info.get("vndb") and folder_name != "znewgalgame"
    ]
    print(f"Found {len(vndb_games)} games with VNDB IDs")

    setup_proxy()

    rename_plan = []
    rename_backup = {}
    skipped = 0
    errors = 0

    for idx, (folder_name, vndb_id) in enumerate(vndb_games, 1):
        rename_backup[folder_name] = folder_name

        print(f"[{idx}/{len(vndb_games)}] {vndb_id} | {folder_name[:60]}...")

        title, developer = fetch_vndb(vndb_id)

        if title is None:
            errors += 1
            continue

        # Generate standard name
        if developer:
            suggested = f"[{developer}]{title}"
        else:
            suggested = title

        suggested = sanitize_name(suggested)

        if suggested == folder_name:
            skipped += 1
            continue

        rename_plan.append({
            "current": folder_name,
            "suggested": suggested,
            "vndb_id": vndb_id,
            "status": "confirmed"
        })

        time.sleep(INTERVAL)

    # Write rename_plan.json (overwrite)
    with open(PLAN_PATH, "w", encoding="utf-8") as f:
        json.dump(rename_plan, f, ensure_ascii=False, indent=2)
    print(f"\nWrote rename_plan.json: {len(rename_plan)} entries")

    # Write rename_backup.json (overwrite)
    with open(BACKUP_PATH, "w", encoding="utf-8") as f:
        json.dump(rename_backup, f, ensure_ascii=False, indent=2)
    print(f"Wrote rename_backup.json: {len(rename_backup)} entries")

    print(f"\n=== Summary ===")
    print(f"Total VNDB games: {len(vndb_games)}")
    print(f"Need rename: {len(rename_plan)}")
    print(f"Already correct: {skipped}")
    print(f"Errors: {errors}")


if __name__ == "__main__":
    main()
