import os, re, json, urllib.request, time, sys

PATH = r"E:\[Agalgame"
VNDB = "https://api.vndb.org/kana/vn"

MANUAL_OVERRIDE = {
    # User-specified
    "AST_FHD_chs": "FAVORITE",
    # Confirmed by deep search
    "古色迷宮轮舞曲": "Yatagarasu",
    "七之不思议终结之时": "etude",
    "恥辱連鎖": "BISHOP",
    "Future Radio-PC": "Laplacian",
    "KissMeEverydaylolita": "Yoru no Hitsuji",
    "青少年药物妄想杀人事件": "OJsoftware",
}

def clean_name(name):
    """Extract clean game title from folder name"""
    n = name.strip()
    n = re.sub(r'^\[.*?\]\s*', '', n)  # strip [Company] prefix
    n = re.sub(r'【[^】]*】\s*', '', n)
    n = re.sub(r'_Data$', '', n)
    n = re.sub(r'_BurstDebugInformation.*$', '', n)
    n = re.sub(r'_BackUpThisFolder.*$', '', n)
    n = re.sub(r'\.potatovn.*$', '', n)
    n = re.sub(r'\s*[vV]\d+[._]\d+.*$', '', n)
    n = re.sub(r'[～~―].*$', '', n)
    n = re.sub(r'\s*(GPT|Claude|gemini|qwen|grok|AI|汉化|官中|无码|步兵|机翻|翻译|官方中文|STEAM).*$', '', n, flags=re.I)
    n = re.sub(r'[\s！!。、・　（）()／/]+$', '', n)
    n = re.sub(r'\s+', ' ', n)
    return n.strip()[:80]

def safe_company(name):
    return re.sub(r'[<>:"/\\|?*]', '', name.strip())

def query_vndb(title):
    """Query VNDB for game title, return (developer_name, english_title)"""
    for attempt in range(3):
        try:
            body = json.dumps({
                "filters": ["search", "=", title],
                "fields": "title,developers.name",
                "results": 2
            })
            req = urllib.request.Request(VNDB, data=body.encode(),
                headers={"Content-Type": "application/json", "User-Agent": "MassScan/2"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                d = json.loads(resp.read())
            results = d.get("results", [])
            if results and results[0].get("developers"):
                dev = results[0]["developers"][0]["name"]
                return dev
        except:
            if attempt < 2:
                time.sleep(1)
    return None

def query_vndb_alt(search_terms):
    """Try multiple search terms for one game"""
    for term in search_terms:
        dev = query_vndb(term)
        if dev:
            return dev, term
        time.sleep(0.3)
    return None, None

# Step 1: List all folders
folders = sorted([f for f in os.listdir(PATH) if os.path.isdir(os.path.join(PATH, f))])
print(f"Total folders: {len(folders)}")

# Step 2: Check which already have proper tags
already_tagged = []
need_verify = []
for f in folders:
    m = re.match(r'^\[(.+?)\]', f)
    if m:
        tag = m.group(1)
        clean = clean_name(f)
        # Check if tag matches VNDB
        if tag in ["Noesis", "同人"]:  # Known bad tags -> re-verify
            need_verify.append((f, clean))
        else:
            already_tagged.append(f)
    else:
        need_verify.append((f, clean_name(f)))

print(f"Already tagged: {len(already_tagged)}")
print(f"Need verify: {len(need_verify)}")

# Step 3: Verify via VNDB
rename_plan = {}
fail_list = []

for folder, cn in need_verify:
    if len(cn) < 3:
        fail_list.append(folder)
        continue
    
    # Check manual override
    found_override = None
    for key, co in MANUAL_OVERRIDE.items():
        if key.lower() in folder.lower():
            found_override = co
            break
    
    if found_override:
        new_name = f"[{found_override}]{cn}"
        if new_name != folder:
            rename_plan[folder] = new_name
            print(f"  MANUAL: {folder[:40]} -> [{found_override}]")
        continue
    
    # Try VNDB with cleaned name
    dev = query_vndb(cn)
    time.sleep(0.25)
    
    if dev:
        new_name = f"[{safe_company(dev)}]{cn}"
        if new_name != folder:
            rename_plan[folder] = new_name
            print(f"  VNDB: {cn[:30]} -> [{dev}]")
    else:
        fail_list.append(folder)

print(f"\n=== Summary ===")
print(f"Rename plan: {len(rename_plan)} games")
print(f"VNDB failures: {len(fail_list)} games")

# Write rename plan
with open("F:/openhanako/rename_plan.txt", "w", encoding="utf-8") as f:
    for old, new in sorted(rename_plan.items()):
        f.write(f"{old}\n  -> {new}\n")

# Write failures for web search
with open("F:/openhanako/vndb_failures.txt", "w", encoding="utf-8") as f:
    for fn in sorted(fail_list):
        f.write(f"{fn}\n")

print("\nRename plan -> F:/openhanako/rename_plan.txt")
print("Failures -> F:/openhanako/vndb_failures.txt")
