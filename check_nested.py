import os, re

PATH = r"E:\[Agalgame"

# Collect all game-type folders (tagged or look like games)
all_dirs = {}
for root, dirs, files in os.walk(PATH):
    for d in dirs:
        full = os.path.join(root, d)
        rel = os.path.relpath(full, PATH)
        depth = rel.count(os.sep)
        all_dirs[full] = {
            "name": d,
            "rel": rel,
            "depth": depth,
            "parent": root,
        }

# A "game folder" is one that starts with [Company] or looks like a game name
def is_game(dname):
    if dname.startswith("["):
        return True
    if dname in ("suip", "suip2", "temp", "tmp"):
        return False
    return False  # only tagged folders count as identified games

# Find nested games: child depth = parent depth + 1, both are games
nested = []
for full, info in all_dirs.items():
    if is_game(info["name"]):
        parent = info["parent"]
        if parent != PATH:  # not root level
            parent_name = os.path.basename(parent)
            if is_game(parent_name):
                nested.append((info["name"], os.path.basename(parent), info["depth"], info["rel"]))

if nested:
    print(f"Found {len(nested)} nested game folders:\n")
    for game, parent, depth, rel in sorted(nested, key=lambda x: x[2]):
        print(f"  L{depth} {rel}")
else:
    print("No nested games found.")

# Also check: any subfolder under a game that looks like another game
# (even if not properly tagged)
print("\n=== Checking for game-looking subfolders ===")
game_pattern = re.compile(r'.*(?:汉化|官中|机翻|ai|GPT|Claude|grok|gemini).*', re.I)
suspicious = []
for full, info in all_dirs.items():
    if info["depth"] > 0 and not info["name"].startswith("["):
        parent = os.path.basename(info["parent"])
        if is_game(parent):
            # Check if this subfolder looks like a separate game
            # Common patterns: has 汉化, is named like a game folder
            if len(info["name"]) > 10 or game_pattern.search(info["name"]):
                subs = os.listdir(full)
                exe_count = sum(1 for f in subs if f.lower().endswith('.exe'))
                if exe_count > 0:
                    suspicious.append((info["name"], parent, info["rel"]))

if suspicious:
    print(f"\n{len(suspicious)} suspicious subfolders with EXE:\n")
    for game, parent, rel in suspicious:
        print(f"  {rel}  (inside {parent})")
else:
    print("None found.")
