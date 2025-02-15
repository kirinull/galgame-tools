import os, re, json, urllib.request, time

PATH = r"E:\[Agalgame\znewgalgame"
VNDB = "https://api.vndb.org/kana/vn"

def clean_name(name):
    n = name.strip()
    n = re.sub(r'^\d+\s*', '', n)  # remove leading number
    n = re.sub(r'【[^】]*】\s*', '', n)
    n = re.sub(r'\s*[vV]\d+[._]\d+.*$', '', n)
    n = re.sub(r'[～~―].*$', '', n)
    n = re.sub(r'[\s（(].*(?:GPT|Claude|gemini|qwen|AI|汉化|官中|机翻|翻译|STEAM|官方中文).*$', '', n, flags=re.I)
    n = re.sub(r'[\s!！。、・　／/]+$', '', n)
    n = re.sub(r'\s+', ' ', n)
    return n.strip()[:80]

def safe_company(name):
    return re.sub(r'[<>:"/\\|?*]', '', name.strip())

def query_vndb(title):
    for attempt in range(3):
        try:
            body = json.dumps({
                "filters": ["search", "=", title],
                "fields": "id,title,developers.name",
                "results": 2
            })
            req = urllib.request.Request(VNDB, data=body.encode(),
                headers={"Content-Type": "application/json", "User-Agent": "ZNew/1"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                d = json.loads(resp.read())
            results = d.get("results", [])
            if results:
                devs = results[0].get("developers", [])
                dev = devs[0]["name"] if devs else None
                vid = results[0].get("id", "")
                vn_title = results[0].get("title", "")
                return dev, vid, vn_title
        except:
            if attempt < 2:
                time.sleep(1)
    return None, None, None

folders = sorted([f for f in os.listdir(PATH) if os.path.isdir(os.path.join(PATH, f))])
print(f"Processing {len(folders)} folders...")

renamed = 0
for folder in folders:
    cn = clean_name(folder)
    if len(cn) < 3:
        continue
    
    # Remove existing [Company] and {vXX} tags to get pure name
    pure = re.sub(r'^\[.*?\]\s*', '', cn)
    pure = re.sub(r'\s*\{v\d+\}$', '', pure).strip()
    
    dev, vid, vn_title = query_vndb(pure)
    time.sleep(0.3)
    
    if dev and vid:
        company = safe_company(dev)
        new_name = f"[{company}]{pure} {{{vid}}}"
        
        old_path = os.path.join(PATH, folder)
        new_path = os.path.join(PATH, new_name)
        
        if new_name != folder:
            if not os.path.exists(new_path):
                os.rename(old_path, new_path)
                renamed += 1
                print(f"OK: {folder[:35]}")
                print(f" -> {new_name}")
            else:
                print(f"DUP: {new_name} already exists")
        else:
            print(f"SKIP: {folder} (already correct)")
    else:
        print(f"FAIL: {folder} -> VNDB not found")

print(f"\nRenamed: {renamed}")
