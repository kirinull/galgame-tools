import os, re
from collections import defaultdict

root = r"E:\[Agalgame"

def norm(name):
    n = re.sub(r"^\[.*?\]\s*", "", name)
    n = re.sub(r"\s*\{v\d+\}$", "", n).strip()
    return n.lower()

# Get all dirs (including znewgalgame)  
all_dirs = {}
for sub in ["", "znewgalgame"]:
    p = os.path.join(root, sub) if sub else root
    if os.path.isdir(p):
        for d in os.listdir(p):
            fp = os.path.join(p, d)
            if os.path.isdir(fp) and d not in ("suip",):
                all_dirs[d] = p

print(f"Total: {len(all_dirs)} dirs\n")

# Group by company
by_company = defaultdict(list)
for d in all_dirs:
    m = re.match(r"^\[(.*?)\]\s*(.*)", d)
    if m:
        co = m.group(1).lower()
        name = m.group(2)
        by_company[co].append((d, name))

# Within each company, find dupes by VNDB ID pattern (faster: check name similarity)
# Strategy: normalize names (remove lang, version) and find near-dupes
import unicodedata

def name_key(name):
    """Simplified name for dedup"""
    n = name.lower()
    n = re.sub(r"\s*(v\d+[._]\d+|\{v\d+\}|ver[.\s]*\d+[.\d]*|FD\d?|HD|4K|完?全版|perfect edition|公式?中文版|汉化版|GPT|ai|机翻|官中|STEAM).*", "", n, flags=re.IGNORECASE)
    n = re.sub(r"[（(].*?[）)]", "", n)
    n = re.sub(r"[／/].*$", "", n)
    n = re.sub(r"\s+", "", n)
    return n

# Group by name_key within company
dupes_found = []
for co, games in by_company.items():
    key_map = defaultdict(list)
    for full, name in games:
        k = name_key(name)
        if len(k) > 2:
            key_map[k].append(name)
    for k, names in key_map.items():
        if len(names) > 1:
            dupes_found.append((co, names))

if dupes_found:
    print(f"Potential duplicates ({len(dupes_found)} groups):\n")
    for co, names in dupes_found:
        print(f"  [{co}]")
        for n in names:
            print(f"    - {n}")
        print()
else:
    print("No duplicates found.")
